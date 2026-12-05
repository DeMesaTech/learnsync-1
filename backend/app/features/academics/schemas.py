import uuid
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, model_validator

from app.features.accounts.names import (
    StudentName,
    canonical_suffix,
    format_student_name,
    split_student_name,
    suffix_from_last_name,
)
from app.features.accounts.schemas import Invite as AccountInvite


class TermInput(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    sequence: int = Field(ge=1, le=4)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("Semester end date must be after its start date.")
        return self


class SchoolYearInput(BaseModel):
    label: str = Field(pattern=r"^\d{4}-\d{4}$", max_length=30)
    start_date: date
    end_date: date
    terms: list[TermInput] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def dates(self):
        start_year, end_year = map(int, self.label.split("-"))
        if end_year != start_year + 1 or self.start_date.year != start_year \
                or self.end_date.year != end_year:
            raise ValueError("The label must match the start and end years of the school-year dates.")
        if self.end_date <= self.start_date:
            raise ValueError("The school-year end date must be after its start date.")
        by_sequence = sorted(self.terms, key=lambda term: term.sequence)
        if [term.sequence for term in by_sequence] != [1, 2]:
            raise ValueError("A school year must have semester sequences 1 and 2.")
        for term in by_sequence:
            if term.start_date < self.start_date or term.end_date > self.end_date:
                raise ValueError("Semester dates must fall within the school-year dates.")
        return self


class SchoolYearUpdate(BaseModel):
    label: str = Field(pattern=r"^\d{4}-\d{4}$", max_length=30)
    start_date: date
    end_date: date
    terms: list[TermInput] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def dates(self):
        start_year, end_year = map(int, self.label.split("-"))
        if end_year != start_year + 1 or self.start_date.year != start_year \
                or self.end_date.year != end_year:
            raise ValueError("The label must match the start and end years of the school-year dates.")
        if self.end_date <= self.start_date:
            raise ValueError("The school-year end date must be after its start date.")
        by_sequence = sorted(self.terms, key=lambda term: term.sequence)
        if [term.sequence for term in by_sequence] != [1, 2]:
            raise ValueError("A school year must have semester sequences 1 and 2.")
        for term in by_sequence:
            if term.start_date < self.start_date or term.end_date > self.end_date:
                raise ValueError("Semester dates must fall within the school-year dates.")
        if by_sequence[0].end_date >= by_sequence[1].start_date:
            raise ValueError("Semester date ranges cannot overlap and must follow their sequence.")
        return self


class TermUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=60)
    start_date: date | None = None
    end_date: date | None = None


class Reason(BaseModel):
    reason: str = Field(min_length=3, max_length=1000)


class TermDeactivation(BaseModel):
    password: str = Field(min_length=1, max_length=1024)


class CollegeInput(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=5000)
    status: Literal["active", "inactive"] = "active"


class CollegeUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=30)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    status: Literal["active", "inactive"] | None = None


class SubjectInput(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    title: str = Field(min_length=1, max_length=200)
    units: Decimal = Field(ge=0, le=99)
    year_level: int | None = Field(default=None, ge=1, le=6)
    semester: int | None = Field(default=None, ge=1, le=4)
    prerequisite: str = Field(default="", max_length=300)
    description: str = Field(default="", max_length=5000)
    school_year_id: uuid.UUID | None = None
    college_id: uuid.UUID | None = None


class SubjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    units: Decimal | None = Field(default=None, ge=0, le=99)
    year_level: int | None = Field(default=None, ge=1, le=6)
    semester: int | None = Field(default=None, ge=1, le=4)
    prerequisite: str = Field(default="", max_length=300)
    description: str | None = Field(default=None, max_length=5000)
    school_year_id: uuid.UUID | None = None
    college_id: uuid.UUID | None = None
    status: Literal["active", "archived"] | None = None


class SectionInput(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    year_level: int = Field(ge=1, le=6)
    college_id: uuid.UUID | None = None


class SectionBatchInput(BaseModel):
    year_level: int = Field(ge=1, le=6)
    count: int = Field(ge=1, le=26)
    college_id: uuid.UUID | None = None


class StudentProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=150)
    first_name: str | None = Field(default=None, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    last_name: str | None = Field(default=None, max_length=100)
    suffix: str | None = Field(default=None, max_length=20)
    email: EmailStr = Field(max_length=254)
    student_number: str = Field(min_length=1, max_length=50)

    @model_validator(mode="after")
    def clean_values(self):
        if any(field in self.model_fields_set
               for field in ("first_name", "middle_name", "last_name", "suffix")):
            self.first_name = (self.first_name or "").strip()
            self.middle_name = (self.middle_name or "").strip() or None
            last_name, detected_suffix = suffix_from_last_name(self.last_name or "")
            self.last_name = last_name.strip()
            supplied_suffix = (self.suffix or "").strip()
            normalized_suffix = canonical_suffix(supplied_suffix)
            if supplied_suffix and not normalized_suffix:
                raise ValueError("Use a valid generational suffix such as Jr., Sr., II, or III")
            self.suffix = normalized_suffix or detected_suffix or None
            if not self.first_name or not self.last_name:
                raise ValueError("First and last names are required")
            parts = StudentName(
                self.first_name, self.middle_name or "", self.last_name, self.suffix or "")
        else:
            parts = split_student_name(self.display_name or "")
            if not parts.first_name or not parts.last_name:
                raise ValueError("Enter a student name as Last name, First name Middle name")
            self.first_name = parts.first_name
            self.middle_name = parts.middle_name or None
            self.last_name = parts.last_name
            self.suffix = parts.suffix or None
        self.display_name = format_student_name(parts)
        self.email = str(self.email).strip().lower()
        self.student_number = self.student_number.strip()
        if not self.student_number:
            raise ValueError("ID number is required.")
        return self


class MemberInput(BaseModel):
    student_id: uuid.UUID


class SectionStudentCreate(AccountInvite):
    role: Literal["student"] = "student"

    @model_validator(mode="after")
    def clean_student_number(self):
        self.student_number = (self.student_number or "").strip()
        if not self.student_number:
            raise ValueError("Student number is required")
        return self


class OfferingInput(BaseModel):
    subject_id: uuid.UUID
    faculty_id: uuid.UUID
    section_ids: list[uuid.UUID] = Field(default_factory=list, max_length=20)
    placement_override_reason: str | None = Field(default=None, min_length=3, max_length=1000)


class BulkOfferingItem(BaseModel):
    subject_id: uuid.UUID
    section_ids: list[uuid.UUID] = Field(default_factory=list, max_length=20)
    placement_override_reason: str | None = Field(default=None, min_length=3, max_length=1000)


class BulkOfferingInput(BaseModel):
    """One teacher, several subjects, each with its own sections; saved all together or not at all."""
    faculty_id: uuid.UUID
    items: list[BulkOfferingItem] = Field(min_length=1, max_length=40)


class OfferingUpdate(BaseModel):
    faculty_id: uuid.UUID | None = None
    section_ids: list[uuid.UUID] | None = Field(default=None, max_length=20)
    placement_override_reason: str | None = Field(default=None, min_length=3, max_length=1000)


class ExceptionInput(BaseModel):
    action: Literal["include", "exclude"]
    section_id: uuid.UUID | None = None
    reason: str = Field(min_length=3, max_length=1000)

    @model_validator(mode="after")
    def include_needs_section(self):
        if self.action == "include" and not self.section_id:
            raise ValueError("Choose the teaching section for an included student.")
        return self


class DraftSubject(BaseModel):
    """Lenient on purpose: drafts may be saved with errors and are validated for review."""
    code: str = Field(default="", max_length=60)
    title: str = Field(default="", max_length=300)
    units: str | int | float | None = None
    year_level: int | None = None
    semester: int | None = None
    prerequisite: str = Field(default="", max_length=300)


class DraftSave(BaseModel):
    expected_revision: int
    subjects: list[DraftSubject] = Field(max_length=500)


class Revision(BaseModel):
    expected_revision: int
    college_id: uuid.UUID
