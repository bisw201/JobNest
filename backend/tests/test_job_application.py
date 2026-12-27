
from datetime import date, timedelta

from sqlalchemy import select

from app.models import EmployerProfile, JobPosting, User
from app.models.candidate_profile import CandidateProfile
from app.models.job_application import JobApplication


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


def create_candidate(client, email):
    response = register_user(client, email)

    assert response.status_code == 201, response.text

    user_id = response.json()["id"]
    token = login_token(client, email)

    return user_id, token


def create_candidate_with_profile(client, db_session, email):
    user_id, token = create_candidate(client, email)

    profile = CandidateProfile(user_id=user_id)

    db_session.add(profile)
    db_session.commit()

    return user_id, token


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


def create_employer_with_profile(client, email):
    user_id, token = create_employer(client, email)

    response = create_employer_profile(client, token)

    assert response.status_code == 201, response.text

    return user_id, token


def create_job(client, token):
    return client.post(
        f"{BASE}/jobs/",
        json={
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
            "application_deadline": str(
                date.today() + timedelta(days=30)
            ),
        },
        headers=headers(token),
    )


def create_published_job(client, db_session, email):
    _, employer_token = create_employer_with_profile(client, email)

    response = create_job(client, employer_token)

    assert response.status_code == 201, response.text

    job_id = response.json()["id"]

    # Publish the job directly for test setup.
    job = db_session.get(JobPosting, job_id)

    assert job is not None

    job.status = "published"
    db_session.commit()

    return job_id


def apply_for_job(client, job_id, token, data=None):
    if data is None:
        data = {
            "cover_letter": (
                "I am interested in this Python Developer position."
            ),
            "resume_url": "https://example.com/resume.pdf",
        }

    return client.post(
        f"{BASE}/applications/{job_id}",
        json=data,
        headers=headers(token),
    )


# --------------------------------------------------
# SUCCESSFUL APPLICATION TESTS
# --------------------------------------------------

def test_candidate_can_apply_for_published_job(client, db_session):
    candidate_id, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-success@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-success-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["candidate_id"] == candidate_id
    assert data["job_id"] == job_id
    assert data["status"] == "pending"
    assert data["cover_letter"] == (
        "I am interested in this Python Developer position."
    )
    assert data["resume_url"] == "https://example.com/resume.pdf"


def test_candidate_can_apply_without_optional_fields(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-minimal@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-minimal-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
        {},
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["status"] == "pending"
    assert data["cover_letter"] is None
    assert data["resume_url"] is None


def test_application_is_saved_in_database(client, db_session):
    candidate_id, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-database@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-database-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert response.status_code == 201, response.text

    application = db_session.scalar(
        select(JobApplication).where(
            JobApplication.candidate_id == candidate_id,
            JobApplication.job_id == job_id,
        )
    )

    assert application is not None
    assert application.status == "pending"


# --------------------------------------------------
# AUTHENTICATION AND AUTHORIZATION TESTS
# --------------------------------------------------

def test_application_requires_authentication(client, db_session):
    job_id = create_published_job(
        client,
        db_session,
        "application-auth-employer@example.com",
    )

    response = client.post(
        f"{BASE}/applications/{job_id}",
        json={
            "cover_letter": "I am interested in this position.",
        },
    )

    assert response.status_code == 401


def test_employer_cannot_apply_for_job(client, db_session):
    _, employer_token = create_employer_with_profile(
        client,
        "application-employer-denied@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-employer-job@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        employer_token,
    )

    assert response.status_code == 403


def test_candidate_without_profile_cannot_apply(client, db_session):
    _, candidate_token = create_candidate(
        client,
        "application-no-profile@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-no-profile-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Candidate profile not found. Create your profile first."
    )


# --------------------------------------------------
# JOB VALIDATION TESTS
# --------------------------------------------------

def test_candidate_cannot_apply_for_draft_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-draft-candidate@example.com",
    )

    _, employer_token = create_employer_with_profile(
        client,
        "application-draft-employer@example.com",
    )

    job_response = create_job(client, employer_token)

    assert job_response.status_code == 201, job_response.text

    job_id = job_response.json()["id"]

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert response.status_code == 404


def test_candidate_cannot_apply_for_missing_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-missing-job@example.com",
    )

    response = apply_for_job(
        client,
        999999,
        candidate_token,
    )

    assert response.status_code == 404


# --------------------------------------------------
# DUPLICATE APPLICATION TESTS
# --------------------------------------------------

def test_candidate_cannot_apply_twice_for_same_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-duplicate@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-duplicate-employer@example.com",
    )

    first_response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert first_response.status_code == 201, first_response.text

    second_response = apply_for_job(
        client,
        job_id,
        candidate_token,
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == (
        "You have already applied for this job."
    )


def test_candidate_can_apply_for_different_jobs(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-multiple-jobs@example.com",
    )

    first_job_id = create_published_job(
        client,
        db_session,
        "application-first-employer@example.com",
    )

    second_job_id = create_published_job(
        client,
        db_session,
        "application-second-employer@example.com",
    )

    first_response = apply_for_job(
        client,
        first_job_id,
        candidate_token,
    )

    second_response = apply_for_job(
        client,
        second_job_id,
        candidate_token,
    )

    assert first_response.status_code == 201, first_response.text
    assert second_response.status_code == 201, second_response.text


# --------------------------------------------------
# REQUEST VALIDATION TESTS
# --------------------------------------------------

def test_application_rejects_empty_cover_letter(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-empty-letter@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-empty-letter-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
        {"cover_letter": "   "},
    )

    assert response.status_code == 422


def test_application_rejects_invalid_resume_url(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-invalid-url@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-invalid-url-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
        {"resume_url": "not-a-valid-url"},
    )

    assert response.status_code == 422


def test_application_rejects_cover_letter_over_max_length(
    client,
    db_session,
):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "application-long-letter@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "application-long-letter-employer@example.com",
    )

    response = apply_for_job(
        client,
        job_id,
        candidate_token,
        {"cover_letter": "A" * 5001},
    )

    assert response.status_code == 422
