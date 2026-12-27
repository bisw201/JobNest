
import pytest
from sqlalchemy import select

from app.models.notification import Notification
from app.models.users import User


BASE = "/api/v1"
PASSWORD = "TestPassword@123"


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def register_user(client, email, role="candidate"):
    response = client.post(
        f"{BASE}/users/register",
        json={
            "name": "Test User",
            "email": email,
            "password": PASSWORD,
            "role": role,
        },
    )

    assert response.status_code in (200, 201), response.text

    return response


def login_token(client, email):
    response = client.post(
        f"{BASE}/users/login",
        json={
            "email": email,
            "password": PASSWORD,
        },
    )

    assert response.status_code == 200, response.text

    return response.json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_user(client, db_session, email, role="candidate"):
    register_user(client, email, role)

    user = db_session.scalar(
        select(User).where(User.email == email)
    )

    assert user is not None

    token = login_token(client, email)

    return user, token


def create_notification(
    db_session,
    user_id,
    title="Test notification",
    message="This is a test notification.",
    notification_type="application_submitted",
    is_read=False,
):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        is_read=is_read,
    )

    db_session.add(notification)
    db_session.flush()

    return notification


# --------------------------------------------------
# GET /notifications/
# --------------------------------------------------

def test_get_notifications_empty(client, db_session):
    user, token = create_user(
        client, db_session, "empty_notifications@example.com"
    )

    response = client.get(
        f"{BASE}/notifications/",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_notifications_success(client, db_session):
    user, token = create_user(
        client, db_session, "get_notifications@example.com"
    )

    create_notification(db_session, user.id)
    create_notification(
        db_session,
        user.id,
        title="Application update",
        notification_type="application_status_changed",
    )

    response = client.get(
        f"{BASE}/notifications/",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_notifications_only_current_users_notifications(
    client, db_session
):
    user1, token1 = create_user(
        client, db_session, "notification_user1@example.com"
    )

    user2, token2 = create_user(
        client, db_session, "notification_user2@example.com"
    )

    create_notification(db_session, user1.id)
    create_notification(db_session, user2.id)

    response = client.get(
        f"{BASE}/notifications/",
        headers=headers(token1),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["user_id"] == user1.id


def test_get_notifications_works_for_employer(client, db_session):
    employer, token = create_user(
        client,
        db_session,
        "notification_employer@example.com",
        role="employer",
    )

    create_notification(db_session, employer.id)

    response = client.get(
        f"{BASE}/notifications/",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_notifications_requires_authentication(client):
    response = client.get(f"{BASE}/notifications/")

    assert response.status_code == 401


# --------------------------------------------------
# PATCH /notifications/{notification_id}/read
# --------------------------------------------------

def test_mark_notification_as_read(client, db_session):
    user, token = create_user(
        client, db_session, "mark_read@example.com"
    )

    notification = create_notification(
        db_session,
        user.id,
        is_read=False,
    )

    response = client.patch(
        f"{BASE}/notifications/{notification.id}/read",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json()["is_read"] is True


def test_mark_already_read_notification(client, db_session):
    user, token = create_user(
        client, db_session, "already_read@example.com"
    )

    notification = create_notification(
        db_session,
        user.id,
        is_read=True,
    )

    response = client.patch(
        f"{BASE}/notifications/{notification.id}/read",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json()["is_read"] is True


def test_mark_notification_as_read_not_found(client, db_session):
    user, token = create_user(
        client, db_session, "read_not_found@example.com"
    )

    response = client.patch(
        f"{BASE}/notifications/999999/read",
        headers=headers(token),
    )

    assert response.status_code == 404


def test_user_cannot_mark_another_users_notification(
    client, db_session
):
    user1, token1 = create_user(
        client, db_session, "read_owner@example.com"
    )

    user2, token2 = create_user(
        client, db_session, "read_other@example.com"
    )

    notification = create_notification(db_session, user2.id)

    response = client.patch(
        f"{BASE}/notifications/{notification.id}/read",
        headers=headers(token1),
    )

    assert response.status_code == 404

    db_session.refresh(notification)
    assert notification.is_read is False


# --------------------------------------------------
# PATCH /notifications/read-all
# --------------------------------------------------

def test_mark_all_notifications_as_read(client, db_session):
    user, token = create_user(
        client, db_session, "read_all@example.com"
    )

    create_notification(db_session, user.id, is_read=False)
    create_notification(db_session, user.id, is_read=False)
    create_notification(db_session, user.id, is_read=True)

    response = client.patch(
        f"{BASE}/notifications/read-all",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 2

    notifications = db_session.scalars(
        select(Notification).where(
            Notification.user_id == user.id
        )
    ).all()

    assert all(notification.is_read for notification in notifications)


def test_mark_all_when_no_unread_notifications(client, db_session):
    user, token = create_user(
        client, db_session, "read_all_empty@example.com"
    )

    create_notification(db_session, user.id, is_read=True)

    response = client.patch(
        f"{BASE}/notifications/read-all",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 0


def test_read_all_does_not_update_other_users_notifications(
    client, db_session
):
    user1, token1 = create_user(
        client, db_session, "read_all_owner@example.com"
    )

    user2, token2 = create_user(
        client, db_session, "read_all_other@example.com"
    )

    create_notification(db_session, user1.id, is_read=False)
    other_notification = create_notification(
        db_session, user2.id, is_read=False
    )

    response = client.patch(
        f"{BASE}/notifications/read-all",
        headers=headers(token1),
    )

    assert response.status_code == 200
    assert response.json()["updated_count"] == 1

    db_session.refresh(other_notification)
    assert other_notification.is_read is False


# --------------------------------------------------
# DELETE /notifications/{notification_id}
# --------------------------------------------------

def test_delete_notification(client, db_session):
    user, token = create_user(
        client, db_session, "delete_notification@example.com"
    )

    notification = create_notification(db_session, user.id)
    notification_id = notification.id

    response = client.delete(
        f"{BASE}/notifications/{notification_id}",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert response.json()["id"] == notification_id

    deleted_notification = db_session.scalar(
        select(Notification).where(
            Notification.id == notification_id
        )
    )

    assert deleted_notification is None


def test_delete_notification_not_found(client, db_session):
    user, token = create_user(
        client, db_session, "delete_not_found@example.com"
    )

    response = client.delete(
        f"{BASE}/notifications/999999",
        headers=headers(token),
    )

    assert response.status_code == 404


def test_user_cannot_delete_another_users_notification(
    client, db_session
):
    user1, token1 = create_user(
        client, db_session, "delete_owner@example.com"
    )

    user2, token2 = create_user(
        client, db_session, "delete_other@example.com"
    )

    notification = create_notification(db_session, user2.id)

    response = client.delete(
        f"{BASE}/notifications/{notification.id}",
        headers=headers(token1),
    )

    assert response.status_code == 404

    existing_notification = db_session.scalar(
        select(Notification).where(
            Notification.id == notification.id
        )
    )

    assert existing_notification is not None
