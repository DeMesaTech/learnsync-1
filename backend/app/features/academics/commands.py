import re

from fastapi import HTTPException
from sqlalchemy import delete, select, text, update
from sqlalchemy.exc import IntegrityError

from app.errors import fail
from app.features.accounts.commands import (
    audit,
    issue_token,
    reject_duplicate_full_name,
    send_link,
    send_links,
)
from app.features.accounts.models import Account, AccountToken, AuthSession, now
from app.features.assessments.models import AssessmentSection, AttendanceSession
from app.features.teaching.models import (
    AnnouncementSection,
    LearningItemSection,
    TeachingCoverage,
)

from . import calendar
from .access import writable_term
from .models import (
    AcademicTerm,
    College,
    Enrollment,
    EnrollmentException,
    Offering,
    OfferingSection,
    SchoolYear,
    Section,
    SectionMember,
    Subject,
)

# ---------- lookups and guards ----------

def get_or_404(db, model, ident, label):
    row = db.get(model, ident)
    if not row:
        fail(404, "not_found", f"{label} not found.")
    return row


def open_term(db, term_id):
    return writable_term(db, term_id)


def account_with_role(db, account_id, role):
    account = db.get(Account, account_id)
    if not account or account.role != role or account.status == "inactive":
        fail(422, "account_invalid", f"Choose an existing {role} account that is not inactive.")
    return account


# ---------- school years and terms ----------

def create_school_year(db, actor, data):
    if db.scalar(select(SchoolYear.id).where(SchoolYear.label == data.label)):
        fail(409, "school_year_exists", "A school year with this label already exists.")
    overlapping_year = db.scalar(select(SchoolYear.id).where(
        SchoolYear.start_date <= data.end_date, SchoolYear.end_date >= data.start_date))
    if overlapping_year:
        fail(409, "school_year_dates_overlap",
             "These dates overlap an existing school year.")
    for item in data.terms:
        overlapping_term = db.scalar(select(AcademicTerm.id).where(
            AcademicTerm.start_date <= item.end_date,
            AcademicTerm.end_date >= item.start_date))
        if overlapping_term:
            fail(409, "academic_term_dates_overlap",
                 "A semester cannot overlap another semester.")
    year = SchoolYear(label=data.label, start_date=data.start_date, end_date=data.end_date)
    try:
        db.add(year)
        db.flush()
        for item in data.terms:
            term = AcademicTerm(school_year_id=year.id, name=item.name, sequence=item.sequence,
                                start_date=item.start_date, end_date=item.end_date, status="draft")
            db.add(term)
            db.flush()
        audit(db, actor, "school_year.created", "school_year", year.id, {"label": year.label})
        db.commit()
    except IntegrityError as error:
        db.rollback()
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint == "school_year_label_key":
            fail(409, "school_year_exists", "A school year with this label already exists.")
        if constraint == "school_year_dates_no_overlap":
            fail(409, "school_year_dates_overlap",
                 "These dates overlap an existing school year.")
        if constraint == "academic_term_dates_no_overlap":
            fail(409, "academic_term_dates_overlap",
                 "A semester cannot overlap another semester.")
        raise
    return year


def update_school_year(db, actor, school_year_id, data):
    db.execute(text("SELECT pg_advisory_xact_lock(740292107)"))
    year = db.scalar(select(SchoolYear).where(
        SchoolYear.id == school_year_id).with_for_update())
    if not year:
        fail(404, "not_found", "School year not found.")
    terms = db.scalars(select(AcademicTerm).where(
        AcademicTerm.school_year_id == year.id).order_by(
            AcademicTerm.sequence).with_for_update()).all()
    if len(terms) != 2 or any(term.status != "draft" for term in terms):
        fail(409, "school_year_not_draft",
             "School-year details can only be changed before either semester is scheduled or activated.")
    overlapping_year = db.scalar(select(SchoolYear.id).where(
        SchoolYear.id != year.id,
        SchoolYear.start_date <= data.end_date,
        SchoolYear.end_date >= data.start_date))
    if overlapping_year:
        fail(409, "school_year_dates_overlap",
             "These dates overlap an existing school year.")
    for item in data.terms:
        overlapping_term = db.scalar(select(AcademicTerm.id).where(
            AcademicTerm.school_year_id != year.id,
            AcademicTerm.start_date <= item.end_date,
            AcademicTerm.end_date >= item.start_date))
        if overlapping_term:
            fail(409, "academic_term_dates_overlap",
                 "A semester cannot overlap another semester.")

    year.label = data.label
    year.start_date = data.start_date
    year.end_date = data.end_date
    terms_by_sequence = {term.sequence: term for term in terms}
    for item in data.terms:
        term = terms_by_sequence[item.sequence]
        term.name = item.name
        term.start_date = item.start_date
        term.end_date = item.end_date
    audit(db, actor, "school_year.updated", "school_year", year.id,
          {"label": year.label, "start_date": year.start_date.isoformat(),
           "end_date": year.end_date.isoformat(),
           "terms": [{"name": term.name, "sequence": term.sequence,
                      "start_date": term.start_date.isoformat(),
                      "end_date": term.end_date.isoformat()} for term in terms]})
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint == "school_year_label_key":
            fail(409, "school_year_exists", "A school year with this label already exists.")
        if constraint == "school_year_dates_no_overlap":
            fail(409, "school_year_dates_overlap",
                 "These dates overlap an existing school year.")
        if constraint == "academic_term_dates_no_overlap":
            fail(409, "academic_term_dates_overlap",
                 "A semester cannot overlap another semester.")
        raise
    return year


def copy_structure(db, actor, source, target, offerings):
    """Copy sections (without students) and optionally offerings (without enrollments)."""
    if source.id == target.id:
        fail(422, "copy_same_term", "Choose a different source term.")
    mapping = {}
    for section in db.scalars(select(Section).where(Section.term_id == source.id)):
        new = Section(term_id=target.id, name=section.name, year_level=section.year_level,
                      college_id=section.college_id)
        db.add(new)
        db.flush()
        mapping[section.id] = new.id
    if offerings:
        for offering in db.scalars(select(Offering).where(Offering.term_id == source.id,
                                                          Offering.status == "active")):
            subject = subject_for_term(db, target, offering.subject_id)
            new = Offering(subject_id=subject.id, term_id=target.id,
                           faculty_id=offering.faculty_id)
            db.add(new)
            db.flush()
            for link in db.scalars(select(OfferingSection)
                                   .where(OfferingSection.offering_id == offering.id)):
                db.add(OfferingSection(offering_id=new.id, section_id=mapping[link.section_id],
                                       subject_id=subject.id))
    audit(db, actor, "term.structure_copied", "term", target.id,
          {"source_term_id": str(source.id), "offerings": offerings})


def copy_term_structure(db, actor, term_id, source_term_id, offerings):
    target = open_term(db, term_id)
    if db.scalar(select(Section.id).where(Section.term_id == target.id)):
        fail(409, "term_not_empty", "Copy structure only into a term without sections.")
    copy_structure(db, actor, get_or_404(db, AcademicTerm, source_term_id, "Source term"),
                   target, offerings)
    db.commit()


def update_term(db, actor, term_id, data):
    term = db.scalar(select(AcademicTerm).where(
        AcademicTerm.id == term_id).with_for_update())
    if not term:
        fail(404, "not_found", "Term not found.")
    if term.status not in {"draft", "scheduled", "active"}:
        fail(409, "term_read_only",
             "Only draft, scheduled, or active semester calendar details can be changed.")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(term, field, value)
    if term.end_date <= term.start_date:
        fail(422, "term_dates", "Semester end date must be after its start date.")
    if term.status == "active" and not calendar.is_within_schedule(term, calendar.school_today()):
        fail(422, "active_term_dates",
             "An active semester's dates must continue to include today's school-local date.")
    year = get_or_404(db, SchoolYear, term.school_year_id, "School year")
    if term.start_date < year.start_date or term.end_date > year.end_date:
        fail(422, "term_outside_school_year", "Semester dates must fall within the school-year dates.")
    siblings = db.scalars(select(AcademicTerm).where(
        AcademicTerm.school_year_id == year.id,
        AcademicTerm.id != term.id).order_by(AcademicTerm.sequence)).all()
    for sibling in siblings:
        if term.start_date <= sibling.end_date and term.end_date >= sibling.start_date:
            fail(422, "academic_term_dates_overlap", "Semester dates cannot overlap another semester.")
        if (sibling.sequence < term.sequence and sibling.start_date >= term.start_date) \
                or (sibling.sequence > term.sequence and sibling.start_date <= term.start_date):
            fail(422, "term_sequence_order", "Semester dates must follow their sequence order.")
    audit(db, actor, "term.updated", "term", term.id, data.model_dump(mode="json",
                                                                    exclude_none=True))
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint == "academic_term_dates_no_overlap":
            fail(409, "academic_term_dates_overlap", "Semester dates overlap another semester.")
        raise
    return term


def reconcile_term_statuses(db, current_date=None):
    today = current_date or calendar.school_today()
    db.execute(text("SELECT pg_advisory_xact_lock(740292107)"))
    terms = db.scalars(select(AcademicTerm).order_by(
        AcademicTerm.start_date, AcademicTerm.sequence).with_for_update()).all()
    changed = False

    for term in terms:
        if term.status == "active" and term.end_date < today:
            term.status, term.closed_at, term.closed_by = "inactive", now(), None
            audit(db, None, "term.auto_closed", "term", term.id,
                  {"end_date": term.end_date.isoformat()}, actor_label="system")
            changed = True
    if changed:
        db.commit()
    return changed


def activate_term(db, actor, term_id):
    db.execute(text("SELECT pg_advisory_xact_lock(740292107)"))
    term = db.scalar(select(AcademicTerm).where(
        AcademicTerm.id == term_id).with_for_update())
    if not term:
        fail(404, "not_found", "Term not found.")
    if term.status not in {"draft", "scheduled"}:
        fail(409, "term_not_activatable",
             "Only a draft or scheduled semester can be activated.")
    if term.end_date < calendar.school_today():
        fail(409, "term_expired", "An ended semester cannot be activated.")
    year = get_or_404(db, SchoolYear, term.school_year_id, "School year")
    if term.start_date < year.start_date or term.end_date > year.end_date \
            or term.end_date <= term.start_date:
        fail(422, "term_dates_invalid",
             "The semester dates must be valid and contained within its school year.")
    if db.scalar(select(AcademicTerm.id).where(AcademicTerm.status == "active")):
        fail(409, "active_term_exists",
             "Deactivate the currently active semester before activating another.")
    term.status, term.closed_at, term.closed_by = "active", None, None
    audit(db, actor, "term.activated", "term", term.id)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        constraint = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
        if constraint == "one_active_academic_term":
            fail(409, "active_term_exists",
                 "Deactivate the currently active semester before activating another.")
        raise
    return term


def schedule_term(db, actor, term_id):
    term = get_or_404(db, AcademicTerm, term_id, "Term")
    if term.status != "draft":
        fail(409, "term_not_draft", "Only a draft semester can be scheduled.")
    term.status = "scheduled"
    audit(db, actor, "term.scheduled", "term", term.id)
    db.commit()
    return term


def close_term(db, actor, term_id):
    db.execute(text("SELECT pg_advisory_xact_lock(740292107)"))
    term = db.scalar(select(AcademicTerm).where(
        AcademicTerm.id == term_id).with_for_update())
    if not term:
        fail(404, "not_found", "Term not found.")
    if term.status != "active":
        fail(409, "term_closed", "Only an active semester can be deactivated.")
    term.status, term.closed_at, term.closed_by = "inactive", now(), actor.id
    audit(db, actor, "term.closed", "term", term.id)
    db.commit()
    return term


# ---------- college catalog ----------

def editable_prospectus_year(db, school_year_id):
    year = db.scalar(select(SchoolYear).where(
        SchoolYear.id == school_year_id).with_for_update())
    if not year:
        fail(404, "not_found", "School year not found.")
    terms = db.scalars(select(AcademicTerm).where(
        AcademicTerm.school_year_id == year.id).order_by(
            AcademicTerm.sequence).with_for_update()).all()
    if len(terms) != 2 or any(term.status != "draft" for term in terms):
        fail(409, "prospectus_year_locked",
             "A school-year prospectus can only be edited while both semesters are drafts.")
    return year


def ensure_prospectus_version(db, year):
    if year.prospectus_initialized:
        return
    subjects = db.scalars(select(Subject).where(
        Subject.school_year_id.is_(None)).order_by(Subject.id).with_for_update()).all()
    for subject in subjects:
        db.add(Subject(
            code=subject.code, title=subject.title, units=subject.units,
            year_level=subject.year_level, semester=subject.semester,
            prerequisite=subject.prerequisite, description=subject.description,
            status=subject.status, college_id=subject.college_id,
            school_year_id=year.id))
    year.prospectus_initialized = True
    db.flush()


def subject_for_term(db, term, subject_id):
    subject = get_or_404(db, Subject, subject_id, "Subject")
    year = get_or_404(db, SchoolYear, term.school_year_id, "School year")
    if year.prospectus_initialized:
        if subject.school_year_id == year.id:
            return subject
        subject = db.scalar(select(Subject).where(
            Subject.school_year_id == year.id,
            Subject.code == subject.code,
            Subject.college_id == subject.college_id))
        if not subject:
            fail(422, "subject_version_missing",
                 "This subject is not present in the selected school's prospectus version.")
        return subject
    if subject.school_year_id is not None:
        subject = db.scalar(select(Subject).where(
            Subject.school_year_id.is_(None),
            Subject.code == subject.code,
            Subject.college_id == subject.college_id))
        if not subject:
            fail(422, "subject_version_missing",
                 "This subject is not present in the current prospectus.")
    return subject

def prepare_college(db, actor, data):
    code = data.code.strip().upper()
    if db.scalar(select(College.id).where(College.code == code)):
        fail(409, "college_exists", "A college with this code already exists.")
    college = College(**{**data.model_dump(), "code": code})
    db.add(college)
    db.flush()
    audit(db, actor, "college.created", "college", college.id, {"code": code})
    return college


def create_college(db, actor, data):
    college = prepare_college(db, actor, data)
    db.commit()
    return college


def update_college(db, actor, college_id, data):
    college = get_or_404(db, College, college_id, "College")
    changes = data.model_dump(exclude_unset=True)
    if "code" in changes:
        changes["code"] = changes["code"].strip().upper()
        if db.scalar(select(College.id).where(College.code == changes["code"], College.id != college.id)):
            fail(409, "college_exists", "A college with this code already exists.")
    for field, value in changes.items():
        setattr(college, field, value)
    audit(db, actor, "college.updated", "college", college.id,
          data.model_dump(mode="json", exclude_unset=True))
    db.commit()
    return college


def delete_college(db, actor, college_id):
    college = get_or_404(db, College, college_id, "College")
    if (db.scalar(select(Subject.id).where(Subject.college_id == college_id).limit(1))
            or db.scalar(select(Section.id).where(Section.college_id == college_id).limit(1))
            or db.scalar(select(Account.id).where(Account.college_id == college_id).limit(1))):
        fail(409, "college_in_use",
             "This college still has teachers, subjects, or sections assigned to it.")
    audit(db, actor, "college.deleted", "college", college.id, {"code": college.code})
    db.delete(college)
    db.commit()


# ---------- subject catalog ----------

def create_subject(db, actor, data):
    code = data.code.strip().upper()
    year = None
    if data.school_year_id is not None:
        year = editable_prospectus_year(db, data.school_year_id)
        ensure_prospectus_version(db, year)
    if data.college_id is not None and not db.get(College, data.college_id):
        fail(404, "college_not_found", "College not found.")
    if db.scalar(select(Subject.id).where(
            Subject.code == code, Subject.college_id == data.college_id,
            Subject.school_year_id == data.school_year_id)):
        fail(409, "subject_exists", "A subject with this code already exists in this college.")
    subject = Subject(**{**data.model_dump(), "code": code,
                         "prerequisite": data.prerequisite.strip()})
    db.add(subject)
    db.flush()
    audit(db, actor, "subject.created", "subject", subject.id, {"code": code, "college_id": str(subject.college_id) if subject.college_id else None})
    db.commit()
    return subject


def update_subject(db, actor, subject_id, data):
    subject = get_or_404(db, Subject, subject_id, "Subject")
    changes = data.model_dump(exclude_unset=True)
    requested_year_id = changes.pop("school_year_id", subject.school_year_id)
    if requested_year_id is not None:
        year = editable_prospectus_year(db, requested_year_id)
        ensure_prospectus_version(db, year)
        if subject.school_year_id != requested_year_id:
            subject = db.scalar(select(Subject).where(
                Subject.school_year_id == requested_year_id,
                Subject.code == subject.code,
                Subject.college_id == subject.college_id))
            if not subject:
                fail(404, "subject_not_found",
                     "This subject is not present in the selected prospectus version.")
    elif subject.school_year_id is not None:
        fail(422, "subject_year_required",
             "Choose the school-year prospectus this subject belongs to.")
    if data.college_id is not None and not db.get(College, data.college_id):
        fail(404, "college_not_found", "College not found.")
    college_id = changes.get("college_id", subject.college_id)
    if db.scalar(select(Subject.id).where(
            Subject.code == subject.code,
            Subject.college_id == college_id,
            Subject.school_year_id == subject.school_year_id,
            Subject.id != subject.id)):
        fail(409, "subject_exists", "A subject with this code already exists in this college.")
    if changes.get("prerequisite") is not None:
        changes["prerequisite"] = changes["prerequisite"].strip()
    for field, value in changes.items():
        setattr(subject, field, value)
    audit(db, actor, "subject.updated", "subject", subject.id,
          data.model_dump(mode="json", exclude_unset=True))
    db.commit()
    return subject


# ---------- sections and rosters ----------

def create_section(db, actor, term_id, data):
    term = open_term(db, term_id)
    if db.scalar(select(Section.id).where(Section.term_id == term.id, Section.name == data.name)):
        fail(409, "section_exists", "This term already has a section with this name.")
    college = get_or_404(db, College, data.college_id, "College") if data.college_id else None
    if college and college.status != "active":
        fail(422, "college_inactive", "Choose an active college/program.")
    section = Section(term_id=term.id, name=data.name, year_level=data.year_level,
                      college_id=college.id if college else None)
    db.add(section)
    db.flush()
    audit(db, actor, "section.created", "section", section.id, {"name": data.name})
    db.commit()
    return section


def create_section_batch(db, actor, term_id, data):
    term = open_term(db, term_id)
    college = get_or_404(db, College, data.college_id, "College") if data.college_id else None
    if college and college.status != "active":
        fail(422, "college_inactive", "Choose an active college/program.")
    prefix = college.code.strip().upper() if college else "BSE"
    existing = list(db.scalars(select(Section).where(Section.term_id == term.id)))
    used_names = {section.name.casefold() for section in existing}
    used_suffixes = set()
    suffix_pattern = re.compile(
        rf"^(?:{re.escape(prefix)}\s*)?{data.year_level}\s*[- ]?\s*([A-Z]+)$",
        re.IGNORECASE)
    for section in existing:
        if (section.year_level != data.year_level
                or college and section.college_id != college.id):
            continue
        match = suffix_pattern.fullmatch(section.name.strip())
        if match:
            used_suffixes.add(match.group(1).upper())

    def suffix(index):
        result = ""
        while index:
            index, remainder = divmod(index - 1, 26)
            result = chr(ord("A") + remainder) + result
        return result

    created = []
    index = 1
    while len(created) < data.count:
        label = suffix(index)
        name = f"{prefix} {data.year_level}{label}"
        index += 1
        if label in used_suffixes or name.casefold() in used_names:
            continue
        section = Section(term_id=term.id, name=name, year_level=data.year_level,
                          college_id=college.id if college else None)
        db.add(section)
        created.append(section)
        used_suffixes.add(label)
        used_names.add(name.casefold())

    db.flush()
    for section in created:
        audit(db, actor, "section.created", "section", section.id,
              {"name": section.name,
               "college_id": str(college.id) if college else None})
    db.commit()
    return created


def delete_section(db, actor, section_id):
    section = db.scalar(select(Section).where(Section.id == section_id).with_for_update())
    if not section:
        fail(404, "not_found", "Section not found.")
    open_term(db, section.term_id)
    references = (
        select(SectionMember.id).where(SectionMember.section_id == section.id),
        select(OfferingSection.section_id).where(OfferingSection.section_id == section.id),
        select(Enrollment.id).where(Enrollment.section_id == section.id),
        select(EnrollmentException.id).where(EnrollmentException.section_id == section.id),
        select(LearningItemSection.item_id).where(LearningItemSection.section_id == section.id),
        select(TeachingCoverage.id).where(TeachingCoverage.section_id == section.id),
        select(AnnouncementSection.announcement_id).where(AnnouncementSection.section_id == section.id),
        select(AssessmentSection.assessment_id).where(AssessmentSection.section_id == section.id),
        select(AttendanceSession.id).where(AttendanceSession.section_id == section.id),
    )
    if any(db.scalar(query.limit(1)) is not None for query in references):
        fail(409, "section_in_use",
             "This section has students or academic records. It cannot be deleted.")
    audit(db, actor, "section.deleted", "section", section.id, {"name": section.name})
    db.delete(section)
    db.commit()


def place_in_section(db, section, student_id):
    """Put a student in a section (one active section per term) and refresh enrollments."""
    account_with_role(db, student_id, "student")
    current = db.scalar(select(SectionMember).where(
        SectionMember.term_id == section.term_id, SectionMember.student_id == student_id,
        SectionMember.status == "active"))
    if current and current.section_id == section.id:
        return   # already placed here; re-adding is a no-op
    if current:
        fail(409, "already_in_section",
             "This student already belongs to a section this term. Withdraw them first.")
    member = db.scalar(select(SectionMember).where(SectionMember.section_id == section.id,
                                                   SectionMember.student_id == student_id))
    if member:
        member.status = "active"
    else:
        db.add(SectionMember(section_id=section.id, term_id=section.term_id,
                             student_id=student_id))
    db.flush()
    recompute_for_section(db, section.id)


def add_member(db, actor, section_id, student_id):
    section = get_or_404(db, Section, section_id, "Section")
    open_term(db, section.term_id)
    place_in_section(db, section, student_id)
    audit(db, actor, "section.member_added", "section", section.id,
          {"student_id": str(student_id)})
    db.commit()


def create_section_student(db, actor, section_id, data):
    section = get_or_404(db, Section, section_id, "Section")
    open_term(db, section.term_id)
    email = str(data.email).strip().lower()
    student_number = data.student_number.strip()
    if db.scalar(select(Account.id).where(Account.email == email)):
        fail(409, "email_exists", "An account already uses this email.")
    if db.scalar(select(Account.id).where(Account.student_number == student_number)):
        fail(409, "student_number_exists", "An account already uses this student number.")
    reject_duplicate_full_name(db, "student", data)

    account = Account(
        email=email, display_name=data.display_name, role="student",
        first_name=data.first_name, middle_name=data.middle_name,
        last_name=data.last_name, suffix=data.suffix,
        student_number=student_number, status="invited",
    )
    db.add(account)
    db.flush()
    token = issue_token(db, account, "invite", actor)
    place_in_section(db, section, account.id)
    audit(db, actor, "account.invited", "account", account.id)
    audit(db, actor, "section.member_added", "section", section.id,
          {"student_id": str(account.id)})
    db.commit()
    return account, (account.email, account.display_name, token)


def withdraw_member(db, actor, section_id, student_id, reason):
    reason = (reason or "").strip()
    if len(reason) < 3:
        fail(422, "reason_required", "Give a reason for the withdrawal (at least 3 characters). It is kept in the audit history.")
    section = get_or_404(db, Section, section_id, "Section")
    open_term(db, section.term_id)
    member = db.scalar(select(SectionMember).where(
        SectionMember.section_id == section.id, SectionMember.student_id == student_id,
        SectionMember.status == "active"))
    if not member:
        fail(404, "not_found", "This student is not an active member of the section.")
    member.status = "withdrawn"
    db.flush()
    recompute_for_section(db, section.id)
    audit(db, actor, "section.member_withdrawn", "section", section.id,
          {"student_id": str(student_id), "reason": reason})
    db.commit()


def update_section_student(db, actor, section_id, student_id, data):
    section = get_or_404(db, Section, section_id, "Section")
    open_term(db, section.term_id)
    member = db.scalar(select(SectionMember).where(
        SectionMember.section_id == section.id,
        SectionMember.student_id == student_id,
        SectionMember.status == "active").with_for_update())
    if not member:
        fail(404, "not_found", "Active student membership not found in this section.")
    account = db.scalar(select(Account).where(
        Account.id == student_id, Account.role == "student").with_for_update())
    if not account:
        fail(404, "not_found", "Student account not found.")

    email = str(data.email).lower()
    if db.scalar(select(Account.id).where(
        Account.email == email, Account.id != account.id)):
        fail(409, "email_exists", "Another account already uses this email.")
    if db.scalar(select(Account.id).where(
        Account.student_number == data.student_number, Account.id != account.id)):
        fail(409, "student_number_exists", "Another account already uses this ID number.")

    email_changed = account.email != email
    changed = {
        field for field, value in (
            ("display_name", data.display_name),
            ("first_name", data.first_name),
            ("middle_name", data.middle_name),
            ("last_name", data.last_name),
            ("suffix", data.suffix),
            ("email", email),
            ("student_number", data.student_number),
        ) if getattr(account, field) != value
    }
    if not changed:
        return account
    if email_changed and account.status == "inactive":
        fail(409, "account_inactive", "Reactivate the account before changing its email.")

    account.display_name = data.display_name
    account.first_name = data.first_name
    account.middle_name = data.middle_name
    account.last_name = data.last_name
    account.suffix = data.suffix
    account.email = email
    account.student_number = data.student_number
    if email_changed:
        account.email_verified_at = None
        account.status = "invited"
        db.execute(update(AuthSession).where(
            AuthSession.account_id == account.id).values(revoked_at=now()))
        db.execute(update(AccountToken).where(
            AccountToken.account_id == account.id,
            AccountToken.consumed_at.is_(None)).values(consumed_at=now()))
        token = issue_token(db, account, "invite", actor)
        send_link(account, token, "invite")
    audit(db, actor, "student.profile_updated", "account", account.id,
          {"fields": sorted(changed), "email_changed_requires_verification": email_changed})
    db.commit()
    return account


def send_section_invitations(db, actor, section_id):
    if not db.get(Section, section_id):
        fail(404, "not_found", "Section not found.")
    account_ids = list(db.scalars(
        select(Account.id)
        .join(SectionMember, SectionMember.student_id == Account.id)
        .where(SectionMember.section_id == section_id,
               SectionMember.status == "active",
               Account.role == "student",
               Account.status == "invited")
        .order_by(Account.id)))
    if not account_ids:
        return {"sent": 0, "failed": 0, "results": []}
    return send_links(db, actor, account_ids)


# ---------- offerings ----------

def check_sections(db, offering_term_id, subject, section_ids, override_reason=None):
    sections = db.scalars(select(Section).where(Section.id.in_(section_ids))).all() \
        if section_ids else []
    if len(sections) != len(set(section_ids)):
        fail(422, "section_invalid", "Choose existing sections.")
    term = db.get(AcademicTerm, offering_term_id)
    overridden = []
    for section in sections:
        if section.term_id != offering_term_id:
            fail(422, "section_wrong_term", "Sections must belong to the offering's term.")
        placed = subject.year_level is not None and subject.semester is not None
        if placed and (section.year_level != subject.year_level
                       or term.sequence != subject.semester):
            if override_reason:
                overridden.append(section.name)
                continue
            fail(422, "placement_mismatch",
                 f"{subject.code} is placed in year {subject.year_level}, semester "
                 f"{subject.semester}; {section.name} does not match. "
                 "Use an enrollment exception for irregular students, or override with a reason.")
    return overridden


def check_section_availability(db, subject_id, section_ids, exclude_offering_id=None):
    if not section_ids:
        return
    query = (
        select(Section.name, Account.display_name, Offering.status)
        .join(OfferingSection, OfferingSection.section_id == Section.id)
        .join(Offering, Offering.id == OfferingSection.offering_id)
        .join(Account, Account.id == Offering.faculty_id)
        .where(OfferingSection.subject_id == subject_id,
               OfferingSection.section_id.in_(section_ids))
    )
    if exclude_offering_id is not None:
        query = query.where(Offering.id != exclude_offering_id)
    assignment = db.execute(query.order_by(Section.name).limit(1)).first()
    if assignment:
        section_name, faculty_name, status = assignment
        state = "archived" if status == "archived" else "active"
        fail(409, "section_already_assigned",
             f"{section_name} already has an {state} assignment with {faculty_name}.")


def add_offering(db, actor, term, faculty_id, subject_id, section_ids, override_reason):
    """Create one offering inside the caller's transaction (the caller commits)."""
    subject = subject_for_term(db, term, subject_id)
    if subject.status != "active":
        fail(422, "subject_archived", "Archived subjects cannot be offered.")
    section_ids = list(dict.fromkeys(section_ids))
    overridden = check_sections(db, term.id, subject, section_ids, override_reason)
    check_section_availability(db, subject.id, section_ids)
    if db.scalar(select(Offering.id).where(Offering.subject_id == subject.id,
                                           Offering.term_id == term.id,
                                           Offering.faculty_id == faculty_id)):
        fail(409, "offering_exists", "This teacher already has this subject in this term.")
    offering = Offering(subject_id=subject.id, term_id=term.id, faculty_id=faculty_id)
    db.add(offering)
    db.flush()
    for section_id in section_ids:
        db.add(OfferingSection(offering_id=offering.id, section_id=section_id,
                               subject_id=offering.subject_id))
    db.flush()
    recompute_offering(db, offering)
    details = {"subject": subject.code, "faculty_id": str(faculty_id)}
    if overridden:
        details["placement_override"] = {"sections": overridden, "reason": override_reason}
    audit(db, actor, "offering.created", "offering", offering.id, details)
    return offering


def create_offering(db, actor, term_id, data):
    term = open_term(db, term_id)
    account_with_role(db, data.faculty_id, "faculty")
    offering = add_offering(db, actor, term, data.faculty_id, data.subject_id, data.section_ids,
                            data.placement_override_reason)
    db.commit()
    return offering


def create_offerings_bulk(db, actor, term_id, data):
    """Assign several subjects, each with its own sections, to one teacher: all or nothing.
    A refusal names the subject that caused it and nothing is saved."""
    term = open_term(db, term_id)
    account_with_role(db, data.faculty_id, "faculty")
    subject_ids = [item.subject_id for item in data.items]
    if len(set(subject_ids)) != len(subject_ids):
        fail(422, "duplicate_subject", "Each subject can appear only once in a bulk assignment.")
    made = []
    for item in data.items:
        try:
            made.append(add_offering(db, actor, term, data.faculty_id, item.subject_id,
                                     item.section_ids, item.placement_override_reason))
        except HTTPException as error:
            db.rollback()
            subject = db.get(Subject, item.subject_id)
            name = subject.code if subject else "A subject"
            detail = error.detail if isinstance(error.detail, dict) else {"code": "refused", "message": str(error.detail)}
            fail(error.status_code, detail.get("code", "refused"),
                 f"{name}: {detail.get('message', 'Could not be assigned.')} Nothing was saved.",
                 {str(item.subject_id): detail.get("message", "")})
    db.commit()
    return made


def update_offering(db, actor, offering_id, data):
    offering = get_or_404(db, Offering, offering_id, "Offering")
    open_term(db, offering.term_id)
    details = {}
    if data.faculty_id and data.faculty_id != offering.faculty_id:
        replacement = account_with_role(db, data.faculty_id, "faculty")
        if replacement.status != "active":
            fail(422, "faculty_not_active", "Only an active teacher can take over an assignment.")
        if db.scalar(select(Offering.id).where(
                Offering.subject_id == offering.subject_id,
                Offering.term_id == offering.term_id,
                Offering.faculty_id == data.faculty_id,
                Offering.id != offering.id)):
            fail(409, "offering_exists", "This teacher already has this subject in this term.")
        details["previous_faculty_id"] = str(offering.faculty_id)
        details["faculty_id"] = str(data.faculty_id)
        offering.faculty_id = data.faculty_id
    if data.section_ids is not None:
        section_ids = list(dict.fromkeys(data.section_ids))
        overridden = check_sections(db, offering.term_id, db.get(Subject, offering.subject_id),
                                    section_ids, data.placement_override_reason)
        check_section_availability(db, offering.subject_id, section_ids, offering.id)
        if overridden:
            details["placement_override"] = {"sections": overridden,
                                             "reason": data.placement_override_reason}
        db.execute(delete(OfferingSection).where(OfferingSection.offering_id == offering.id))
        for section_id in section_ids:
            db.add(OfferingSection(offering_id=offering.id, section_id=section_id,
                                   subject_id=offering.subject_id))
        details["section_ids"] = [str(s) for s in section_ids]
    db.flush()
    recompute_offering(db, offering)
    action = "offering.faculty_transferred" if "faculty_id" in details else "offering.updated"
    audit(db, actor, action, "offering", offering.id, details)
    db.commit()
    return offering


def archive_offering(db, actor, offering_id):
    offering = get_or_404(db, Offering, offering_id, "Offering")
    open_term(db, offering.term_id)
    if offering.status == "archived":
        return offering
    if db.scalar(select(Enrollment.id).where(
            Enrollment.offering_id == offering.id, Enrollment.status == "enrolled").limit(1)):
        fail(409, "offering_has_enrolled_students",
             "Withdraw enrolled students before deleting this assignment. Enrollment history will be kept.")
    offering.status = "archived"
    audit(db, actor, "offering.archived", "offering", offering.id,
          {"subject_id": str(offering.subject_id), "faculty_id": str(offering.faculty_id)})
    db.commit()
    return offering


def restore_offering(db, actor, offering_id):
    offering = get_or_404(db, Offering, offering_id, "Offering")
    open_term(db, offering.term_id)
    if offering.status == "active":
        return offering
    offering.status = "active"
    audit(db, actor, "offering.restored", "offering", offering.id,
          {"subject_id": str(offering.subject_id), "faculty_id": str(offering.faculty_id)})
    db.commit()
    return offering


# ---------- irregular enrollment ----------

def set_exception(db, actor, offering_id, student_id, data):
    offering = get_or_404(db, Offering, offering_id, "Offering")
    open_term(db, offering.term_id)
    account_with_role(db, student_id, "student")
    if data.action == "include":
        linked = db.scalar(select(OfferingSection.section_id).where(
            OfferingSection.offering_id == offering.id,
            OfferingSection.section_id == data.section_id))
        if not linked:
            fail(422, "section_not_linked", "Choose one of this offering's teaching sections.")
    row = db.scalar(select(EnrollmentException).where(
        EnrollmentException.offering_id == offering.id,
        EnrollmentException.student_id == student_id))
    if not row:
        row = EnrollmentException(offering_id=offering.id, student_id=student_id)
        db.add(row)
    row.action, row.section_id, row.reason, row.actor_id = (
        data.action, data.section_id if data.action == "include" else None, data.reason, actor.id)
    db.flush()
    recompute_offering(db, offering)
    audit(db, actor, "enrollment.exception_set", "offering", offering.id,
          {"student_id": str(student_id), "action": data.action, "reason": data.reason})
    db.commit()


def clear_exception(db, actor, offering_id, student_id):
    offering = get_or_404(db, Offering, offering_id, "Offering")
    open_term(db, offering.term_id)
    removed = db.execute(delete(EnrollmentException).where(
        EnrollmentException.offering_id == offering.id,
        EnrollmentException.student_id == student_id)).rowcount
    if not removed:
        fail(404, "not_found", "No exception exists for this student.")
    db.flush()
    recompute_offering(db, offering)
    audit(db, actor, "enrollment.exception_cleared", "offering", offering.id,
          {"student_id": str(student_id)})
    db.commit()


# ---------- effective enrollment ----------

def recompute_for_section(db, section_id):
    for offering_id in db.scalars(select(OfferingSection.offering_id)
                                  .where(OfferingSection.section_id == section_id)):
        recompute_offering(db, db.get(Offering, offering_id))


def recompute_offering(db, offering):
    """Materialize who is effectively enrolled; withdrawn students stay as history."""
    wanted = {}
    regular = db.execute(
        select(SectionMember.student_id, SectionMember.section_id)
        .join(OfferingSection, OfferingSection.section_id == SectionMember.section_id)
        .where(OfferingSection.offering_id == offering.id, SectionMember.status == "active"))
    for student_id, section_id in regular:
        wanted[student_id] = (section_id, "regular")
    for exc in db.scalars(select(EnrollmentException)
                          .where(EnrollmentException.offering_id == offering.id)):
        if exc.action == "exclude":
            wanted.pop(exc.student_id, None)
        else:
            wanted[exc.student_id] = (exc.section_id, "exception")
    existing = {e.student_id: e for e in db.scalars(
        select(Enrollment).where(Enrollment.offering_id == offering.id))}
    for student_id, (section_id, source) in wanted.items():
        row = existing.get(student_id)
        if row is None:
            db.add(Enrollment(offering_id=offering.id, student_id=student_id,
                              section_id=section_id, source=source))
        else:
            row.section_id, row.source, row.status = section_id, source, "enrolled"
    for student_id, row in existing.items():
        if student_id not in wanted:
            row.status = "withdrawn"
    db.flush()
