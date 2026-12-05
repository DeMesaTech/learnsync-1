import io

import openpyxl
import pytest
from docx import Document
from helpers import Api, make_account
from sqlalchemy import func, select

from app.config import settings
from app.features.academics import calendar, documents
from app.features.academics.models import College, ProspectusImport, Subject
from app.features.accounts import commands as account_commands
from app.features.accounts.models import Account, AccountToken


@pytest.fixture
def stage(db, actors, tmp_path, monkeypatch):
    """Isolated upload dir, captured invitation emails, an admin, and a term with sections."""
    monkeypatch.setattr(settings(), "upload_root", tmp_path / "uploads")
    sent = []
    monkeypatch.setattr(account_commands, "send_link_to",
                        lambda email, display_name, token, purpose: sent.append(email))
    admin = Api("admin@example.com")
    college = admin.post("/api/colleges", {
        "code": "BSE", "name": "College of Business and Entrepreneurship"}).json()
    today = calendar.school_today()
    start_year = today.year if today.month >= 5 else today.year - 1
    end_year = start_year + 1
    year = admin.post("/api/school-years", {
        "label": f"{start_year}-{end_year}",
        "start_date": f"{start_year}-05-01", "end_date": f"{end_year}-04-30",
        "terms": [{"name": "First Semester", "sequence": 1,
                   "start_date": f"{start_year}-05-01", "end_date": f"{start_year}-10-31"},
                  {"name": "Second Semester", "sequence": 2,
                   "start_date": f"{start_year}-11-01", "end_date": f"{end_year}-04-30"}]}).json()
    term = next(item for item in year["terms"]
                if item["start_date"] <= today.isoformat() <= item["end_date"])
    assert admin.post(f"/api/terms/{term['id']}/schedule").status_code == 200
    assert admin.post(f"/api/terms/{term['id']}/activate").status_code == 200
    sections = {n: admin.post(f"/api/terms/{term['id']}/sections",
                              {"name": n, "year_level": 1}).json() for n in ("1A", "1B")}
    return {"admin": admin, "college": college, "term": term, "sections": sections, "sent": sent,
            "root": tmp_path / "uploads"}


CSV = (b"student_number,email,display_name,section\r\n"
       b"2026-001,ana@example.com,Ana Reyes,1A\r\n"
       b"2026-002,ben@example.com,Ben Cruz,1A\r\n"
       b"2026-003,cara@example.com,Cara Dela Cruz,\r\n")


def upload(stage, content=CSV, name="students.csv", term=True, section_id=None):
    data = {"term_id": stage["term"]["id"]} if term else {}
    if section_id:
        data["section_id"] = section_id
    return stage["admin"].upload("/api/student-imports", name, content, data)


def account_count(db):
    return db.scalar(select(func.count()).select_from(Account))


def prospectus_commit(stage, expected_revision, college_id=None):
    return {"expected_revision": expected_revision,
            "college_id": college_id or stage["college"]["id"]}


def test_student_import_preview_then_commit(db, stage):
    before = account_count(db)
    response = upload(stage)
    assert response.status_code == 201, response.text
    preview = response.json()
    assert preview["summary"] == {"new": 3, "existing": 0, "errors": 0, "total": 3}
    assert account_count(db) == before            # preview creates nothing
    done = stage["admin"].post(f"/api/student-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json() == {"created": 3, "existing": 0, "skipped": 0,
                           "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []
    ana = db.scalar(select(Account).where(Account.email == "ana@example.com"))
    assert ana.role == "student" and ana.status == "invited" and ana.student_number == "2026-001"
    members = stage["admin"].get(f"/api/sections/{stage['sections']['1A']['id']}/members").json()
    assert sorted(m["display_name"] for m in members) == ["Ana Reyes", "Ben Cruz"]


def test_student_import_from_section_excludes_other_sections(db, stage):
    content = (b"student_number,email,display_name,section\n"
               b"SCOPED-1,one@example.com,One Student,1A\n"
               b"SCOPED-2,two@example.com,Two Student,1B\n"
               b"SCOPED-3,three@example.com,Three Student,\n")
    selected = stage["sections"]["1A"]["id"]

    preview_response = upload(stage, content, section_id=selected)
    assert preview_response.status_code == 201, preview_response.text
    preview = preview_response.json()
    assert preview["summary"] == {"new": 2, "existing": 0, "errors": 0, "total": 2}
    assert {row["section"] for row in preview["rows"]} == {"1A"}

    committed = stage["admin"].post(f"/api/student-imports/{preview['id']}/commit")
    assert committed.status_code == 200, committed.text
    assert committed.json()["created"] == 2
    assert len(stage["admin"].get(f"/api/sections/{selected}/members").json()) == 2
    assert stage["admin"].get(
        f"/api/sections/{stage['sections']['1B']['id']}/members").json() == []


def test_student_import_skips_error_rows_and_commits_valid_rows(db, stage):
    make_account(db, "taken@example.com", "faculty")
    bad = (b"student_number,email,display_name,section\n"
           b"2026-001,ok@example.com,Fine Student,1A\n"
           b"2026-002,not-an-email,Bad Email,1A\n"
           b"2026-003,ok@example.com,Repeated Email,1A\n"
           b"2026-004,taken@example.com,Belongs To Faculty,1A\n"
           b"2026-005,five@example.com,Unknown Section,9Z\n")
    before = account_count(db)
    preview = upload(stage, bad).json()
    assert preview["summary"]["errors"] == 4 and preview["summary"]["new"] == 1
    by_row = {r["row"]: r for r in preview["rows"]}
    assert by_row[2]["status"] == "new"
    assert "not valid" in by_row[3]["errors"][0]
    assert "repeats row 2" in by_row[4]["errors"][0]
    assert "different account" in by_row[5]["errors"][0]
    assert "does not exist" in by_row[6]["errors"][0]
    done = stage["admin"].post(f"/api/student-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json() == {"created": 1, "existing": 0, "skipped": 4,
                           "email_scheduled": 0, "already_committed": False}
    assert account_count(db) == before + 1
    assert stage["sent"] == []
    member = db.scalar(select(Account).where(Account.email == "ok@example.com"))
    assert member.display_name == "Fine Student"


def test_student_import_commit_is_idempotent(db, stage):
    preview = upload(stage).json()
    path = f"/api/student-imports/{preview['id']}/commit"
    first = stage["admin"].post(path)

    repeated = stage["admin"].post(path)

    assert first.status_code == 200
    assert repeated.status_code == 200
    assert repeated.json() == {"created": 3, "existing": 0, "skipped": 0,
                               "email_scheduled": 0, "already_committed": True}
    assert stage["sent"] == []


def test_student_import_requires_manual_invitation_send(db, stage):
    preview = upload(stage).json()

    result = stage["admin"].post(f"/api/student-imports/{preview['id']}/commit")

    assert result.status_code == 200, result.text
    assert result.json() == {"created": 3, "existing": 0, "skipped": 0,
                             "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []
    account = db.scalar(select(Account).where(Account.email == "ana@example.com"))
    assert account.status == "invited"
    assert db.scalar(select(func.count()).select_from(AccountToken).where(
        AccountToken.account_id == account.id)) == 0

    sent = stage["admin"].post(f"/api/accounts/{account.id}/send-link")

    assert sent.status_code == 200, sent.text
    assert stage["sent"] == ["ana@example.com"]
    assert db.scalar(select(func.count()).select_from(AccountToken).where(
        AccountToken.account_id == account.id)) == 1


def test_student_import_refuses_when_every_row_has_errors(db, stage):
    content = (b"student_number,email,display_name,section\n"
               b"2026-010,bad-email,Invalid Student,9Z\n")
    preview = upload(stage, content).json()
    before = account_count(db)

    refused = stage["admin"].post(f"/api/student-imports/{preview['id']}/commit")

    assert refused.status_code == 409
    assert refused.json()["error"]["code"] == "import_no_valid_rows"
    assert account_count(db) == before and stage["sent"] == []


def test_existing_student_is_reused_and_section_conflict_is_flagged(db, stage):
    first = upload(stage).json()
    stage["admin"].post(f"/api/student-imports/{first['id']}/commit")
    again = (b"student_number,email,display_name,section\n"
             b"2026-001,ana@example.com,Ana Reyes,1A\n"        # already in 1A -> fine
             b"2026-002,ben@example.com,Ben Cruz,1B\n")        # already in 1A -> conflict
    preview = upload(stage, again).json()
    assert [r["status"] for r in preview["rows"]] == ["existing", "error"]
    assert "different section" in preview["rows"][1]["errors"][0]


def test_reimporting_the_same_file_is_a_no_op(db, stage):
    first = upload(stage).json()
    stage["admin"].post(f"/api/student-imports/{first['id']}/commit")
    stage["sent"].clear()
    again = upload(stage).json()
    assert again["summary"] == {"new": 0, "existing": 3, "errors": 0, "total": 3}
    done = stage["admin"].post(f"/api/student-imports/{again['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json() == {"created": 0, "existing": 3, "skipped": 0,
                           "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []                                  # nobody is re-invited
    members = stage["admin"].get(f"/api/sections/{stage['sections']['1A']['id']}/members").json()
    assert len(members) == 2                                    # no duplicate placement


def test_xlsx_import_and_header_aliases(db, stage):
    book = openpyxl.Workbook()
    book.active.append(["Student No", "Email Address", "Name"])
    book.active.append(["2026-100", "xl@example.com", "Xl Student"])
    buffer = io.BytesIO()
    book.save(buffer)
    preview = upload(stage, buffer.getvalue(), "list.xlsx", term=False).json()
    assert preview["summary"]["new"] == 1


@pytest.mark.parametrize("middle_header", ["MiddleInitial", "Middle Initial"])
def test_student_import_combines_split_name_columns(tmp_path, middle_header):
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.append(["Student Number", "email", "lastName", "firstName", middle_header])
    sheet.append(["2026-200", "juan@example.com", "Dela Cruz", "Juan", "Adan"])
    sheet.append(["2026-201", "ana@example.com", "Reyes,", "Ana", None])
    path = tmp_path / "split-names.xlsx"
    book.save(path)

    rows = documents.read_student_rows(path, ".xlsx")

    assert [row["display_name"] for row in rows] == ["DELA CRUZ, JUAN A.", "REYES, ANA"]


def test_student_xlsx_import_reads_each_sheet_and_keeps_source_location(tmp_path):
    book = openpyxl.Workbook()
    first = book.active
    first.title = "1A"
    first.append(["Student Number", "email", "lastName", "firstName", "MiddleInitial"])
    first.append(["S-1", "one@example.com", "Cruz", "Ana", "Reyes"])
    second = book.create_sheet("2A")
    second.append(["Section 2A roster"])
    second.append([])
    second.append(["Student Number", "email", "lastName", "firstName", "Middle Initial"])
    second.append(["S-2", "two@example.com", "Santos", "Ben", None])
    path = tmp_path / "sectioned-students.xlsx"
    book.save(path)

    rows = documents.read_student_rows(path, ".xlsx")

    assert [row["display_name"] for row in rows] == ["CRUZ, ANA R.", "SANTOS, BEN"]
    assert [(row["source_sheet"], row["source_row"]) for row in rows] == [
        ("1A", 2), ("2A", 4)]


def test_file_validation(db, stage):
    assert upload(stage, CSV, "students.exe").status_code == 422
    assert upload(stage, b"this is not a zip", "students.xlsx").status_code == 422
    assert upload(stage, b"", "students.csv").status_code == 422
    missing = upload(stage, b"email,name\nx@example.com,X\n")
    assert missing.status_code == 422 and missing.json()["error"]["code"] == "columns_missing"
    assert upload(stage, "é,\xff".encode("latin-1") + b"\n", "s.csv").status_code == 422
    # sections need a term
    no_term = upload(stage, CSV, term=False).json()
    assert no_term["summary"]["errors"] == 2
    # nothing failed is left behind on disk
    leftovers = [p for p in stage["root"].rglob("*") if p.is_file() and p.suffix == ".part"]
    assert leftovers == []


def test_uploads_are_private_and_admin_only(db, stage):
    preview = upload(stage).json()
    assert preview["id"]
    stored = [p for p in stage["root"].rglob("*") if p.is_file()]
    assert len(stored) == 1 and "students" not in stored[0].name   # generated key, not user name
    faculty = Api("faculty@example.com")
    assert faculty.upload("/api/student-imports", "s.csv", CSV).status_code == 403
    assert faculty.get(f"/api/student-imports/{preview['id']}").status_code == 403


FACULTY_CSV = (b"email,display_name\r\n"
               b"teacher.one@example.com,Teacher One\r\n"
               b"teacher.two@example.com,Teacher Two\r\n")


def faculty_upload(stage, content=FACULTY_CSV, name="teachers.csv"):
    return stage["admin"].upload("/api/faculty-imports", name, content)


def test_faculty_import_preview_and_commit(db, stage):
    before = account_count(db)
    response = faculty_upload(stage)
    assert response.status_code == 201, response.text
    preview = response.json()
    assert preview["summary"] == {"new": 2, "existing": 0, "errors": 0, "total": 2}
    assert account_count(db) == before
    done = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json() == {"created": 2, "existing": 0,
                           "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []
    teacher = db.scalar(select(Account).where(Account.email == "teacher.one@example.com"))
    assert teacher.role == "faculty" and teacher.status == "invited"
    repeated = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert repeated.status_code == 200
    assert repeated.json() == {"created": 2, "existing": 0,
                               "email_scheduled": 0, "already_committed": True}
    assert stage["sent"] == []


def test_faculty_import_requires_manual_invitation_send(db, stage):
    preview = faculty_upload(stage).json()

    result = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")

    assert result.status_code == 200, result.text
    assert result.json() == {"created": 2, "existing": 0,
                             "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []
    account = db.scalar(select(Account).where(Account.email == "teacher.one@example.com"))
    assert account.status == "invited"
    assert db.scalar(select(func.count()).select_from(AccountToken).where(
        AccountToken.account_id == account.id)) == 0

    sent = stage["admin"].post(f"/api/accounts/{account.id}/send-link")

    assert sent.status_code == 200, sent.text
    assert stage["sent"] == ["teacher.one@example.com"]
    assert db.scalar(select(func.count()).select_from(AccountToken).where(
        AccountToken.account_id == account.id)) == 1


def test_faculty_import_removes_titles_and_recovers_attached_surname_initial(db, stage):
    preview = faculty_upload(
        stage,
        b"email,display_name\nteacher.name@example.com,MRS. TERESA D.MARFILLA\n",
    ).json()

    assert preview["summary"] == {"new": 1, "existing": 0, "errors": 0, "total": 1}
    assert preview["rows"][0]["display_name"] == "MARFILLA, TERESA D."
    done = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json()["email_scheduled"] == 0
    assert stage["sent"] == []
    teacher = db.scalar(select(Account).where(Account.email == "teacher.name@example.com"))
    assert (teacher.first_name, teacher.middle_name, teacher.last_name) == (
        "TERESA", "D.", "MARFILLA")


def test_faculty_import_reports_duplicates_and_non_faculty_accounts_without_partial_create(db, stage):
    make_account(db, "taken@example.com", "student", student_number="S-1")
    before = account_count(db)
    content = (b"email,display_name\n"
               b"first@example.com,First Teacher\n"
               b"not-an-email,Invalid Teacher\n"
               b"first@example.com,Duplicate Teacher\n"
               b"taken@example.com,Existing Student\n")
    preview = faculty_upload(stage, content).json()
    assert preview["summary"] == {"new": 1, "existing": 0, "errors": 3, "total": 4}
    rows = {row["row"]: row for row in preview["rows"]}
    assert "not valid" in rows[3]["errors"][0]
    assert "repeats row 2" in rows[4]["errors"][0]
    assert "different account" in rows[5]["errors"][0]
    response = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "import_has_errors"
    assert account_count(db) == before and stage["sent"] == []


def test_faculty_import_preview_edits_are_revalidated_and_persisted(db, stage):
    preview = faculty_upload(stage, b"email,display_name\nbroken-email,New Teacher\n").json()
    saved = stage["admin"].put(f"/api/faculty-imports/{preview['id']}", {"rows": [
        {"row": 2, "display_name": "Corrected Teacher", "email": "corrected@example.com",
         "college_id": stage["college"]["id"]},
    ]})
    assert saved.status_code == 200, saved.text
    assert saved.json()["summary"] == {"new": 1, "existing": 0, "errors": 0, "total": 1}
    assert saved.json()["rows"][0]["display_name"] == "TEACHER, CORRECTED"
    assert stage["sent"] == []

    done = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    assert done.json()["email_scheduled"] == 0
    assert stage["sent"] == []
    teacher = db.scalar(select(Account).where(Account.email == "corrected@example.com"))
    assert teacher.status == "invited"
    assert str(teacher.college_id) == stage["college"]["id"]
    assert stage["admin"].put(f"/api/faculty-imports/{preview['id']}", {"rows": [
        {"row": 2, "display_name": "Changed after commit", "email": "corrected@example.com"},
    ]}).status_code == 409


def test_faculty_import_skips_existing_faculty_and_supports_xlsx(db, stage):
    make_account(db, "existing-teacher@example.com", "faculty")
    book = openpyxl.Workbook()
    book.active.append(["Email Address", "Teacher Name"])
    book.active.append(["existing-teacher@example.com", "Existing Teacher"])
    book.active.append(["new-teacher@example.com", "New Teacher"])
    buffer = io.BytesIO()
    book.save(buffer)
    response = faculty_upload(stage, buffer.getvalue(), "teachers.xlsx")
    assert response.status_code == 201, response.text
    preview = response.json()
    assert preview["summary"] == {"new": 1, "existing": 1, "errors": 0, "total": 2}
    done = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert done.status_code == 200
    assert done.json() == {"created": 1, "existing": 1,
                           "email_scheduled": 0, "already_committed": False}
    assert stage["sent"] == []


def test_faculty_import_accepts_split_account_name_columns(db, stage):
    preview_response = faculty_upload(
        stage,
        b"email,first_name,middle_name,last_name,suffix\n"
        b"new-teacher@example.com,Dr. Ana,Marie,Dela Cruz,Jr.\n",
    )
    assert preview_response.status_code == 201, preview_response.text
    preview = preview_response.json()
    row = preview["rows"][0]
    assert (row["first_name"], row["middle_name"], row["last_name"], row["suffix"]) == (
        "Ana", "Marie", "Dela Cruz", "Jr")
    assert row["display_name"] == "DELA CRUZ, ANA M., Jr"
    edited = stage["admin"].put(f"/api/faculty-imports/{preview['id']}", {"rows": [
        {"row": row["row"], "first_name": "Alicia", "middle_name": "Marie",
         "last_name": "Dela Cruz", "suffix": "Jr", "email": row["email"],
         "college_id": stage["college"]["id"]},
    ]})
    assert edited.status_code == 200, edited.text
    preview = edited.json()

    done = stage["admin"].post(f"/api/faculty-imports/{preview['id']}/commit")
    assert done.status_code == 200, done.text
    account = db.scalar(select(Account).where(Account.email == "new-teacher@example.com"))
    assert (account.first_name, account.middle_name, account.last_name, account.suffix) == (
        "Alicia", "Marie", "Dela Cruz", "Jr")


def test_faculty_import_validation_and_role_access(stage):
    assert faculty_upload(stage, FACULTY_CSV, "teachers.exe").status_code == 422
    assert faculty_upload(stage, b"email,unknown_column\nx@example.com,X\n").status_code == 422
    faculty = Api("faculty@example.com")
    assert faculty.upload("/api/faculty-imports", "teachers.csv", FACULTY_CSV).status_code == 403


# ---------- prospectus ----------

def test_docx_accepts_compound_subject_codes(tmp_path):
    doc = Document()
    doc.add_paragraph("2nd YEAR — 1st Semester")
    table = doc.add_table(rows=1, cols=6)
    for cell, value in zip(table.rows[0].cells,
                           ("Subject Code", "Descriptive Title", "Lec", "Lab", "Units", "Pre-Requisite")):
        cell.text = value
    for values in (
            ("TTL 2 / EL 120", "Technology for Teaching and Learning 2", "2", "1", "3", "TTL 1"),):
        for cell, value in zip(table.add_row().cells, values):
            cell.text = value

    path = tmp_path / "compound-code.docx"
    doc.save(path)
    draft, warnings = documents.parse_prospectus(documents.read_lines(path, ".docx"))

    assert [(row["code"], row["year_level"], row["semester"]) for row in draft] == [
        ("TTL 2 / EL 120", 2, 1)]
    assert warnings == []

def test_docx_subject_rows_keep_their_year_and_semester_heading(tmp_path):
    doc = Document()
    sections = [
        ("1st YEAR — 1st Semester", [("BCA 1", "Accounting Plus", "6"),
                                    ("GEN ED 001", "Purposive Communication", "3")]),
        ("1st YEAR — 2nd Semester", [("AE 113", "Financial Accounting & Reporting", "6")]),
        ("2nd YEAR — 1st Semester", [("EnCC 213", "Market Research and Consumer", "3")]),
        ("2nd YEAR — 2nd Semester", [("EnCC 214", "Opportunity Seeking", "3")]),
        ("3rd YEAR — 1st Semester", [("EnCC 314", "Business Plan Preparation I", "4")]),
        ("3rd YEAR — 2nd Semester", [("SPT ELEC 343", "Franchising and Retail Management", "3")]),
    ]
    for heading, subjects in sections:
        doc.add_paragraph(heading)
        table = doc.add_table(rows=1, cols=5)
        for cell, value in zip(table.rows[0].cells,
                               ("Subject Code", "Descriptive Title", "Lec", "Lab", "Units")):
            cell.text = value
        for code, title, units in subjects:
            for cell, value in zip(table.add_row().cells, (code, title, "3", "0", units)):
                cell.text = value

    path = tmp_path / "prospectus.docx"
    doc.save(path)
    draft, warnings = documents.parse_prospectus(documents.read_lines(path, ".docx"))

    assert [(row["code"], row["year_level"], row["semester"]) for row in draft] == [
        ("BCA 1", 1, 1),
        ("GEN ED 001", 1, 1),
        ("AE 113", 1, 2),
        ("ENCC 213", 2, 1),
        ("ENCC 214", 2, 2),
        ("ENCC 314", 3, 1),
        ("SPT ELEC 343", 3, 2),
    ]
    assert warnings == []


def test_docx_table_without_a_clear_year_and_semester_heading_is_unplaced(tmp_path):
    doc = Document()
    doc.add_paragraph("1st YEAR — 1st Semester")
    for code, title in (("ENT 101", "Recognized Subject"),):
        table = doc.add_table(rows=1, cols=3)
        for cell, value in zip(table.rows[0].cells,
                               ("Subject Code", "Descriptive Title", "Units")):
            cell.text = value
        for cell, value in zip(table.add_row().cells, (code, title, "3")):
            cell.text = value
    table = doc.add_table(rows=1, cols=3)
    for cell, value in zip(table.rows[0].cells,
                           ("Subject Code", "Descriptive Title", "Units")):
        cell.text = value
    for cell, value in zip(table.add_row().cells, ("ENT 102", "Unplaced Subject", "4")):
        cell.text = value

    path = tmp_path / "missing-heading.docx"
    doc.save(path)
    draft, warnings = documents.parse_prospectus(documents.read_lines(path, ".docx"))

    assert [(row["code"], row["year_level"], row["semester"]) for row in draft] == [
        ("ENT 101", 1, 1), ("ENT 102", None, None)]
    assert any("no year level/semester" in warning for warning in warnings)


def test_docx_extracts_pre_requisites_from_labeled_table(tmp_path):
    doc = Document()
    doc.add_paragraph("1st YEAR — 2nd Semester")
    table = doc.add_table(rows=1, cols=6)
    for cell, value in zip(table.rows[0].cells, (
            "Subject Code", "Descriptive Title", "Lec", "Lab", "Units", "Pre-Requisite")):
        cell.text = value
    for values in (
            ("AE 113", "Financial Accounting & Reporting", "6", "0", "6", "BCA 1"),
            ("GEN ED 004", "Mathematics in the Modern World", "3", "0", "3", "")):
        for cell, value in zip(table.add_row().cells, values):
            cell.text = value

    path = tmp_path / "curriculum.docx"
    doc.save(path)
    draft, warnings = documents.parse_prospectus(documents.read_lines(path, ".docx"))

    assert [(row["code"], row["prerequisite"]) for row in draft] == [
        ("AE 113", "BCA 1"), ("GEN ED 004", "")]
    assert all(row["year_level"] == 1 and row["semester"] == 2 for row in draft)
    assert warnings == []


def docx_bytes(lines):
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


PROSPECTUS = ["BS Entrepreneurship Prospectus", "First Year", "First Semester",
              "ENT 101 Introduction to Entrepreneurship 3 3 0",
              "GE 101 Understanding the Self 3", "Second Semester",
              "ENT 102 Business Opportunity Analysis 3", "something odd ENT 9 broken"]


def test_direct_prospectus_upload_updates_existing_college_without_preview(db, stage):
    admin = stage["admin"]
    existing_subject = admin.post("/api/subjects", {
        "code": "GE 101", "title": "Existing", "units": "3",
        "college_id": stage["college"]["id"]})
    assert existing_subject.status_code == 201

    response = admin.upload("/api/prospectus-uploads", "prospectus.docx",
                           docx_bytes(PROSPECTUS),
                           {"operation": "update", "college_id": stage["college"]["id"]})

    assert response.status_code == 201, response.text
    assert response.json()["created"] == 2
    assert response.json()["skipped_existing"] == 1
    assert response.json()["college"]["id"] == stage["college"]["id"]
    assert db.scalar(select(func.count()).select_from(Subject)) == 3
    saved = db.scalar(select(ProspectusImport).where(ProspectusImport.status == "committed"))
    assert saved is not None and saved.file_id is not None


def test_direct_prospectus_upload_can_edit_a_draft_year_without_changing_master(db, stage):
    admin = stage["admin"]
    master = admin.post("/api/subjects", {
        "code": "GE 101", "title": "Current title", "units": "3",
        "college_id": stage["college"]["id"]}).json()
    start_year = max(calendar.school_today().year + 3, 2032)
    year = admin.post("/api/school-years", {
        "label": f"{start_year}-{start_year + 1}",
        "start_date": f"{start_year}-08-01", "end_date": f"{start_year + 1}-05-31",
        "terms": [
            {"name": "First", "sequence": 1, "start_date": f"{start_year}-08-01",
             "end_date": f"{start_year}-12-15"},
            {"name": "Second", "sequence": 2, "start_date": f"{start_year}-12-16",
             "end_date": f"{start_year + 1}-05-31"},
        ],
    }).json()

    response = admin.upload(
        "/api/prospectus-uploads", "prospectus.docx", docx_bytes(PROSPECTUS),
        {"operation": "update", "college_id": stage["college"]["id"],
         "school_year_id": year["id"]})

    assert response.status_code == 201, response.text
    assert response.json()["created"] == 2
    assert response.json()["skipped_existing"] == 1
    assert response.json()["school_year_id"] == year["id"]
    current = admin.get("/api/subjects").json()
    draft = admin.get(f"/api/subjects?school_year_id={year['id']}").json()
    assert len(current) == 1 and current[0]["id"] == master["id"]
    assert next(subject for subject in draft if subject["code"] == "GE 101")["title"] \
        == "Current title"
    assert {subject["code"] for subject in draft} == {"GE 101", "ENT 101", "ENT 102"}


def test_direct_prospectus_upload_creates_college_atomically(db, stage):
    response = stage["admin"].upload(
        "/api/prospectus-uploads", "prospectus.docx", docx_bytes(PROSPECTUS),
        {"operation": "add", "college_code": "NEW", "college_name": "New College"})

    assert response.status_code == 201, response.text
    assert response.json()["college"]["code"] == "NEW"
    assert response.json()["created"] == 3
    college = db.scalar(select(College).where(College.code == "NEW"))
    subjects = db.scalars(select(Subject).where(Subject.college_id == college.id)).all()
    assert len(subjects) == 3


def test_direct_prospectus_upload_rejects_unreadable_file_without_creating_college(db, stage):
    response = stage["admin"].upload(
        "/api/prospectus-uploads", "empty.docx", docx_bytes(["Nothing"]),
        {"operation": "add", "college_code": "EMPTY", "college_name": "Empty College"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "prospectus_no_subjects"
    assert db.scalar(select(College.id).where(College.code == "EMPTY")) is None
    assert db.scalar(select(func.count()).select_from(Subject)) == 0


def test_prospectus_extraction_review_and_commit(db, stage):
    admin = stage["admin"]
    existing_subject = admin.post("/api/subjects", {
        "code": "GE 101", "title": "Existing", "units": "3",
        "college_id": stage["college"]["id"]})
    assert existing_subject.status_code == 201, existing_subject.text
    created = admin.upload("/api/prospectus-imports", "prospectus.docx", docx_bytes(PROSPECTUS))
    assert created.status_code == 201, created.text
    draft = created.json()
    review = admin.get(
        f"/api/prospectus-imports/{draft['id']}?college_id={stage['college']['id']}")
    assert review.status_code == 200, review.text
    rows = {r["code"]: r for r in review.json()["subjects"]}
    assert rows["ENT 101"]["title"] == "Introduction to Entrepreneurship"
    assert rows["ENT 101"]["units"] == "3" and rows["ENT 101"]["year_level"] == 1
    assert rows["ENT 102"]["semester"] == 2 and rows["GE 101"]["exists"] is True
    assert draft["revision"] == 1
    assert db.scalar(select(func.count()).select_from(Subject)) == 1     # nothing created yet

    edited = [{"code": r["code"], "title": r["title"], "units": r["units"],
               "year_level": r["year_level"], "semester": r["semester"],
               "prerequisite": r["prerequisite"]}
              for r in draft["subjects"]]
    edited[0]["title"] = "Intro to Entrepreneurship (reviewed)"
    edited[0]["prerequisite"] = "BCA 1"
    saved = admin.put(f"/api/prospectus-imports/{draft['id']}",
                      {"expected_revision": 1, "subjects": edited})
    assert saved.status_code == 200 and saved.json()["revision"] == 2
    stale = admin.put(f"/api/prospectus-imports/{draft['id']}",
                      {"expected_revision": 1, "subjects": edited})
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "draft_revision_conflict"

    done = admin.post(f"/api/prospectus-imports/{draft['id']}/commit",
                      prospectus_commit(stage, 2))
    assert done.status_code == 200 and done.json() == {"created": 2, "skipped_existing": 1}
    subject = db.scalar(select(Subject).where(Subject.code == "ENT 101"))
    assert subject.title == "Intro to Entrepreneurship (reviewed)"
    assert subject.prerequisite == "BCA 1"
    assert str(subject.college_id) == stage["college"]["id"]
    existing = db.scalar(select(Subject).where(Subject.code == "GE 101"))
    assert existing.title == "Existing"                                   # never overwritten
    assert str(existing.college_id) == stage["college"]["id"]
    again = admin.post(f"/api/prospectus-imports/{draft['id']}/commit",
                       prospectus_commit(stage, 2))
    assert again.status_code == 409


def test_prospectus_same_code_in_another_college_is_created(db, stage):
    admin = stage["admin"]
    other_college = admin.post("/api/colleges", {
        "code": "OTHER", "name": "Other College"}).json()
    existing = admin.post("/api/subjects", {
        "code": "GE 101", "title": "Other college subject", "units": "3",
        "college_id": other_college["id"]})
    assert existing.status_code == 201, existing.text

    created = admin.upload("/api/prospectus-imports", "prospectus.docx",
                           docx_bytes(PROSPECTUS))
    assert created.status_code == 201, created.text
    draft = created.json()
    review = admin.get(
        f"/api/prospectus-imports/{draft['id']}?college_id={stage['college']['id']}")
    assert review.status_code == 200, review.text
    assert next(row for row in review.json()["subjects"] if row["code"] == "GE 101")[
        "exists"] is False

    done = admin.post(f"/api/prospectus-imports/{draft['id']}/commit",
                      prospectus_commit(stage, 1))
    assert done.status_code == 200, done.text
    assert done.json() == {"created": 3, "skipped_existing": 0}
    matching = db.scalars(select(Subject).where(Subject.code == "GE 101")).all()
    assert len(matching) == 2
    assert {str(subject.college_id) for subject in matching} == {
        stage["college"]["id"], other_college["id"]}


def test_prospectus_review_returns_extracted_prerequisite_and_placement(stage):
    doc = Document()
    doc.add_paragraph("1st YEAR — 2nd Semester")
    table = doc.add_table(rows=1, cols=6)
    for cell, value in zip(table.rows[0].cells, (
            "Subject Code", "Descriptive Title", "Lec", "Lab", "Units", "Pre-Requisite")):
        cell.text = value
    for cell, value in zip(table.add_row().cells, (
            "AE 113", "Financial Accounting & Reporting", "6", "0", "6", "BCA 1")):
        cell.text = value
    buffer = io.BytesIO()
    doc.save(buffer)

    response = stage["admin"].upload(
        "/api/prospectus-imports", "curriculum.docx", buffer.getvalue())

    assert response.status_code == 201, response.text
    subject = response.json()["subjects"][0]
    assert subject["code"] == "AE 113"
    assert subject["prerequisite"] == "BCA 1"
    assert subject["year_level"] == 1 and subject["semester"] == 2


def test_subject_prerequisite_can_be_edited_through_catalog_api(stage):
    admin = stage["admin"]
    created = admin.post("/api/subjects", {
        "code": "AE 113", "title": "Financial Accounting", "units": "6",
        "prerequisite": " BCA 1 "})
    assert created.status_code == 201, created.text
    subject = created.json()
    assert subject["prerequisite"] == "BCA 1"

    updated = admin.patch(f"/api/subjects/{subject['id']}", {"prerequisite": "AE 112"})
    assert updated.status_code == 200, updated.text
    assert updated.json()["prerequisite"] == "AE 112"


def test_prospectus_commit_requires_an_active_college(db, stage):
    admin = stage["admin"]
    draft = admin.upload("/api/prospectus-imports", "prospectus.docx",
                         docx_bytes(PROSPECTUS)).json()
    inactive = admin.post("/api/colleges", {
        "code": "OLD", "name": "Inactive College", "status": "inactive"}).json()

    refused = admin.post(f"/api/prospectus-imports/{draft['id']}/commit",
                         prospectus_commit(stage, draft["revision"], inactive["id"]))
    assert refused.status_code == 409
    assert refused.json()["error"]["code"] == "college_inactive"
    assert db.scalar(select(func.count()).select_from(Subject)) == 0

    committed = admin.post(f"/api/prospectus-imports/{draft['id']}/commit",
                           prospectus_commit(stage, draft["revision"]))
    assert committed.status_code == 200
    assert all(str(subject.college_id) == stage["college"]["id"]
               for subject in db.scalars(select(Subject)).all())


def test_invalid_draft_cannot_commit_and_manual_entry_works(db, stage):
    admin = stage["admin"]
    manual = admin.post("/api/prospectus-imports")
    assert manual.status_code == 201 and manual.json()["subjects"] == []
    pid = manual.json()["id"]
    assert admin.post(f"/api/prospectus-imports/{pid}/commit",
                      prospectus_commit(stage, 1)).status_code == 422
    admin.put(f"/api/prospectus-imports/{pid}", {"expected_revision": 1, "subjects": [
        {"code": "ENT 201", "title": "Marketing", "units": "3", "year_level": 2, "semester": 1},
        {"code": "", "title": "No code", "units": "abc"}]})
    refused = admin.post(f"/api/prospectus-imports/{pid}/commit",
                         prospectus_commit(stage, 2))
    assert refused.status_code == 409 and refused.json()["error"]["code"] == "draft_has_errors"
    assert db.scalar(select(func.count()).select_from(Subject)) == 0     # no partial commit


def test_unreadable_prospectus_falls_back_to_manual(db, stage):
    blank = stage["admin"].upload("/api/prospectus-imports", "scan.docx", docx_bytes(["Nothing"]))
    assert blank.status_code == 201
    assert blank.json()["subjects"] == [] and any("manually" in w for w in blank.json()["warnings"])
    fake_pdf = stage["admin"].upload("/api/prospectus-imports", "scan.pdf", b"not a pdf at all")
    assert fake_pdf.status_code == 422
