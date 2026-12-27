
from datetime import date, timedelta

from sqlalchemy import select

from app.models import EmployerProfile, JobPosting, User


BASE = "/api/v1"
PASSWORD = "TestPassword@123"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def register_user(client, email, role="candidate", name="Test User"):
    return client.post(
        f"{BASE}/users/register",
        json={
            "name": name,
            "email": email,
            "password": PASSWORD,
            "role": role,
        },
    )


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


def create_employer(client, email):
    response = register_user(
        client,
        email,
        role="employer",
        name="Test Employer",
    )

    assert response.status_code == 201, response.text

    user_id = response.json()["id"]
    token = login_token(client, email)

    return user_id, token


def create_candidate(client, email):
    response = register_user(client, email)

    assert response.status_code == 201, response.text

    user_id = response.json()["id"]
    token = login_token(client, email)

    return user_id, token


def create_admin(client, db_session, email):
    response = register_user(client, email)

    assert response.status_code == 201, response.text

    admin = db_session.scalar(
        select(User).where(User.email == email)
    )

    assert admin is not None

    admin.role = "admin"
    db_session.commit()

    token = login_token(client, email)

    return admin.id, token


def create_employer_profile(client, token):
    return client.post(
        f"{BASE}/employer/profile",
        json={
            "company_name": "Test Technologies",
            "industry": "Information Technology",
            "location": "Kolkata",
        },
        headers=headers(token),
    )


def create_job(client, token, data=None):
    if data is None:
        data = {
            "title": "Python Backend Developer",
            "description": (
                "We are looking for a skilled Python backend developer "
                "to join our engineering team."
            ),
            "requirements": "Python, FastAPI, PostgreSQL, SQLAlchemy",
            "location": "Kolkata",
            "job_type": "full_time",
            "experience_level": "entry_level",
            "salary_min": 30000,
            "salary_max": 60000,
            "application_deadline": str(date.today() + timedelta(days=30)),
        }

    return client.post(
        f"{BASE}/jobs/",
        json=data,
        headers=headers(token),
    )


def create_employer_with_profile(client, email):
    user_id, token = create_employer(client, email)

    response = create_employer_profile(client, token)

    assert response.status_code == 201, response.text

    return user_id, token


# --------------------------------------------------
# CREATE JOB POSTING
# --------------------------------------------------

def test_employer_can_create_job_posting(client):
    user_id, token = create_employer_with_profile(
        client,
        "job-create@example.com",
    )

    response = create_job(client, token)

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["employer_id"] == user_id
    assert data["title"] == "Python Backend Developer"
    assert data["job_type"] == "full_time"
    assert data["status"] == "draft"


def test_employer_can_create_job_with_optional_fields_omitted(client):
    _, token = create_employer_with_profile(
        client,
        "job-minimal@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Junior Python Developer",
            "description": (
                "We need a junior Python developer for our backend team."
            ),
            "job_type": "full_time",
        },
    )

    assert response.status_code == 201, response.text
    assert response.json()["requirements"] is None
    assert response.json()["salary_min"] is None
    assert response.json()["salary_max"] is None


def test_candidate_cannot_create_job_posting(client):
    _, token = create_candidate(
        client,
        "candidate-create-job@example.com",
    )

    response = create_job(client, token)

    assert response.status_code == 403


def test_admin_cannot_create_job_posting(client, db_session):
    _, token = create_admin(
        client,
        db_session,
        "admin-create-job@example.com",
    )

    response = create_job(client, token)

    assert response.status_code == 403


def test_create_job_requires_authentication(client):
    response = client.post(
        f"{BASE}/jobs/",
        json={
            "title": "Python Developer",
            "description": (
                "We are looking for a Python developer for our team."
            ),
            "job_type": "full_time",
        },
    )

    assert response.status_code == 401


def test_employer_without_profile_cannot_create_job(client):
    _, token = create_employer(
        client,
        "employer-no-profile@example.com",
    )

    response = create_job(client, token)

    assert response.status_code == 404


# --------------------------------------------------
# CREATE VALIDATION TESTS
# --------------------------------------------------

def test_create_job_requires_title(client):
    _, token = create_employer_with_profile(
        client,
        "job-no-title@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_short_title(client):
    _, token = create_employer_with_profile(
        client,
        "job-short-title@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "AB",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_empty_title(client):
    _, token = create_employer_with_profile(
        client,
        "job-empty-title@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "   ",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_short_description(client):
    _, token = create_employer_with_profile(
        client,
        "job-short-description@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": "Too short",
            "job_type": "full_time",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_invalid_job_type(client):
    _, token = create_employer_with_profile(
        client,
        "job-invalid-type@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "invalid_type",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_invalid_experience_level(client):
    _, token = create_employer_with_profile(
        client,
        "job-invalid-experience@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "experience_level": "expert_unknown",
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_negative_minimum_salary(client):
    _, token = create_employer_with_profile(
        client,
        "job-negative-min@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "salary_min": -1000,
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_negative_maximum_salary(client):
    _, token = create_employer_with_profile(
        client,
        "job-negative-max@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "salary_max": -1000,
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_invalid_salary_range(client):
    _, token = create_employer_with_profile(
        client,
        "job-invalid-salary@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "salary_min": 60000,
            "salary_max": 30000,
        },
    )

    assert response.status_code == 422


def test_create_job_rejects_past_application_deadline(client):
    _, token = create_employer_with_profile(
        client,
        "job-past-deadline@example.com",
    )

    response = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "application_deadline": str(
                date.today() - timedelta(days=1)
            ),
        },
    )

    assert response.status_code == 422


# --------------------------------------------------
# READ JOB POSTINGS
# --------------------------------------------------

def test_public_can_get_all_published_jobs(client, db_session):
    _, token = create_employer_with_profile(
        client,
        "job-public-list@example.com",
    )

    job = create_job(client, token)

    assert job.status_code == 201, job.text

    job_id = job.json()["id"]

    _, admin_token = create_admin(
        client,
        db_session,
        "job-public-admin@example.com",
    )

    publish_response = client.patch(
        f"{BASE}/jobs/{job_id}",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert publish_response.status_code == 200, publish_response.text

    response = client.get(f"{BASE}/jobs/")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] >= 1
    assert data["page"] == 1
    assert data["page_size"] == 10
    assert any(item["id"] == job_id for item in data["items"])


def test_public_job_list_does_not_show_draft_jobs(client):
    _, token = create_employer_with_profile(
        client,
        "job-public-draft@example.com",
    )

    job = create_job(client, token)

    assert job.status_code == 201, job.text

    response = client.get(f"{BASE}/jobs/")

    assert response.status_code == 200

    data = response.json()

    assert all(
        item["id"] != job.json()["id"]
        for item in data["items"]
    )


def test_employer_can_get_own_jobs(client):
    _, token = create_employer_with_profile(
        client,
        "job-my-list@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    response = client.get(
        f"{BASE}/jobs/my-jobs",
        headers=headers(token),
    )

    assert response.status_code == 200
    assert any(
        item["id"] == created_job.json()["id"]
        for item in response.json()
    )


def test_employer_job_list_requires_authentication(client):
    response = client.get(f"{BASE}/jobs/my-jobs")

    assert response.status_code == 401


def test_candidate_cannot_get_employer_jobs(client):
    _, token = create_candidate(
        client,
        "candidate-my-jobs@example.com",
    )

    response = client.get(
        f"{BASE}/jobs/my-jobs",
        headers=headers(token),
    )

    assert response.status_code == 403


def test_public_can_get_published_job_by_id(client, db_session):
    _, employer_token = create_employer_with_profile(
        client,
        "job-public-detail@example.com",
    )

    created_job = create_job(client, employer_token)

    assert created_job.status_code == 201, created_job.text

    job_id = created_job.json()["id"]

    _, admin_token = create_admin(
        client,
        db_session,
        "job-detail-admin@example.com",
    )

    publish_response = client.patch(
        f"{BASE}/jobs/{job_id}",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert publish_response.status_code == 200, publish_response.text

    response = client.get(f"{BASE}/jobs/{job_id}")

    assert response.status_code == 200
    assert response.json()["id"] == job_id


def test_public_cannot_get_draft_job_by_id(client):
    _, token = create_employer_with_profile(
        client,
        "job-draft-detail@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    response = client.get(
        f"{BASE}/jobs/{created_job.json()['id']}"
    )

    assert response.status_code == 404


def test_get_missing_job_returns_404(client):
    response = client.get(f"{BASE}/jobs/999999")

    assert response.status_code == 404


# --------------------------------------------------
# UPDATE JOB POSTING
# --------------------------------------------------

def test_employer_can_update_own_job(client):
    _, token = create_employer_with_profile(
        client,
        "job-update-own@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    job_id = created_job.json()["id"]

    response = client.patch(
        f"{BASE}/jobs/{job_id}",
        json={
            "title": "Senior Python Backend Developer",
            "location": "Bengaluru",
        },
        headers=headers(token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["title"] == "Senior Python Backend Developer"
    assert response.json()["location"] == "Bengaluru"


def test_employer_cannot_update_another_employers_job(client):
    _, first_token = create_employer_with_profile(
        client,
        "job-owner-one@example.com",
    )

    _, second_token = create_employer_with_profile(
        client,
        "job-owner-two@example.com",
    )

    created_job = create_job(client, first_token)

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"title": "Unauthorized Update"},
        headers=headers(second_token),
    )

    assert response.status_code == 403


def test_candidate_cannot_update_job(client):
    _, employer_token = create_employer_with_profile(
        client,
        "job-candidate-update-owner@example.com",
    )

    created_job = create_job(client, employer_token)

    assert created_job.status_code == 201, created_job.text

    _, candidate_token = create_candidate(
        client,
        "job-candidate-update@example.com",
    )

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"title": "Unauthorized Update"},
        headers=headers(candidate_token),
    )

    assert response.status_code == 403


def test_admin_can_update_any_job(client, db_session):
    _, employer_token = create_employer_with_profile(
        client,
        "job-admin-update-owner@example.com",
    )

    created_job = create_job(client, employer_token)

    assert created_job.status_code == 201, created_job.text

    _, admin_token = create_admin(
        client,
        db_session,
        "job-admin-update@example.com",
    )

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"status": "published"},
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "published"


def test_update_job_requires_authentication(client):
    response = client.patch(
        f"{BASE}/jobs/999999",
        json={"title": "Updated Job Title"},
    )

    assert response.status_code == 401


def test_update_missing_job_returns_404(client):
    _, token = create_employer(
        client,
        "job-update-missing@example.com",
    )

    response = client.patch(
        f"{BASE}/jobs/999999",
        json={"title": "Updated Job Title"},
        headers=headers(token),
    )

    assert response.status_code == 404


def test_update_job_without_fields_returns_422(client):
    _, token = create_employer_with_profile(
        client,
        "job-empty-update@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={},
        headers=headers(token),
    )

    assert response.status_code == 422


def test_update_job_rejects_null_title(client):
    _, token = create_employer_with_profile(
        client,
        "job-null-title@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"title": None},
        headers=headers(token),
    )

    assert response.status_code == 422


def test_update_job_rejects_invalid_job_type(client):
    _, token = create_employer_with_profile(
        client,
        "job-update-invalid-type@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"job_type": "invalid_type"},
        headers=headers(token),
    )

    assert response.status_code == 422


def test_update_job_rejects_invalid_status(client, db_session):
    _, token = create_employer_with_profile(
        client,
        "job-update-invalid-status@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    _, admin_token = create_admin(
        client,
        db_session,
        "job-invalid-status-admin@example.com",
    )

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"status": "invalid_status"},
        headers=headers(admin_token),
    )

    assert response.status_code == 422


def test_update_job_rejects_invalid_combined_salary_range(client):
    _, token = create_employer_with_profile(
        client,
        "job-update-salary@example.com",
    )

    created_job = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "salary_min": 50000,
            "salary_max": 80000,
        },
    )

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"salary_max": 40000},
        headers=headers(token),
    )

    assert response.status_code == 422


def test_update_job_can_clear_salary_minimum(client):
    _, token = create_employer_with_profile(
        client,
        "job-clear-salary@example.com",
    )

    created_job = create_job(
        client,
        token,
        {
            "title": "Python Developer",
            "description": (
                "We are looking for a backend developer for our team."
            ),
            "job_type": "full_time",
            "salary_min": 30000,
            "salary_max": 60000,
        },
    )

    assert created_job.status_code == 201, created_job.text

    response = client.patch(
        f"{BASE}/jobs/{created_job.json()['id']}",
        json={"salary_min": None},
        headers=headers(token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["salary_min"] is None


# --------------------------------------------------
# DELETE JOB POSTING
# --------------------------------------------------

def test_employer_can_delete_own_job(client, db_session):
    _, token = create_employer_with_profile(
        client,
        "job-delete-own@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    job_id = created_job.json()["id"]

    response = client.delete(
        f"{BASE}/jobs/{job_id}",
        headers=headers(token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["id"] == job_id
    assert db_session.get(JobPosting, job_id) is None


def test_employer_cannot_delete_another_employers_job(client):
    _, first_token = create_employer_with_profile(
        client,
        "job-delete-owner-one@example.com",
    )

    _, second_token = create_employer_with_profile(
        client,
        "job-delete-owner-two@example.com",
    )

    created_job = create_job(client, first_token)

    assert created_job.status_code == 201, created_job.text

    response = client.delete(
        f"{BASE}/jobs/{created_job.json()['id']}",
        headers=headers(second_token),
    )

    assert response.status_code == 403


def test_candidate_cannot_delete_job(client):
    _, employer_token = create_employer_with_profile(
        client,
        "job-candidate-delete-owner@example.com",
    )

    created_job = create_job(client, employer_token)

    assert created_job.status_code == 201, created_job.text

    _, candidate_token = create_candidate(
        client,
        "job-candidate-delete@example.com",
    )

    response = client.delete(
        f"{BASE}/jobs/{created_job.json()['id']}",
        headers=headers(candidate_token),
    )

    assert response.status_code == 403


def test_admin_can_delete_any_job(client, db_session):
    _, employer_token = create_employer_with_profile(
        client,
        "job-admin-delete-owner@example.com",
    )

    created_job = create_job(client, employer_token)

    assert created_job.status_code == 201, created_job.text

    job_id = created_job.json()["id"]

    _, admin_token = create_admin(
        client,
        db_session,
        "job-admin-delete@example.com",
    )

    response = client.delete(
        f"{BASE}/jobs/{job_id}",
        headers=headers(admin_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["id"] == job_id
    assert db_session.get(JobPosting, job_id) is None


def test_delete_job_requires_authentication(client):
    response = client.delete(f"{BASE}/jobs/999999")

    assert response.status_code == 401


def test_delete_missing_job_returns_404(client):
    _, token = create_employer(
        client,
        "job-delete-missing@example.com",
    )

    response = client.delete(
        f"{BASE}/jobs/999999",
        headers=headers(token),
    )

    assert response.status_code == 404


# --------------------------------------------------
# SQLALCHEMY RELATIONSHIP AND CASCADE
# --------------------------------------------------

def test_employer_profile_has_job_postings_relationship(
    client,
    db_session,
):
    employer_id, token = create_employer_with_profile(
        client,
        "job-relationship@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    profile = db_session.get(EmployerProfile, employer_id)

    assert profile is not None
    assert len(profile.job_postings) == 1
    assert profile.job_postings[0].title == "Python Backend Developer"


def test_deleting_employer_profile_cascades_job_postings(
    client,
    db_session,
):
    employer_id, token = create_employer_with_profile(
        client,
        "job-profile-cascade@example.com",
    )

    created_job = create_job(client, token)

    assert created_job.status_code == 201, created_job.text

    job_id = created_job.json()["id"]

    response = client.delete(
        f"{BASE}/employer/profile/me",
        headers=headers(token),
    )

    assert response.status_code == 200, response.text

    assert db_session.get(EmployerProfile, employer_id) is None
    assert db_session.get(JobPosting, job_id) is None
