from uuid import UUID

import pytest
from conftest import sign_in
from fastapi import HTTPException
from sqlalchemy import select

from app.db import SessionLocal
from app.features.accounts.models import Account, AccountToken, AuditEvent, AuthSession
from app.security import digest, rate_limit


def test_health_and_csrf(client, db, actors, headers):
    assert client.get("/api/health").status_code == 200
    payload={"email":"admin@example.com", "password":"a-test-password-2026"}
    assert client.post("/api/auth/login", json=payload).status_code == 403
    assert client.post("/api/auth/login", headers={**headers,"Origin":"https://evil.example"}, json=payload).status_code == 403
    auth=sign_in(client,headers)
    assert client.get("/api/accounts").status_code == 200
    assert client.post("/api/auth/logout",headers=auth).status_code == 200
    assert client.get("/api/accounts").status_code == 401


def test_rate_limit_is_shared_across_database_sessions(db):
    for _ in range(3):
        with SessionLocal() as separate:
            rate_limit(separate, ("shared_limit", "test@example.com"), 3)

    with SessionLocal() as separate, pytest.raises(HTTPException) as caught:
        rate_limit(separate, ("shared_limit", "test@example.com"), 3)
    assert caught.value.status_code == 429


def test_invitation_password_and_replay(client, db, actors, headers, sent):
    auth=sign_in(client,headers)
    response=client.post("/api/accounts",headers=auth,json={"email":"new@example.com","display_name":"New teacher","role":"faculty"})
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "invited"
    assert "password_hash" not in response.json()
    email,token,_purpose=sent[-1]
    stored=db.scalar(select(AccountToken).where(AccountToken.token_hash==digest(token)))
    assert stored and stored.token_hash != token
    body={"token":token,"password":"new-teacher-password"}
    assert client.post("/api/auth/accept-invitation",headers=auth,json=body).status_code == 200
    assert client.post("/api/auth/accept-invitation",headers=auth,json=body).status_code == 422
    response=client.post("/api/auth/login",headers=auth,json={"email":email,"password":body["password"]})
    assert response.status_code == 200
    assert client.get("/api/accounts").status_code == 403


def test_student_invitation_splits_name_and_stores_formatted_display(client, db, actors, headers, sent):
    auth = sign_in(client, headers)
    response = client.post("/api/accounts", headers=auth, json={
        "email": "new-student@example.com",
        "display_name": "JUAN ALVARO DELA CRUZ JR.",
        "role": "student",
        "student_number": "ST-NEW",
    })

    assert response.status_code == 201, response.text
    assert response.json()["display_name"] == "DELA CRUZ, JUAN A., Jr"
    assert response.json()["first_name"] == "JUAN"
    assert response.json()["middle_name"] == "ALVARO"
    assert response.json()["last_name"] == "DELA CRUZ"
    assert response.json()["suffix"] == "Jr"


def test_invitation_rejects_duplicate_full_name_for_same_role(client, headers, sent):
    auth = sign_in(client, headers)
    first = client.post("/api/accounts", headers=auth, json={
        "email": "jane.ann@example.com", "first_name": "Jane", "middle_name": "Ann Marie",
        "last_name": "Doe", "role": "faculty",
    })
    assert first.status_code == 201, first.text

    duplicate = client.post("/api/accounts", headers=auth, json={
        "email": "jane.ann.duplicate@example.com", "first_name": " JANE ",
        "middle_name": "ANN   MARIE", "last_name": "DOE", "role": "faculty",
    })
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "name_exists"
    assert "DOE, JANE A. M." in duplicate.json()["error"]["message"]

    distinct_middle_name = client.post("/api/accounts", headers=auth, json={
        "email": "jane.anna@example.com", "first_name": "Jane", "middle_name": "Anna Marie",
        "last_name": "Doe", "role": "faculty",
    })
    assert distinct_middle_name.status_code == 201, distinct_middle_name.text

    other_role = client.post("/api/accounts", headers=auth, json={
        "email": "jane.ann.student@example.com", "first_name": "Jane",
        "middle_name": "Ann Marie", "last_name": "Doe", "role": "student",
        "student_number": "NAME-STUDENT-1",
    })
    assert other_role.status_code == 201, other_role.text

def test_roles_cannot_administer(client,db,actors,headers):
    for role in ("faculty","student"):
        auth=sign_in(client,headers,role)
        assert client.get("/api/accounts").status_code == 403
        assert client.get("/api/accounts/count").status_code == 403
        assert client.get("/api/audit").status_code == 403
        assert client.post("/api/accounts",headers=auth,json={"email":"other@example.com","display_name":"Other","role":"admin"}).status_code == 403
        assert client.post("/api/auth/logout",headers=auth).status_code == 200
        headers={**headers,"X-CSRF-Token":client.get("/api/auth/session").json()["csrf"]}

def test_reset_revokes_existing_session(client,db,actors,headers,sent):
    auth=sign_in(client,headers)
    assert client.post("/api/auth/reset-request",headers=auth,json={"email":"admin@example.com"}).status_code == 202
    body={"token":sent[-1][1],"password":"replacement-password"}
    assert client.post("/api/auth/reset-password",headers=auth,json=body).status_code == 200
    assert client.get("/api/accounts").status_code == 401
    fresh={**headers,"X-CSRF-Token":client.get("/api/auth/session").json()["csrf"]}
    assert client.post("/api/auth/reset-password",headers=fresh,json=body).status_code == 422
    assert client.post("/api/auth/login",headers=fresh,json={"email":"admin@example.com","password":body["password"]}).status_code == 200

def test_last_admin_and_deactivation(client,db,actors,headers):
    auth=sign_in(client,headers)
    assert client.patch(f"/api/accounts/{actors[0].id}/status",headers=auth,json={"status":"inactive"}).status_code == 409
    response=client.patch(f"/api/accounts/{actors[1].id}/status",headers=auth,json={"status":"inactive"})
    assert response.status_code == 200
    client.post("/api/auth/logout",headers=auth)
    fresh={**headers,"X-CSRF-Token":client.get("/api/auth/session").json()["csrf"]}
    assert client.post("/api/auth/login",headers=fresh,json={"email":"faculty@example.com","password":"a-test-password-2026"}).status_code == 401

def test_handover_retains_previous_actor(client,db,actors,headers,sent):
    auth=sign_in(client,headers)
    response=client.post(f"/api/accounts/{actors[0].id}/handover",headers=auth,
                         json={"incoming_owner":"Incoming head","reason":"New appointment"})
    assert response.status_code == 200
    token=sent[-1][1]
    assert client.post("/api/auth/accept-invitation",headers=auth,
                       json={"token":token,"password":"incoming-head-password"}).status_code == 200
    assert client.get("/api/accounts").status_code == 401
    db.expire_all()
    account=db.get(Account,actors[0].id)
    assert account.display_name == "HEAD, INCOMING" and account.ownership_generation == 2
    event=db.scalar(select(AuditEvent).where(AuditEvent.action=="account.handed_over"))
    assert event.actor_label == "Admin" and event.ownership_generation == 1

def test_expired_session(client,db,actors,headers):
    from datetime import timedelta

    from app.features.accounts.models import now
    sign_in(client,headers)
    session=db.scalar(select(AuthSession).where(AuthSession.account_id==actors[0].id))
    session.expires_at=now()-timedelta(seconds=1)
    db.commit()
    assert client.get("/api/accounts").status_code == 401


def test_accounts_can_be_filtered_by_status_and_counted(client, db, actors, headers):
    auth = sign_in(client, headers)
    everyone = client.get("/api/accounts?page_size=100").json()
    assert client.get("/api/accounts/count").json() == {"total": len(everyone)}
    assert client.post("/api/accounts", headers=auth, json={"email": "waiting@example.com", "display_name": "Waiting", "role": "faculty"}).status_code == 201
    invited = client.get("/api/accounts?status=invited").json()
    assert [a["email"] for a in invited] == ["waiting@example.com"]
    assert client.get("/api/accounts/count?status=invited").json() == {"total": 1}
    assert client.get("/api/accounts/count?role=faculty&status=invited&search=wait").json() == {"total": 1}
    assert client.get("/api/accounts/count?status=bogus").status_code == 422
    assert client.get("/api/accounts/count?search=zzz-nobody").json() == {"total": 0}
    client.post("/api/auth/logout", headers=auth)
    assert client.get("/api/accounts/count").status_code == 401


def test_faculty_accounts_sort_by_name_email_and_college_across_pages(client, db, actors, headers):
    auth = sign_in(client, headers)
    alpha_college = client.post("/api/colleges", headers=auth, json={
        "code": "ALPHA", "name": "Alpha Program"
    }).json()
    zulu_college = client.post("/api/colleges", headers=auth, json={
        "code": "ZULU", "name": "Zulu Program"
    }).json()
    actors[1].display_name = "Mike Teacher"
    actors[1].college_id = UUID(zulu_college["id"])
    db.add_all([
        Account(email="alpha.teacher@example.com", display_name="Alpha Teacher",
                role="faculty", status="active", college_id=UUID(alpha_college["id"])),
        Account(email="zulu.teacher@example.com", display_name="Zulu Teacher",
                role="faculty", status="active"),
    ])
    db.commit()

    base = "/api/accounts?role=faculty&page_size=2"
    first_page = client.get(base + "&sort_by=display_name&sort_order=asc", headers=auth).json()
    second_page = client.get(base + "&page=2&sort_by=display_name&sort_order=asc",
                             headers=auth).json()
    assert [account["display_name"] for account in first_page] == ["Alpha Teacher", "Mike Teacher"]
    assert [account["display_name"] for account in second_page] == ["Zulu Teacher"]

    all_accounts = "/api/accounts?role=faculty&page_size=100"
    emails = client.get(all_accounts + "&sort_by=email&sort_order=desc",
                        headers=auth).json()
    assert [account["email"] for account in emails] == [
        "zulu.teacher@example.com", "faculty@example.com", "alpha.teacher@example.com"]
    colleges = client.get(all_accounts + "&sort_by=college_name&sort_order=asc",
                          headers=auth).json()
    assert [account["display_name"] for account in colleges] == [
        "Alpha Teacher", "Mike Teacher", "Zulu Teacher"]
    assert client.get(base + "&sort_by=password_hash", headers=auth).status_code == 422


def test_faculty_accounts_can_be_filtered_by_college(client, db, actors, headers, sent):
    auth = sign_in(client, headers)
    first = client.post("/api/colleges", headers=auth, json={"code": "COLA", "name": "College A"}).json()
    second = client.post("/api/colleges", headers=auth, json={"code": "COLB", "name": "College B"}).json()
    teacher_ids = {}
    for suffix, college in (("a", first), ("b", second)):
        response = client.post("/api/accounts", headers=auth, json={
            "email": f"teacher-{suffix}@example.com",
            "display_name": f"Teacher {suffix.upper()}",
            "role": "faculty",
            "college_id": college["id"],
        })
        assert response.status_code == 201, response.text
        assert response.json()["college_id"] == college["id"]
        teacher_ids[suffix] = response.json()["id"]

    only_first = client.get(f"/api/accounts?role=faculty&college_id={first['id']}&page_size=100")
    assert only_first.status_code == 200, only_first.text
    assert [account["email"] for account in only_first.json()] == ["teacher-a@example.com"]
    assert client.get(f"/api/accounts/count?role=faculty&college_id={second['id']}").json() == {"total": 1}
    assert client.get(f"/api/accounts?role=faculty&college_id={first['id']}&search=teacher-b").json() == []
    reassigned = client.patch(f"/api/accounts/{teacher_ids['a']}/college", headers=auth,
                              json={"college_id": second["id"]})
    assert reassigned.status_code == 200, reassigned.text
    assert reassigned.json()["college_id"] == second["id"]
    assert client.get(f"/api/accounts?role=faculty&college_id={first['id']}").json() == []
    assert client.get(f"/api/accounts?role=faculty&college_id={second['id']}&page_size=100").json()
    cleared = client.patch(f"/api/accounts/{teacher_ids['a']}/college", headers=auth,
                           json={"college_id": None})
    assert cleared.status_code == 200 and cleared.json()["college_id"] is None


def test_admin_can_update_faculty_profile_and_email_change_requires_verification(
        client, db, actors, headers, sent):
    from datetime import timedelta

    from app.features.accounts.models import AuthSession, now

    auth = sign_in(client, headers)
    teacher = actors[1]
    session = AuthSession(account_id=teacher.id, token_hash="a" * 64, csrf="c" * 64,
                          expires_at=now() + timedelta(hours=1))
    db.add(session)
    db.commit()

    updated = client.patch(f"/api/accounts/{teacher.id}/profile", headers=auth, json={
        "display_name": "Updated Faculty",
        "email": "updated-faculty@example.com",
        "college_id": None,
    })
    assert updated.status_code == 200, updated.text
    assert updated.json()["display_name"] == "FACULTY, UPDATED"
    assert updated.json()["email"] == "updated-faculty@example.com"
    assert updated.json()["status"] == "invited"
    assert sent[-1][0] == "updated-faculty@example.com" and sent[-1][2] == "invite"
    db.refresh(session)
    assert session.revoked_at is not None
    event = db.scalar(select(AuditEvent).where(
        AuditEvent.action == "account.faculty_profile_updated",
        AuditEvent.entity_id == str(teacher.id)))
    assert set(event.details["fields"]) == {"display_name", "first_name", "last_name", "email"}
    assert event.details["email_changed_requires_verification"] is True


def test_faculty_profile_rejects_duplicate_email_without_changes(client, actors, headers):
    auth = sign_in(client, headers)
    teacher = actors[1]
    response = client.patch(f"/api/accounts/{teacher.id}/profile", headers=auth, json={
        "display_name": "Changed name",
        "email": "student@example.com",
        "college_id": None,
    })
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_exists"
    assert teacher.display_name == "Faculty"


def test_bulk_send_links_reports_successes_and_email_failures(client, db, actors, headers, monkeypatch):
    from fastapi import HTTPException

    invited = Account(email="waiting@example.com", display_name="Waiting", role="faculty",
                      status="invited")
    db.add(invited)
    db.commit()
    sent = []

    def send_link(account, token, purpose):
        if account.id == invited.id:
            raise HTTPException(status_code=503, detail={
                "code": "email_unavailable", "message": "Email could not be sent. Please try again."
            })
        sent.append((account.email, purpose))

    monkeypatch.setattr("app.features.accounts.commands.send_link", send_link)
    auth = sign_in(client, headers)
    response = client.post("/api/accounts/send-links", headers=auth, json={
        "account_ids": [str(invited.id), str(actors[2].id)]
    })

    assert response.status_code == 200, response.text
    assert response.json()["sent"] == 1
    assert response.json()["failed"] == 1
    assert [result["status"] for result in response.json()["results"]] == ["failed", "sent"]
    assert response.json()["results"][0]["message"] == "Email could not be sent. Please try again."
    assert sent == [("student@example.com", "reset")]
    events = db.scalars(select(AuditEvent).where(AuditEvent.action == "account.link_sent")).all()
    assert [event.entity_id for event in events] == [str(actors[2].id)]


def test_bulk_send_links_validates_before_sending_and_requires_admin(client, db, actors, headers, sent):
    auth = sign_in(client, headers)
    invited = Account(email="waiting@example.com", display_name="Waiting", role="faculty",
                      status="invited")
    inactive = Account(email="inactive@example.com", display_name="Inactive", role="faculty",
                       status="inactive")
    db.add_all([invited, inactive])
    db.commit()

    response = client.post("/api/accounts/send-links", headers=auth, json={
        "account_ids": [str(actors[2].id), str(inactive.id)]
    })
    assert response.status_code == 409
    assert sent == []

    response = client.post("/api/accounts/send-links", headers=auth, json={
        "account_ids": [str(invited.id), str(invited.id)]
    })
    assert response.status_code == 422
    assert sent == []

    client.post("/api/auth/logout", headers=auth)
    faculty_auth = sign_in(client, headers, "faculty")
    response = client.post("/api/accounts/send-links", headers=faculty_auth, json={
        "account_ids": [str(invited.id)]
    })
    assert response.status_code == 403


def test_emailed_links_have_a_clear_subject(monkeypatch):
    import smtplib
    from types import SimpleNamespace

    from app.features.accounts import commands
    seen = []

    class FakeSmtp:
        def __init__(self, *a, **k): pass
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def send_message(self, message): seen.append(message["Subject"])
        def starttls(self): pass
        def login(self, *a): pass
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtp)
    account = SimpleNamespace(email="x@example.com", display_name="X")
    for purpose in ("invite", "reset", "handover"):
        commands.send_link(account, "tok", purpose)
    assert seen[0].startswith("You are invited") and seen[1] == "Reset your LearnSync password"
    assert "ownership" in seen[2] and not any(s == f"LearnSync: {p}" for s, p in zip(seen, ("invite", "reset", "handover")))
