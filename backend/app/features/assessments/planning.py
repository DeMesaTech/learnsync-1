"""Skeleton-first setup commands: create hidden assessment drafts, store class days, and copy syllabus setup."""
import copy

from sqlalchemy import func, select

from app.errors import fail
from app.features.accounts.commands import audit
from app.features.accounts.models import AuditEvent
from app.features.teaching.models import (
    LearningItem,
    Syllabus,
    SyllabusRevision,
)

from .definitions import section_ids_of
from .models import Assessment, AssessmentRevision, AssessmentSection, QuizQuestion
from .policy import category_keys_for_kind


def draft_or_published_policy(db, offering_id):
    """The policy being edited (draft) else the published one: the wizard sets it before planning."""
    for state in ("draft", "published"):
        rev = db.scalar(select(SyllabusRevision).join(Syllabus, Syllabus.id == SyllabusRevision.syllabus_id)
                        .where(Syllabus.offering_id == offering_id, SyllabusRevision.state == state))
        if rev and rev.grading_policy and rev.grading_policy.get("categories"):
            return rev.grading_policy
    return None


def plan(db, actor, offering, data):
    earlier = db.scalar(select(AuditEvent).where(
        AuditEvent.action == "assessment.planned", AuditEvent.entity_id == str(offering.id),
        AuditEvent.details["plan_key"].astext == data.plan_key))
    if earlier:
        return {"ids": earlier.details["ids"], "repeat": True}
    policy = draft_or_published_policy(db, offering.id)
    if policy:
        known = {c["key"] for c in policy["categories"]}
        periods = {p["key"] for p in policy.get("periods", [])}
        for item in data.items:
            if item.category_key and item.category_key not in known:
                fail(422, "category_unknown", f"“{item.title}” uses a grading category the policy does not have.")
            if item.category_key and item.category_key not in category_keys_for_kind(policy, item.kind):
                fail(422, "category_not_allowed",
                     f"“{item.title}” uses a category not allowed for this assessment type.")
            if item.period and item.period not in periods:
                fail(422, "period_unknown", f"“{item.title}” uses a grading period the policy does not have.")
    ids = []
    for item in data.items:
        a = Assessment(offering_id=offering.id, kind=item.kind, created_by=actor.id)
        db.add(a)
        db.flush()
        db.add(AssessmentRevision(assessment_id=a.id, version=1, title=item.title, created_by=actor.id,
                                  category_key=item.category_key, period=item.period,
                                  max_attempts=1, include_in_grade=True))
        ids.append(str(a.id))
    audit(db, actor, "assessment.planned", "offering", offering.id,
          {"plan_key": data.plan_key, "count": len(ids), "ids": ids})
    db.commit()
    return {"ids": ids, "repeat": False}


def set_schedule(db, actor, offering, days):
    offering.meeting_days = days
    audit(db, actor, "offering.schedule_set", "offering", offering.id, {"meeting_days": days})
    db.commit()
    return {"meeting_days": days}


def is_empty(db, offering_id):
    return not (db.scalar(select(func.count()).select_from(Syllabus).where(Syllabus.offering_id == offering_id))
                or db.scalar(select(func.count()).select_from(LearningItem).where(LearningItem.offering_id == offering_id))
                or db.scalar(select(func.count()).select_from(Assessment).where(Assessment.offering_id == offering_id)))


def best(db, model, owner_column, owner_id):
    """The published revision, else the draft: what the previous subject was actually teaching."""
    for state in ("published", "draft"):
        rev = db.scalar(select(model).where(owner_column == owner_id, model.state == state))
        if rev:
            return rev
    return None


def copy_from(db, actor, target, source):
    """Copy only syllabus setup and class days into an empty subject."""
    if source.id == target.id:
        fail(422, "copy_same", "Choose a different subject to copy from.")
    if not is_empty(db, target.id):
        fail(409, "subject_not_empty", "This subject already has a syllabus, materials or assessments, "
             "so nothing was copied. Copying only fills an empty subject.")
    result = {"syllabus": False, "meeting_days": source.meeting_days}
    row = db.scalar(select(Syllabus).where(Syllabus.offering_id == source.id))
    base = best(db, SyllabusRevision, SyllabusRevision.syllabus_id, row.id) if row else None
    if base:
        syllabus = Syllabus(offering_id=target.id)
        db.add(syllabus)
        db.flush()
        db.add(SyllabusRevision(syllabus_id=syllabus.id, version=1, outline=copy.deepcopy(base.outline),
                                grading_policy=copy.deepcopy(base.grading_policy), created_by=actor.id))
        result["syllabus"] = True
    target.meeting_days = source.meeting_days
    audit(db, actor, "subject.copied", "offering", target.id, {"from": str(source.id), **result})
    db.commit()
    return result


def duplicate(db, actor, offering, assessment):
    """A new hidden draft with the same settings and questions; dates and records are never copied."""
    rev = best(db, AssessmentRevision, AssessmentRevision.assessment_id, assessment.id)
    if not rev:
        fail(409, "nothing_to_copy", "This assessment has no content to copy.")
    new = Assessment(offering_id=offering.id, kind=assessment.kind, created_by=actor.id)
    db.add(new)
    db.flush()
    draft = AssessmentRevision(
        assessment_id=new.id, version=1, created_by=actor.id, title=f"Copy of {rev.title}"[:200],
        instructions=rev.instructions, category_key=rev.category_key, period=rev.period, max_points=rev.max_points,
        allow_late=rev.allow_late, max_attempts=rev.max_attempts, score_rule=rev.score_rule,
        include_in_grade=rev.include_in_grade, anchor_node_id=rev.anchor_node_id, ai_generated=rev.ai_generated,
        ai_language=rev.ai_language)
    db.add(draft)
    db.flush()
    for q in db.scalars(select(QuizQuestion).where(QuizQuestion.revision_id == rev.id).order_by(QuizQuestion.position)):
        db.add(QuizQuestion(revision_id=draft.id, key=q.key, position=q.position, type=q.type, prompt=q.prompt,
                            choices=q.choices, correct=q.correct, explanation=q.explanation, points=q.points,
                            duration_seconds=q.duration_seconds, source=q.source))
    for section_id in section_ids_of(db, assessment.id):
        db.add(AssessmentSection(assessment_id=new.id, section_id=section_id))
    audit(db, actor, "assessment.duplicated", "assessment", new.id, {"from": str(assessment.id)})
    db.commit()
    return new
