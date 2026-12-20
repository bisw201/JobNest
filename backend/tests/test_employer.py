from datetime import datetime

from sqlalchemy import select

from app.models import EmployerProfile, User

BASE = "/api/v1"
PASSWORD = "TestPassword@123"


def register_user(client, email, role="candidate", name="Test User"):
    return client.post(
        f"{BASE}/users/register",
        json={"name": name, "email": email, "password": PASSWORD, "role": role},
    )


def login_token(client, email):
    response = client.post(
        f"{BASE}/users/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def create_employer(client, email):
    response = register_user(client, email, role="employer", name="Test Employer")
    assert response.status_code == 201, response.text
    return response.json()["id"], login_token(client, email)


def create_candidate(client, email):
    response = register_user(client, email)
    assert response.status_code == 201, response.text
    return response.json()["id"], login_token(client, email)


def create_admin(client, db_session, email="admin-employer@example.com"):
    response = register_user(client, email)
    assert response.status_code == 201, response.text
    admin = db_session.scalar(select(User).where(User.email == email))
    assert admin is not None
    admin.role = "admin"
    db_session.commit()
    return admin.id, login_token(client, email)


def create_profile(client, token, data=None):
    return client.post(
        f"{BASE}/employer/profile",
        json=data or {"company_name": "Example Technologies"},
        headers=headers(token),
    )


# CREATE

def test_employer_can_create_profile(client):
    user_id, token = create_employer(client, "emp-create@example.com")
    response = create_profile(client, token, {
        "company_name": "Tech Solutions",
        "company_website": "https://techsolutions.example",
        "industry": "Information Technology",
        "company_size": "51-200",
        "location": "Kolkata",
        "description": "Software development company.",
        "logo_url": "https://techsolutions.example/logo.png",
        "founded_year": 2015,
    })
    assert response.status_code == 201, response.text
    assert response.json()["user_id"] == user_id
    assert response.json()["company_name"] == "Tech Solutions"


def test_employer_can_create_profile_with_optional_fields_omitted(client):
    user_id, token = create_employer(client, "emp-minimal@example.com")
    response = create_profile(client, token, {"company_name": "Minimal Company"})
    assert response.status_code == 201, response.text
    assert response.json()["user_id"] == user_id
    assert response.json()["company_website"] is None


def test_candidate_cannot_create_employer_profile(client):
    _, token = create_candidate(client, "candidate-create-emp@example.com")
    response = create_profile(client, token, {"company_name": "Candidate Company"})
    assert response.status_code == 403


def test_admin_cannot_create_employer_profile(client, db_session):
    _, token = create_admin(client, db_session, "admin-create-emp@example.com")
    response = create_profile(client, token, {"company_name": "Admin Company"})
    assert response.status_code == 403


def test_create_employer_profile_requires_authentication(client):
    response = client.post(
        f"{BASE}/employer/profile", json={"company_name": "No Auth Company"}
    )
    assert response.status_code == 401


def test_create_duplicate_employer_profile_returns_409(client):
    _, token = create_employer(client, "emp-duplicate@example.com")
    assert create_profile(client, token, {"company_name": "First Company"}).status_code == 201
    response = create_profile(client, token, {"company_name": "Second Company"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Employer Profile Already Exists"


def test_create_employer_profile_requires_company_name(client):
    _, token = create_employer(client, "emp-no-name@example.com")
    response = client.post(
        f"{BASE}/employer/profile", json={}, headers=headers(token)
    )
    assert response.status_code == 422


def test_create_employer_profile_rejects_short_company_name(client):
    _, token = create_employer(client, "emp-short-name@example.com")
    response = create_profile(client, token, {"company_name": "A"})
    assert response.status_code == 422


def test_create_employer_profile_rejects_invalid_website(client):
    _, token = create_employer(client, "emp-invalid-url@example.com")
    response = create_profile(client, token, {
        "company_name": "Invalid URL Company",
        "company_website": "not-a-valid-url",
    })
    assert response.status_code == 422


def test_create_employer_profile_rejects_future_founded_year(client):
    _, token = create_employer(client, "emp-future-year@example.com")
    response = create_profile(client, token, {
        "company_name": "Future Company",
        "founded_year": datetime.now().year + 1,
    })
    assert response.status_code == 422


# READ

def test_employer_can_get_own_profile(client):
    user_id, token = create_employer(client, "emp-get-own@example.com")
    assert create_profile(client, token, {"company_name": "Own Company"}).status_code == 201
    response = client.get(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 200
    assert response.json()["user_id"] == user_id
    assert response.json()["company_name"] == "Own Company"


def test_employer_get_own_profile_returns_404_when_missing(client):
    _, token = create_employer(client, "emp-get-missing@example.com")
    response = client.get(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 404


def test_get_own_employer_profile_requires_authentication(client):
    response = client.get(f"{BASE}/employer/profile/me")
    assert response.status_code == 401


def test_candidate_cannot_get_employer_profile(client):
    _, token = create_candidate(client, "candidate-get-emp@example.com")
    response = client.get(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 403


def test_admin_cannot_get_employer_own_profile_endpoint(client, db_session):
    _, token = create_admin(client, db_session, "admin-get-own-emp@example.com")
    response = client.get(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 403


def test_admin_can_get_all_employer_profiles(client, db_session):
    first_id, first_token = create_employer(client, "emp-list-one@example.com")
    second_id, second_token = create_employer(client, "emp-list-two@example.com")
    assert create_profile(client, first_token, {"company_name": "First Listing"}).status_code == 201
    assert create_profile(client, second_token, {"company_name": "Second Listing"}).status_code == 201
    _, admin_token = create_admin(client, db_session, "admin-list-emp@example.com")

    response = client.get(f"{BASE}/employer/profiles", headers=headers(admin_token))
    assert response.status_code == 200
    assert {item["user_id"] for item in response.json()} == {first_id, second_id}


def test_get_all_employer_profiles_requires_authentication(client):
    response = client.get(f"{BASE}/employer/profiles")
    assert response.status_code == 401


def test_employer_cannot_get_all_employer_profiles(client):
    _, token = create_employer(client, "emp-list-forbidden@example.com")
    response = client.get(f"{BASE}/employer/profiles", headers=headers(token))
    assert response.status_code == 403


def test_candidate_cannot_get_all_employer_profiles(client):
    _, token = create_candidate(client, "candidate-list-emp@example.com")
    response = client.get(f"{BASE}/employer/profiles", headers=headers(token))
    assert response.status_code == 403


# UPDATE

def test_employer_can_update_own_profile(client):
    _, token = create_employer(client, "emp-update@example.com")
    assert create_profile(client, token, {"company_name": "Original Company"}).status_code == 201
    response = client.patch(
        f"{BASE}/employer/profile/me",
        json={"company_name": "Updated Company", "location": "Kolkata"},
        headers=headers(token),
    )
    assert response.status_code == 200
    assert response.json()["company_name"] == "Updated Company"
    assert response.json()["location"] == "Kolkata"


def test_update_employer_profile_returns_404_when_missing(client):
    _, token = create_employer(client, "emp-update-missing@example.com")
    response = client.patch(
        f"{BASE}/employer/profile/me",
        json={"company_name": "Updated Company"},
        headers=headers(token),
    )
    assert response.status_code == 404


def test_update_employer_profile_requires_authentication(client):
    response = client.patch(
        f"{BASE}/employer/profile/me", json={"company_name": "Updated Company"}
    )
    assert response.status_code == 401


def test_candidate_cannot_update_employer_profile(client):
    _, token = create_candidate(client, "candidate-update-emp@example.com")
    response = client.patch(
        f"{BASE}/employer/profile/me",
        json={"company_name": "Unauthorized Company"},
        headers=headers(token),
    )
    assert response.status_code == 403


def test_admin_cannot_update_employer_profile(client, db_session):
    _, token = create_admin(client, db_session, "admin-update-emp@example.com")
    response = client.patch(
        f"{BASE}/employer/profile/me",
        json={"company_name": "Admin Updated Company"},
        headers=headers(token),
    )
    assert response.status_code == 403


def test_update_employer_profile_without_fields_returns_422(client):
    _, token = create_employer(client, "emp-empty-update@example.com")
    assert create_profile(client, token, {"company_name": "Empty Update"}).status_code == 201
    response = client.patch(
        f"{BASE}/employer/profile/me", json={}, headers=headers(token)
    )
    assert response.status_code == 422


def test_update_employer_profile_rejects_invalid_website(client):
    _, token = create_employer(client, "emp-update-url@example.com")
    assert create_profile(client, token).status_code == 201
    response = client.patch(
        f"{BASE}/employer/profile/me",
        json={"company_website": "invalid-url"},
        headers=headers(token),
    )
    assert response.status_code == 422


# DELETE

def test_employer_can_delete_own_profile(client, db_session):
    user_id, token = create_employer(client, "emp-delete-own@example.com")
    assert create_profile(client, token, {"company_name": "Delete Own"}).status_code == 201
    response = client.delete(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 200
    assert response.json()["user_id"] == user_id
    assert db_session.get(EmployerProfile, user_id) is None


def test_employer_delete_profile_returns_404_when_missing(client):
    _, token = create_employer(client, "emp-delete-missing@example.com")
    response = client.delete(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 404


def test_employer_delete_own_profile_requires_authentication(client):
    response = client.delete(f"{BASE}/employer/profile/me")
    assert response.status_code == 401


def test_candidate_cannot_delete_employer_profile(client):
    _, token = create_candidate(client, "candidate-delete-emp@example.com")
    response = client.delete(f"{BASE}/employer/profile/me", headers=headers(token))
    assert response.status_code == 403


def test_admin_can_delete_any_employer_profile(client, db_session):
    employer_id, employer_token = create_employer(client, "emp-admin-delete-target@example.com")
    assert create_profile(
        client, employer_token, {"company_name": "Admin Delete Target"}
    ).status_code == 201
    _, admin_token = create_admin(client, db_session, "admin-delete-emp@example.com")

    response = client.delete(
        f"{BASE}/employer/profiles/{employer_id}",
        headers=headers(admin_token),
    )
    assert response.status_code == 200
    assert response.json()["user_id"] == employer_id
    assert db_session.get(EmployerProfile, employer_id) is None


def test_admin_delete_missing_employer_profile_returns_404(client, db_session):
    _, token = create_admin(client, db_session, "admin-delete-missing-emp@example.com")
    response = client.delete(
        f"{BASE}/employer/profiles/999999", headers=headers(token)
    )
    assert response.status_code == 404


def test_employer_cannot_use_admin_delete_endpoint(client):
    _, token = create_employer(client, "emp-admin-delete-forbidden@example.com")
    response = client.delete(
        f"{BASE}/employer/profiles/999999", headers=headers(token)
    )
    assert response.status_code == 403


def test_admin_delete_employer_profile_requires_authentication(client):
    response = client.delete(f"{BASE}/employer/profiles/999999")
    assert response.status_code == 401


# SQLALCHEMY RELATIONSHIP AND CASCADE

def test_user_employer_profile_relationship(client, db_session):
    user_id, token = create_employer(client, "emp-relationship@example.com")
    assert create_profile(
        client, token, {"company_name": "Relationship Company"}
    ).status_code == 201

    user = db_session.get(User, user_id)
    profile = db_session.get(EmployerProfile, user_id)
    assert user is not None
    assert profile is not None
    assert user.employer_profile is profile
    assert profile.user is user


def test_deleting_user_cascades_employer_profile(client, db_session):
    user_id, token = create_employer(client, "emp-cascade@example.com")
    assert create_profile(
        client, token, {"company_name": "Cascade Company"}
    ).status_code == 201

    user = db_session.get(User, user_id)
    assert user is not None
    db_session.delete(user)
    db_session.commit()

    assert db_session.get(User, user_id) is None
    assert db_session.get(EmployerProfile, user_id) is None
