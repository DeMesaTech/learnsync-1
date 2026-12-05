from sqlalchemy import func, select

from app.features.academics.models import College

from .models import Account, AuditEvent


def filtered(search, role=None, status=None, college_id=None):
    query = select(Account)
    if role:
        query = query.where(Account.role == role)
    if status:
        query = query.where(Account.status == status)
    if college_id is not None:
        query = query.where(Account.college_id == college_id)
    if search:
        pattern = f"%{search}%"
        query = query.where(Account.display_name.ilike(pattern) | Account.email.ilike(pattern))
    return query


def count_accounts(db, search, role=None, status=None, college_id=None):
    return db.scalar(select(func.count()).select_from(
        filtered(search, role, status, college_id).subquery())) or 0


def list_accounts(db, page, page_size, search, role=None, status=None, college_id=None,
                  sort_by="display_name", sort_order="asc"):
    query = filtered(search, role, status, college_id)
    if sort_by == "college_name":
        query = query.outerjoin(College, Account.college_id == College.id)
        sort_column = func.lower(College.name)
    elif sort_by == "email":
        sort_column = func.lower(Account.email)
    else:
        sort_column = Account.display_name
    primary_order = sort_column.asc() if sort_order == "asc" else sort_column.desc()
    return db.scalars(query.order_by(primary_order.nulls_last(), Account.id)
                      .offset((page - 1) * page_size).limit(page_size)).all()


def list_audit(db, page, page_size):
    return db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc(), AuditEvent.id)
                      .offset((page - 1) * page_size).limit(page_size)).all()
