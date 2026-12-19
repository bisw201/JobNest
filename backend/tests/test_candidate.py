import pytest
from sqlalchemy import select

from app.models import CandidateProfile, User

BASE = "/api/v1"
PASSWORD = "TestPassword@123"


def register_user(
    client,
    email: str,
    name: str = "Test User",
    role: str = "candidate",
    password: str = PASSWORD,
):
    return client.post(
        f"{BASE}/users/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "role": role,
        },
    )


def login_token(client, email: str, password: str = PASSWORD) -> str:
    response = client.post(
        f"{BASE}/users/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def create_profile(client, user_id: int, token: str, data: dict | None = None):
    return client.post(
        f"{BASE}/candidate/profile",
        params={"user_id": user_id},
        json=data or {},
        headers=auth_headers(token),
    )


def create_registered_candidate(client, email: str, name: str = "Candidate Test"):
    response = register_user(client, email=email, name=name, role="candidate")
    assert response.status_code == 201, response.text
    user_id = response.json()["id"]
    token = login_token(client, email)
    return user_id, token


def create_admin(client, db_session, email: str = "admin@example.com"):
    """Create a normal account, then promote it directly for admin-only tests."""
    response = register_user(
        client,
        email=email,
        name="Test Admin",
        role="candidate",
    )
    assert response.status_code == 201, response.text

    admin_user = db_session.scalar(select(User).where(User.email == email))
    assert admin_user is not None
    admin_user.role = "admin"
    db_session.commit()

    return admin_user.id, login_token(client, email)


# ---------------------------------------------------------------------------
# CREATE PROFILE
# ---------------------------------------------------------------------------

def test_candidate_can_create_own_profile(client):
    user_id, token = create_registered_candidate(client, "create-own@example.com")

    response = create_profile(
        client,
        user_id,
        token,
        {
            "phone": "9876543210",
            "location": "Kolkata",
            "headline": "Python Developer",
            "bio": "Backend developer",
            "skills": ["Python", "FastAPI", "PostgreSQL"],
            "experience_years": 2,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == user_id
    assert body["phone"] == "9876543210"
    assert body["location"] == "Kolkata"
    assert body["skills"] == ["Python", "FastAPI", "PostgreSQL"]


def test_candidate_can_create_profile_with_optional_fields_omitted(client):
    user_id, token = create_registered_candidate(client, "create-minimal@example.com")

    response = create_profile(client, user_id, token)

    assert response.status_code == 201
    assert response.json()["user_id"] == user_id
    assert response.json()["phone"] is None
    assert response.json()["skills"] is None


def test_admin_can_create_profile_for_candidate(client, db_session):
    candidate_id, _ = create_registered_candidate(
        client, "admin-create-target@example.com"
    )
    _, admin_token = create_admin(client, db_session, "admin-create@example.com")

    response = create_profile(client, candidate_id, admin_token, {"headline": "Candidate"})

    assert response.status_code == 201
    assert response.json()["user_id"] == candidate_id


def test_employer_cannot_create_candidate_profile(client):
    response = register_user(
        client,
        email="employer-create@example.com",
        name="Test Employer",
        role="employer",
    )
    assert response.status_code == 201, response.text
    employer_id = response.json()["id"]
    token = login_token(client, "employer-create@example.com")

    response = create_profile(client, employer_id, token)

    assert response.status_code == 403
    assert response.json()["detail"] == "Only candidate accounts can have candidate profiles"


def test_candidate_cannot_create_profile_for_another_user(client):
    _, candidate_token = create_registered_candidate(
        client, "candidate-create-other@example.com"
    )
    other_id, _ = create_registered_candidate(
        client, "candidate-create-target@example.com"
    )

    response = create_profile(client, other_id, candidate_token)

    assert response.status_code == 403


def test_create_candidate_profile_requires_authentication(client):
    response = client.post(
        f"{BASE}/candidate/profile",
        params={"user_id": 123},
        json={},
    )

    assert response.status_code == 401


def test_admin_create_profile_for_nonexistent_user_returns_404(client, db_session):
    _, admin_token = create_admin(client, db_session, "admin-missing-user@example.com")

    response = create_profile(client, 999999, admin_token)

    assert response.status_code == 404
    assert response.json()["detail"] == "User Not Found"


def test_create_duplicate_candidate_profile_returns_409(client):
    user_id, token = create_registered_candidate(client, "duplicate-profile@example.com")

    first_response = create_profile(client, user_id, token, {"headline": "First"})
    assert first_response.status_code == 201

    second_response = create_profile(client, user_id, token, {"headline": "Second"})

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Candidate Profile Already Exists"


def test_create_candidate_profile_rejects_negative_experience(client):
    user_id, token = create_registered_candidate(client, "negative-years@example.com")

    response = create_profile(
        client,
        user_id,
        token,
        {"experience_years": -1},
    )

    assert response.status_code == 422


def test_create_candidate_profile_rejects_phone_too_long(client):
    user_id, token = create_registered_candidate(client, "long-phone@example.com")

    response = create_profile(
        client,
        user_id,
        token,
        {"phone": "1" * 21},
    )

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# READ PROFILE
# ---------------------------------------------------------------------------

def test_admin_can_get_all_candidate_profiles(client, db_session):
    first_id, first_token = create_registered_candidate(
        client, "list-candidate-one@example.com"
    )
    second_id, second_token = create_registered_candidate(
        client, "list-candidate-two@example.com"
    )
    assert create_profile(client, first_id, first_token).status_code == 201
    assert create_profile(client, second_id, second_token).status_code == 201

    _, admin_token = create_admin(client, db_session, "list-admin@example.com")
    response = client.get(
        f"{BASE}/candidate/",
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert {item["user_id"] for item in response.json()} == {first_id, second_id}


def test_get_all_candidate_profiles_requires_authentication(client):
    response = client.get(f"{BASE}/candidate/")

    assert response.status_code == 401


def test_candidate_cannot_get_all_candidate_profiles(client):
    _, token = create_registered_candidate(client, "list-forbidden@example.com")

    response = client.get(
        f"{BASE}/candidate/",
        headers=auth_headers(token),
    )

    assert response.status_code == 403


def test_candidate_can_get_own_profile(client):
    user_id, token = create_registered_candidate(client, "get-own@example.com")
    create_response = create_profile(
        client, user_id, token, {"headline": "My profile"}
    )
    assert create_response.status_code == 201

    response = client.get(
        f"{BASE}/candidate/{user_id}",
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == user_id
    assert response.json()["headline"] == "My profile"


def test_get_candidate_profile_requires_authentication(client):
    response = client.get(f"{BASE}/candidate/123")

    assert response.status_code == 401


def test_candidate_cannot_get_another_candidates_profile(client):
    _, owner_token = create_registered_candidate(
        client, "get-other-owner@example.com"
    )
    other_id, other_token = create_registered_candidate(
        client, "get-other-target@example.com"
    )
    assert create_profile(client, other_id, other_token).status_code == 201

    response = client.get(
        f"{BASE}/candidate/{other_id}",
        headers=auth_headers(owner_token),
    )

    assert response.status_code == 403


def test_admin_can_get_another_candidates_profile(client, db_session):
    candidate_id, candidate_token = create_registered_candidate(
        client, "admin-get-target@example.com"
    )
    assert create_profile(client, candidate_id, candidate_token).status_code == 201
    _, admin_token = create_admin(client, db_session, "admin-get@example.com")

    response = client.get(
        f"{BASE}/candidate/{candidate_id}",
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == candidate_id


def test_admin_get_nonexistent_candidate_profile_returns_404(client, db_session):
    _, admin_token = create_admin(client, db_session, "admin-get-missing@example.com")

    response = client.get(
        f"{BASE}/candidate/999999",
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# UPDATE PROFILE
# ---------------------------------------------------------------------------

def test_candidate_can_update_own_profile(client):
    user_id, token = create_registered_candidate(client, "update-own@example.com")
    assert create_profile(client, user_id, token, {"headline": "Old headline"}).status_code == 201

    response = client.patch(
        f"{BASE}/candidate/profile/{user_id}",
        json={"headline": "Updated Python Developer", "location": "Kolkata"},
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert response.json()["headline"] == "Updated Python Developer"
    assert response.json()["location"] == "Kolkata"


def test_update_candidate_profile_requires_authentication(client):
    response = client.patch(
        f"{BASE}/candidate/profile/123",
        json={"headline": "Updated"},
    )

    assert response.status_code == 401


def test_candidate_cannot_update_another_candidates_profile(client):
    _, owner_token = create_registered_candidate(
        client, "update-other-owner@example.com"
    )
    target_id, target_token = create_registered_candidate(
        client, "update-other-target@example.com"
    )
    assert create_profile(client, target_id, target_token, {"headline": "Original"}).status_code == 201

    response = client.patch(
        f"{BASE}/candidate/profile/{target_id}",
        json={"headline": "Unauthorized change"},
        headers=auth_headers(owner_token),
    )

    assert response.status_code == 403


def test_admin_can_update_another_candidates_profile(client, db_session):
    candidate_id, candidate_token = create_registered_candidate(
        client, "admin-update-target@example.com"
    )
    assert create_profile(client, candidate_id, candidate_token).status_code == 201
    _, admin_token = create_admin(client, db_session, "admin-update@example.com")

    response = client.patch(
        f"{BASE}/candidate/profile/{candidate_id}",
        json={"headline": "Updated by admin"},
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["headline"] == "Updated by admin"


def test_admin_update_nonexistent_candidate_profile_returns_404(client, db_session):
    _, admin_token = create_admin(client, db_session, "admin-update-missing@example.com")

    response = client.patch(
        f"{BASE}/candidate/profile/999999",
        json={"headline": "Does not matter"},
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 404


def test_update_candidate_profile_without_fields_returns_422(client):
    user_id, token = create_registered_candidate(client, "empty-update@example.com")
    assert create_profile(client, user_id, token).status_code == 201

    response = client.patch(
        f"{BASE}/candidate/profile/{user_id}",
        json={},
        headers=auth_headers(token),
    )

    assert response.status_code == 422


def test_update_candidate_profile_rejects_negative_experience(client):
    user_id, token = create_registered_candidate(client, "update-negative@example.com")
    assert create_profile(client, user_id, token).status_code == 201

    response = client.patch(
        f"{BASE}/candidate/profile/{user_id}",
        json={"experience_years": -2},
        headers=auth_headers(token),
    )

    assert response.status_code == 422


# ---------------------------------------------------------------------------
# DELETE PROFILE
# ---------------------------------------------------------------------------

def test_candidate_can_delete_own_profile(client, db_session):
    user_id, token = create_registered_candidate(client, "delete-own@example.com")
    assert create_profile(client, user_id, token, {"headline": "Delete me"}).status_code == 201

    response = client.delete(
        f"{BASE}/candidate/profile/{user_id}",
        headers=auth_headers(token),
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == user_id
    assert db_session.get(CandidateProfile, user_id) is None


def test_delete_candidate_profile_requires_authentication(client):
    response = client.delete(f"{BASE}/candidate/profile/123")

    assert response.status_code == 401


def test_candidate_cannot_delete_another_candidates_profile(client):
    _, owner_token = create_registered_candidate(
        client, "delete-other-owner@example.com"
    )
    target_id, target_token = create_registered_candidate(
        client, "delete-other-target@example.com"
    )
    assert create_profile(client, target_id, target_token).status_code == 201

    response = client.delete(
        f"{BASE}/candidate/profile/{target_id}",
        headers=auth_headers(owner_token),
    )

    assert response.status_code == 403


def test_admin_can_delete_another_candidates_profile(client, db_session):
    candidate_id, candidate_token = create_registered_candidate(
        client, "admin-delete-target@example.com"
    )
    assert create_profile(client, candidate_id, candidate_token).status_code == 201
    _, admin_token = create_admin(client, db_session, "admin-delete@example.com")

    response = client.delete(
        f"{BASE}/candidate/profile/{candidate_id}",
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["user_id"] == candidate_id
    assert db_session.get(CandidateProfile, candidate_id) is None


def test_admin_delete_nonexistent_candidate_profile_returns_404(client, db_session):
    _, admin_token = create_admin(client, db_session, "admin-delete-missing@example.com")

    response = client.delete(
        f"{BASE}/candidate/profile/999999",
        headers=auth_headers(admin_token),
    )

    assert response.status_code == 404


# ---------------------------------------------------------------------------
# SQLALCHEMY RELATIONSHIP AND CASCADE
# ---------------------------------------------------------------------------

def test_user_candidate_profile_relationship(client, db_session):
    user_id, token = create_registered_candidate(client, "relationship@example.com")
    response = create_profile(
        client,
        user_id,
        token,
        {"headline": "Relationship test"},
    )
    assert response.status_code == 201

    user = db_session.get(User, user_id)
    profile = db_session.get(CandidateProfile, user_id)

    assert user is not None
    assert profile is not None
    assert user.candidate_profile is profile
    assert profile.user is user


def test_deleting_user_cascades_candidate_profile(client, db_session):
    user_id, token = create_registered_candidate(client, "cascade-delete@example.com")
    response = create_profile(client, user_id, token, {"headline": "Cascade test"})
    assert response.status_code == 201

    user = db_session.get(User, user_id)
    assert user is not None
    assert db_session.get(CandidateProfile, user_id) is not None

    db_session.delete(user)
    db_session.commit()

    assert db_session.get(User, user_id) is None
    assert db_session.get(CandidateProfile, user_id) is None
