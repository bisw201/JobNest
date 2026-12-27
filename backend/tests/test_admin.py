
from datetime import date, timedelta

from sqlalchemy import select

from app.models.users import User
from app.models.job_posting import JobPosting


BASE = "/api/v1"
PASSWORD = "TestPassword@123"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def register_user(client, email, role="candidate", name="Test User"):
    response = client.post(
        f"{BASE}/users/register",
        json={
            "name": name,
            "email": email,
            "password": PASSWORD,
            "role": role,
        },
    )

    assert response.status_code == 201, response.text
    return response.json()["id"]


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


def create_admin(client, db_session, email):
    user_id = register_user(client, email)

    user = db_session.get(User, user_id)
    user.role = "admin"
    db_session.commit()

    token = login_token(client, email)

    return user_id, token


def create_candidate(client, email):
    user_id = register_user(client, email)
    token = login_token(client, email)

    return user_id, token


def create_employer(client, email):
    user_id = register_user(
        client,
        email,
        role="employer",
        name="Test Employer",
    )

    token = login_token(client, email)

    response = client.post(
        f"{BASE}/employer/profile",
        json={
            "company_name": "Test Technologies",
            "industry": "Information Technology",
            "location": "Kolkata",
        },
        headers=headers(token),
    )

    assert response.status_code == 201, response.text

    return user_id, token


def create_job(client, employer_token):
    response = client.post(
        f"{BASE}/jobs/",
        json={
            "title": "Python Backend Developer",
            "description": "Looking for a Python backend developer.",
            "requirements": "Python, FastAPI, PostgreSQL",
            "location": "Kolkata",
            "job_type": "full_time",
            "experience_level": "entry_level",
            "salary_min": 30000,
            "salary_max": 60000,
            "application_deadline": str(
                date.today() + timedelta(days=30)
            ),
        },
        headers=headers(employer_token),
    )

    assert response.status_code == 201, response.text
    return response.json()["id"]


# --------------------------------------------------
# USER MANAGEMENT
# --------------------------------------------------

def test_admin_can_get_all_users(client, db_session):
    admin_id, admin_token = create_admin(
        client, db_session, "admin-list@example.com"
    )

    candidate_id, _ = create_candidate(
        client, "admin-list-candidate@example.com"
    )

    response = client.get(
        f"{BASE}/admin/users",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text

    user_ids = [user["id"] for user in response.json()]

    assert admin_id in user_ids
    assert candidate_id in user_ids


def test_admin_can_get_user_by_id(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-detail@example.com"
    )

    user_id, _ = create_candidate(
        client, "admin-detail-user@example.com"
    )

    response = client.get(
        f"{BASE}/admin/users/{user_id}",
        headers=headers(admin_token),
    )

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_admin_get_user_not_found(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-user-not-found@example.com"
    )

    response = client.get(
        f"{BASE}/admin/users/999999",
        headers=headers(admin_token),
    )

    assert response.status_code == 404


def test_admin_can_deactivate_user(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-deactivate@example.com"
    )

    user_id, _ = create_candidate(
        client, "deactivate-user@example.com"
    )

    response = client.patch(
        f"{BASE}/admin/users/{user_id}/deactivate",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text

    user = db_session.get(User, user_id)
    assert user.is_active is False


def test_admin_can_activate_user(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-activate@example.com"
    )

    user_id, _ = create_candidate(
        client, "activate-user@example.com"
    )

    user = db_session.get(User, user_id)
    user.is_active = False
    db_session.commit()

    response = client.patch(
        f"{BASE}/admin/users/{user_id}/activate",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text

    db_session.refresh(user)
    assert user.is_active is True


def test_admin_cannot_deactivate_own_account(client, db_session):
    admin_id, admin_token = create_admin(
        client, db_session, "admin-self-deactivate@example.com"
    )

    response = client.patch(
        f"{BASE}/admin/users/{admin_id}/deactivate",
        headers=headers(admin_token),
    )

    assert response.status_code == 400

    admin = db_session.get(User, admin_id)
    assert admin.is_active is True


# --------------------------------------------------
# JOB MANAGEMENT
# --------------------------------------------------

def test_admin_can_get_all_jobs(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-jobs@example.com"
    )

    _, employer_token = create_employer(
        client, "admin-jobs-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    response = client.get(
        f"{BASE}/admin/jobs",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text

    job_ids = [job["id"] for job in response.json()]
    assert job_id in job_ids


def test_admin_can_delete_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-delete-job@example.com"
    )

    _, employer_token = create_employer(
        client, "admin-delete-job-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    response = client.delete(
        f"{BASE}/admin/jobs/{job_id}",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["id"] == job_id

    deleted_job = db_session.get(JobPosting, job_id)
    assert deleted_job is None


def test_admin_delete_missing_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "admin-missing-job@example.com"
    )

    response = client.delete(
        f"{BASE}/admin/jobs/999999",
        headers=headers(admin_token),
    )

    assert response.status_code == 404


# --------------------------------------------------
# AUTHENTICATION AND AUTHORIZATION
# --------------------------------------------------

def test_candidate_cannot_access_admin_users(client, db_session):
    _, candidate_token = create_candidate(
        client, "admin-access-denied@example.com"
    )

    response = client.get(
        f"{BASE}/admin/users",
        headers=headers(candidate_token),
    )

    assert response.status_code == 403


def test_employer_cannot_access_admin_jobs(client, db_session):
    _, employer_token = create_employer(
        client, "admin-employer-denied@example.com"
    )

    response = client.get(
        f"{BASE}/admin/jobs",
        headers=headers(employer_token),
    )

    assert response.status_code == 403


def test_admin_endpoints_require_authentication(client):
    response = client.get(f"{BASE}/admin/users")

    assert response.status_code == 401



# --------------------------------------------------
# ADMIN JOB MODERATION
# --------------------------------------------------

def test_admin_can_publish_draft_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-publish-admin@example.com"
    )

    _, employer_token = create_employer(
        client, "moderate-publish-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    job = db_session.get(JobPosting, job_id)
    assert job.status == "draft"

    response = client.patch(
        f"{BASE}/admin/jobs/{job_id}/status",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "published"

    db_session.refresh(job)
    assert job.status == "published"


def test_admin_can_close_published_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-close-admin@example.com"
    )

    _, employer_token = create_employer(
        client, "moderate-close-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    job = db_session.get(JobPosting, job_id)
    job.status = "published"
    db_session.commit()

    response = client.patch(
        f"{BASE}/admin/jobs/{job_id}/status",
        json={"status": "closed"},
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "closed"


def test_admin_can_reopen_closed_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-reopen-admin@example.com"
    )

    _, employer_token = create_employer(
        client, "moderate-reopen-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    job = db_session.get(JobPosting, job_id)
    job.status = "closed"
    db_session.commit()

    response = client.patch(
        f"{BASE}/admin/jobs/{job_id}/status",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "published"


def test_admin_cannot_close_draft_job(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-invalid-admin@example.com"
    )

    _, employer_token = create_employer(
        client, "moderate-invalid-employer@example.com"
    )

    job_id = create_job(client, employer_token)

    response = client.patch(
        f"{BASE}/admin/jobs/{job_id}/status",
        json={"status": "closed"},
        headers=headers(admin_token),
    )

    assert response.status_code == 409

    job = db_session.get(JobPosting, job_id)
    assert job.status == "draft"


def test_admin_moderation_job_not_found(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-missing-admin@example.com"
    )

    response = client.patch(
        f"{BASE}/admin/jobs/999999/status",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert response.status_code == 404


def test_non_admin_cannot_moderate_job(client, db_session):
    _, candidate_token = create_candidate(
        client, "moderate-denied-candidate@example.com"
    )

    response = client.patch(
        f"{BASE}/admin/jobs/1/status",
        json={"status": "published"},
        headers=headers(candidate_token),
    )

    assert response.status_code == 403


def test_invalid_moderation_status_returns_422(client, db_session):
    _, admin_token = create_admin(
        client, db_session, "moderate-invalid-status-admin@example.com"
    )

    response = client.patch(
        f"{BASE}/admin/jobs/1/status",
        json={"status": "rejected"},
        headers=headers(admin_token),
    )

    assert response.status_code == 422
