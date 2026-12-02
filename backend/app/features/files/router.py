"""Authorized file delivery. Files are never served statically; access follows what the file is
attached to, and unauthorized or unknown ids look identical (404)."""
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.errors import fail
from app.features.academics.models import Enrollment, Offering
from app.features.accounts.models import now
from app.features.assessments.models import (
    ActivitySubmission,
    Assessment,
    AssessmentRevision,
    AssessmentSection,
)
from app.features.teaching.access import targeted
from app.features.teaching.items import section_ids_of
from app.features.teaching.models import (
    LearningItem,
    LearningItemRevision,
    Syllabus,
    SyllabusRevision,
)
from app.security import current_account

from .models import StoredFile
from .storage import path_of

router = APIRouter(prefix="/api", tags=["Files"])


def may_download(db, file, actor):
    if file.purpose in {"prospectus", "student_import"}:
        return actor.role == "admin"
    if file.purpose == "syllabus_source":
        offering_id = db.scalar(select(Syllabus.offering_id).join(
            SyllabusRevision, SyllabusRevision.syllabus_id == Syllabus.id)
            .where(SyllabusRevision.source_file_id == file.id))
        offering = db.get(Offering, offering_id) if offering_id else None
        return bool(offering and actor.role == "faculty" and offering.faculty_id == actor.id)
    if file.purpose == "submission":
        row = db.scalar(select(ActivitySubmission).where(ActivitySubmission.file_id == file.id))
        if not row:
            return False
        if actor.role == "student":
            return row.student_id == actor.id          # their own work, even after withdrawal
        offering = db.get(Offering, db.get(Assessment, row.assessment_id).offering_id)
        return actor.role == "faculty" and offering.faculty_id == actor.id
    if file.purpose == "assessment_attachment":
        rows = db.execute(select(AssessmentRevision, Assessment)
                          .join(Assessment, Assessment.id == AssessmentRevision.assessment_id)
                          .where(AssessmentRevision.attachment_file_id == file.id)).all()
        for revision, assessment in rows:
            offering = db.get(Offering, assessment.offering_id)
            if not offering:
                continue
            if actor.role == "faculty" and offering.faculty_id == actor.id:
                return True
            if actor.role != "student" or revision.state != "published" or assessment.archived:
                continue
            if revision.available_from and now() < revision.available_from:
                continue
            enrollment = db.scalar(select(Enrollment).where(
                Enrollment.offering_id == offering.id, Enrollment.student_id == actor.id,
                Enrollment.status == "enrolled"))
            if not enrollment:
                continue
            section_ids = set(db.scalars(select(AssessmentSection.section_id).where(
                AssessmentSection.assessment_id == assessment.id)))
            if targeted(section_ids, enrollment):
                return True
        return False
    if file.purpose == "material":
        # A file can be referenced by several revisions of an item (drafts and superseded
        # versions share it), so judge the item by what students could actually see.
        rows = db.execute(select(LearningItemRevision, LearningItem)
                          .join(LearningItem, LearningItem.id == LearningItemRevision.item_id)
                          .where(LearningItemRevision.file_id == file.id)).all()
        if not rows:
            return False
        offering = db.get(Offering, rows[0][1].offering_id)
        if actor.role == "faculty":
            return offering.faculty_id == actor.id
        if actor.role == "student":
            enrollment = db.scalar(select(Enrollment).where(
                Enrollment.offering_id == offering.id, Enrollment.student_id == actor.id,
                Enrollment.status == "enrolled"))
            return bool(enrollment and any(
                revision.state == "published" and not item.archived
                and targeted(section_ids_of(db, item.id), enrollment) for revision, item in rows))
    return False


# What may be shown inline in the page. Everything else is a download. The stored type must match this list AND the
# file's first bytes, so a mislabelled upload can never be rendered as something else.
PREVIEW_TYPES = {"application/pdf": b"%PDF", "image/png": bytes([0x89, 0x50, 0x4E, 0x47]), "image/jpeg": bytes([0xFF, 0xD8])}


@router.get("/files/{file_id}/preview")
def preview(file_id: UUID, actor=Depends(current_account), db: Session = Depends(get_db)):
    file = db.get(StoredFile, file_id)
    magic = PREVIEW_TYPES.get(file.content_type) if file else None
    if not file or file.purpose != "material" or magic is None or not may_download(db, file, actor)             or not path_of(file).is_file():
        fail(404, "not_found", "No preview is available for this file.")
    with path_of(file).open("rb") as fh:
        if not fh.read(len(magic)).startswith(magic):
            fail(404, "not_found", "No preview is available for this file.")
    return FileResponse(path_of(file), media_type=file.content_type, filename=file.original_name,
                        content_disposition_type="inline",
                        headers={"X-Content-Type-Options": "nosniff",
                                 "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; "
                                                            "frame-ancestors 'self'"})


@router.get("/files/{file_id}/download")
def download(file_id: UUID, actor=Depends(current_account), db: Session = Depends(get_db)):
    file = db.get(StoredFile, file_id)
    if not file or not may_download(db, file, actor) or not path_of(file).is_file():
        fail(404, "not_found", "File not found.")
    return FileResponse(path_of(file), media_type=file.content_type, filename=file.original_name,
                        content_disposition_type="attachment", headers={"X-Content-Type-Options": "nosniff"})
