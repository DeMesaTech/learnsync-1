"""Reviewed student/legacy prospectus imports and direct atomic prospectus uploads."""
from decimal import Decimal, InvalidOperation
from pathlib import Path
from zipfile import BadZipFile

from docx.opc.exceptions import PackageNotFoundError
from fastapi import HTTPException
from openpyxl.utils.exceptions import InvalidFileException
from pydantic import EmailStr, TypeAdapter, ValidationError
from pypdf.errors import PdfReadError
from sqlalchemy import select

from app.errors import fail
from app.features.accounts.commands import audit
from app.features.accounts.models import Account, AuditEvent, now
from app.features.accounts.names import (
    StudentName,
    canonical_suffix,
    format_student_name,
    split_student_name,
    suffix_from_last_name,
)
from app.features.files.storage import path_of, save_upload

from . import commands, documents
from .models import (
    College,
    ProspectusImport,
    Section,
    SectionMember,
    StudentImport,
    Subject,
)
from .schemas import CollegeInput

EMAIL = TypeAdapter(EmailStr)
STUDENT_TYPES = {".csv", ".xlsx"}
PROSPECTUS_TYPES = {".pdf", ".docx", ".xlsx", ".csv"}


# ---------- students ----------

def validate_students(db, rows, term_id):
    """Check every row against the file and the database; returns per-row results."""
    sections = {s.name: s for s in db.scalars(select(Section).where(Section.term_id == term_id))} \
        if term_id else {}
    seen_email, seen_number, out = {}, {}, []

    def source_row(raw):
        if raw.get("source_sheet"):
            return f"worksheet {raw['source_sheet']} row {raw['source_row']}"
        return f"row {raw['row']}"

    for raw in rows:
        errors = []
        email = raw["email"].strip().lower()
        number = raw["student_number"].strip()
        if raw.get("first_name") or raw.get("last_name"):
            last_name, detected_suffix = suffix_from_last_name(raw.get("last_name", ""))
            name_parts = StudentName(
                raw.get("first_name", "").strip(),
                raw.get("middle_name", "").strip(),
                last_name.strip(),
                canonical_suffix(raw.get("suffix")) or detected_suffix,
            )
        else:
            name_parts = split_student_name(raw["display_name"].strip())
        name = format_student_name(name_parts)
        try:
            email = str(EMAIL.validate_python(email)).lower()
        except ValidationError:
            errors.append("Email address is not valid.")
        if not number or len(number) > 50:
            errors.append("Student number is required (max 50 characters).")
        if not name_parts.first_name or not name_parts.last_name:
            errors.append("First and last names are required.")
        if not name or len(name) > 150:
            errors.append("Name is required (max 150 characters).")
        if email in seen_email:
            errors.append(f"Email repeats {seen_email[email]}.")
        if number in seen_number:
            errors.append(f"Student number repeats {seen_number[number]}.")
        seen_email.setdefault(email, source_row(raw))
        seen_number.setdefault(number, source_row(raw))
        section = raw.get("section", "").strip()
        if section and not term_id:
            errors.append("Choose a term to assign sections.")
        elif section and section not in sections:
            errors.append(f'Section "{section}" does not exist in this term.')
        status = "new"
        by_email = db.scalar(select(Account).where(Account.email == email))
        by_number = db.scalar(select(Account).where(Account.student_number == number)) \
            if number else None
        if by_email and (by_email.role != "student" or by_email.student_number != number):
            errors.append("Email already belongs to a different account.")
        elif by_number and not by_email:
            errors.append("Student number already belongs to a different account.")
        elif by_email:
            status = "existing"
            current = db.scalar(select(SectionMember).where(
                SectionMember.term_id == term_id, SectionMember.student_id == by_email.id,
                SectionMember.status == "active")) if term_id else None
            if section and current and section in sections and current.section_id != sections[section].id:
                errors.append("Student already belongs to a different section this term.")
        result = {"row": raw["row"], "student_number": number, "email": email,
                  "display_name": name, "first_name": name_parts.first_name,
                  "middle_name": name_parts.middle_name, "last_name": name_parts.last_name,
                  "suffix": name_parts.suffix, "section": section,
                  "status": "error" if errors else status, "errors": errors}
        if raw.get("source_sheet"):
            result["source_sheet"] = raw["source_sheet"]
            result["source_row"] = raw["source_row"]
        out.append(result)
    return out


def summarize(results):
    return {"new": sum(r["status"] == "new" for r in results),
            "existing": sum(r["status"] == "existing" for r in results),
            "errors": sum(r["status"] == "error" for r in results), "total": len(results)}


def student_preview(db, imp):
    results = validate_students(db, imp.rows, imp.term_id)
    return {"id": imp.id, "status": imp.status, "term_id": imp.term_id,
            "summary": summarize(results), "rows": results}


def create_student_import(db, actor, upload, term_id, section_id=None):
    if term_id:
        commands.open_term(db, term_id)
    scoped_section = None
    if section_id is not None:
        if term_id is None:
            fail(422, "section_requires_term", "Choose a term when importing into a section.")
        scoped_section = commands.get_or_404(db, Section, section_id, "Section")
        if scoped_section.term_id != term_id:
            fail(422, "section_wrong_term", "The selected section does not belong to this term.")
    file = save_upload(db, upload, "student_import", actor, STUDENT_TYPES)
    try:
        rows = documents.read_student_rows(path_of(file), Path(file.original_name).suffix.lower())
    except HTTPException:
        raise
    except Exception:   # noqa: BLE001 - corrupt spreadsheets must not become a 500
        fail(422, "file_unreadable", "This file could not be read. Check that it opens in Excel.")
    if scoped_section is not None:
        rows = [row for row in rows
                if not str(row.get("section", "")).strip()
                or str(row.get("section", "")).strip().casefold() == scoped_section.name.casefold()]
        for row in rows:
            row["section"] = scoped_section.name
    imp = StudentImport(file_id=file.id, term_id=term_id, rows=rows, created_by=actor.id)
    db.add(imp)
    audit(db, actor, "student_import.previewed", "student_import", file.id,
          {"rows": len(rows)})
    db.commit()
    return imp


def commit_student_import(db, actor, import_id):
    imp = db.scalar(select(StudentImport).where(StudentImport.id == import_id).with_for_update())
    if not imp:
        fail(404, "not_found", "Import not found.")
    if imp.status == "committed":
        event = db.scalar(select(AuditEvent).where(
            AuditEvent.action == "student_import.committed",
            AuditEvent.entity_type == "student_import",
            AuditEvent.entity_id == str(imp.id),
        ))
        if not event:
            fail(409, "import_result_unavailable", "This import was committed, but its result is unavailable.")
        return {**event.details, "email_scheduled": 0, "already_committed": True}
    if imp.term_id:
        commands.open_term(db, imp.term_id)
    results = validate_students(db, imp.rows, imp.term_id)   # re-check: data may have changed
    importable = [row for row in results if row["status"] != "error"]
    skipped = len(results) - len(importable)
    if not importable:
        fail(409, "import_no_valid_rows", "There are no valid rows to import.")
    sections = {s.name: s for s in db.scalars(
        select(Section).where(Section.term_id == imp.term_id))} if imp.term_id else {}
    created = 0
    for r in importable:
        if r["status"] == "new":
            account = Account(email=r["email"], display_name=r["display_name"], role="student",
                              first_name=r["first_name"], middle_name=r["middle_name"],
                              last_name=r["last_name"], suffix=r["suffix"],
                              student_number=r["student_number"], status="invited")
            db.add(account)
            db.flush()
            created += 1
        else:
            account = db.scalar(select(Account).where(Account.email == r["email"]))
        if r["section"]:
            section = sections[r["section"]]
            commands.place_in_section(db, section, account.id)
    imp.status, imp.committed_at = "committed", now()
    audit(db, actor, "student_import.committed", "student_import", imp.id,
          {"created": created, "existing": len(importable) - created, "skipped": skipped})
    db.commit()
    return {"created": created, "existing": len(importable) - created, "skipped": skipped,
            "email_scheduled": 0, "already_committed": False}


# ---------- prospectus ----------

def validate_draft(db, draft, college_id=None, school_year_id=None):
    existing = set()
    if college_id is not None:
        existing = set(db.scalars(select(Subject.code).where(
            Subject.college_id == college_id,
            Subject.school_year_id == school_year_id)))
    seen, out = set(), []
    for index, row in enumerate(draft, start=1):
        errors = []
        code = str(row.get("code", "")).strip().upper()
        title = str(row.get("title", "")).strip()
        if not code or len(code) > 30:
            errors.append("Code is required.")
        if not title or len(title) > 200:
            errors.append("Title is required.")
        try:
            units = Decimal(str(row.get("units", "")))
            if not 0 <= units <= 99:
                raise InvalidOperation
        except InvalidOperation:
            units = None
            errors.append("Units must be a number from 0 to 99.")
        year, sem = row.get("year_level"), row.get("semester")
        prerequisite = str(row.get("prerequisite") or "").strip()
        if len(prerequisite) > 300:
            errors.append("Pre-requisite must be at most 300 characters.")
        if year is not None and not (isinstance(year, int) and 1 <= year <= 6):
            errors.append("Year level must be 1-6 or empty.")
        if sem is not None and not (isinstance(sem, int) and 1 <= sem <= 4):
            errors.append("Semester must be 1-4 or empty.")
        if code in seen:
            errors.append("Code repeats earlier in this draft.")
        seen.add(code)
        out.append({"index": index, "code": code, "title": title,
                    "units": None if units is None else str(units), "year_level": year,
                    "semester": sem, "prerequisite": prerequisite,
                    "exists": code in existing, "errors": errors})
    return out


def prospectus_view(db, imp, college_id=None):
    return {"id": imp.id, "status": imp.status, "revision": imp.revision,
            "warnings": imp.warnings,
            "subjects": validate_draft(db, imp.draft, college_id)}


def create_prospectus_import(db, actor, upload):
    if upload is None:   # manual entry fallback when no file can be read
        imp = ProspectusImport(created_by=actor.id, warnings=["Manual entry: no file uploaded."])
    else:
        file = save_upload(db, upload, "prospectus", actor, PROSPECTUS_TYPES)
        ext = Path(file.original_name).suffix.lower()
        try:
            lines = documents.read_lines(path_of(file), ext)
        except Exception:   # noqa: BLE001 - any parser failure falls back to manual entry
            lines = []
        draft, warnings = documents.parse_prospectus(lines)
        if not lines:
            warnings.insert(0, "The file could not be read as text (scanned documents are not "
                               "supported). Enter subjects manually.")
        imp = ProspectusImport(file_id=file.id, draft=draft, warnings=warnings,
                               created_by=actor.id)
    db.add(imp)
    db.flush()
    audit(db, actor, "prospectus.uploaded", "prospectus_import", imp.id, {"rows": len(imp.draft)})
    db.commit()
    return imp


def locked_draft(db, import_id, expected_revision):
    imp = db.scalar(select(ProspectusImport).where(ProspectusImport.id == import_id)
                    .with_for_update())
    if not imp:
        fail(404, "not_found", "Prospectus import not found.")
    if imp.status != "draft":
        fail(409, "import_committed", "This prospectus was already committed.")
    if imp.revision != expected_revision:
        fail(409, "draft_revision_conflict",
             "This draft changed elsewhere. Reload it before saving.")
    return imp


def save_prospectus_draft(db, actor, import_id, expected_revision, subjects):
    imp = locked_draft(db, import_id, expected_revision)
    imp.draft = [s.model_dump(mode="json") for s in subjects]
    imp.revision += 1
    db.commit()
    return imp


def commit_prospectus(db, actor, import_id, expected_revision, college_id):
    imp = locked_draft(db, import_id, expected_revision)
    college = db.scalar(select(College).where(College.id == college_id).with_for_update())
    if not college:
        fail(404, "college_not_found", "College not found.")
    if college.status != "active":
        fail(409, "college_inactive", "Choose an active college for this prospectus.")
    rows = validate_draft(db, imp.draft, college.id)
    if not rows:
        fail(422, "draft_empty", "Add at least one subject before committing.")
    if any(r["errors"] for r in rows):
        fail(409, "draft_has_errors", "Fix the highlighted subjects. Nothing was created.")
    created = 0
    for r in rows:
        if r["exists"]:
            continue   # existing catalog entries are never overwritten by an import
        db.add(Subject(code=r["code"], title=r["title"], units=Decimal(r["units"]),
                       year_level=r["year_level"], semester=r["semester"],
                       prerequisite=r["prerequisite"],
                       college_id=college.id))
        created += 1
    imp.status, imp.committed_at = "committed", now()
    audit(db, actor, "prospectus.committed", "prospectus_import", imp.id,
          {"created": created, "skipped_existing": len(rows) - created,
           "college_id": str(college.id)})
    db.commit()
    return {"created": created, "skipped_existing": len(rows) - created}


def upload_prospectus(db, actor, upload, college_id, college_data: CollegeInput | None,
                      school_year_id=None):
    if (college_id is None) == (college_data is None):
        fail(422, "college_selection_required",
             "Choose an existing college or provide details for a new college.")
    if school_year_id is not None:
        year = commands.editable_prospectus_year(db, school_year_id)
        commands.ensure_prospectus_version(db, year)

    college = None
    if college_id is not None:
        college = db.scalar(select(College).where(College.id == college_id).with_for_update())
        if not college:
            fail(404, "college_not_found", "College not found.")
        if college.status != "active":
            fail(409, "college_inactive", "Choose an active college for this prospectus.")

    stored_file = None
    try:
        stored_file = save_upload(db, upload, "prospectus", actor, PROSPECTUS_TYPES)
        ext = Path(stored_file.original_name).suffix.lower()
        try:
            lines = documents.read_lines(path_of(stored_file), ext)
        except (OSError, UnicodeError, ValueError, EOFError, BadZipFile,
                InvalidFileException, PackageNotFoundError, PdfReadError):
            fail(422, "prospectus_unreadable",
                 "The prospectus could not be read. Upload a valid text-based document.")
        draft, warnings = documents.parse_prospectus(lines)
        if not draft:
            fail(422, "prospectus_no_subjects",
                 "No subjects were extracted. Check the file format and subject table.")
        if any(warning.startswith("Could not read:") for warning in warnings):
            fail(422, "prospectus_rows_unreadable",
                 "Some subject rows could not be read. Nothing was imported.")
        warnings = [
            "Some subjects have no year or semester placement. They were imported as unplaced; "
            "edit their placement in the Prospectus catalog."
            if warning.startswith("Some subjects have no year level/semester") else warning
            for warning in warnings
        ]

        if college_data is not None:
            college = commands.prepare_college(db, actor, college_data)
        rows = validate_draft(db, draft, college.id, school_year_id)
        invalid_rows = [row for row in rows if row["errors"]]
        if invalid_rows:
            fail(422, "prospectus_rows_invalid",
                 "Some extracted subject rows are invalid. Nothing was imported.",
                 {"subjects": ", ".join(row["code"] or f"row {row['index']}"
                                        for row in invalid_rows)})

        imp = ProspectusImport(file_id=stored_file.id, draft=draft, warnings=warnings,
                               status="committed", created_by=actor.id, committed_at=now())
        db.add(imp)
        db.flush()
        created = 0
        for row in rows:
            if row["exists"]:
                continue
            db.add(Subject(code=row["code"], title=row["title"], units=Decimal(row["units"]),
                           year_level=row["year_level"], semester=row["semester"],
                           prerequisite=row["prerequisite"], college_id=college.id,
                           school_year_id=school_year_id))
            created += 1
        audit(db, actor, "prospectus.uploaded", "prospectus_import", imp.id,
              {"rows": len(draft), "college_id": str(college.id)})
        audit(db, actor, "prospectus.committed", "prospectus_import", imp.id,
              {"created": created, "skipped_existing": len(rows) - created,
               "college_id": str(college.id)})
        db.commit()
        result = {"college": {"id": college.id, "code": college.code, "name": college.name},
                  "created": created, "skipped_existing": len(rows) - created,
                  "warnings": warnings}
        if school_year_id is not None:
            result["school_year_id"] = school_year_id
        return result
    except Exception:
        db.rollback()
        if stored_file is not None:
            path_of(stored_file).unlink(missing_ok=True)
        raise
