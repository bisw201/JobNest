
from datetime import date, timedelta

from sqlalchemy import select

from app.models import CandidateProfile, JobPosting, SavedJob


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

    candidate = CandidateProfile(user_id=user_id)

    db_session.add(candidate)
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
        "application_deadline": str(
            date.today() + timedelta(days=30)
        ),
    }

    return client.post(
        f"{BASE}/jobs/",
        json=data,
        headers=headers(token),
    )


def create_published_job(client, db_session, email):
    _, employer_token = create_employer_with_profile(
        client,
        email,
    )

    response = create_job(client, employer_token)

    assert response.status_code == 201, response.text

    job_id = response.json()["id"]

    job = db_session.scalar(
        select(JobPosting).where(JobPosting.id == job_id)
    )

    assert job is not None

    job.status = "published"
    db_session.commit()

    return job_id


def save_job(client, job_id, token):
    return client.post(
        f"{BASE}/saved-jobs/{job_id}",
        headers=headers(token),
    )


# --------------------------------------------------
# SAVE JOB
# --------------------------------------------------

def test_candidate_can_save_published_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-success@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-success-employer@example.com",
    )

    response = save_job(client, job_id, candidate_token)

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["candidate_id"] is not None
    assert data["job_id"] == job_id
    assert data["id"] is not None
    assert data["saved_at"] is not None


def test_saved_job_is_stored_in_database(client, db_session):
    candidate_id, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-database@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-database-employer@example.com",
    )

    response = save_job(client, job_id, candidate_token)

    assert response.status_code == 201, response.text

    saved_job = db_session.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == candidate_id,
            SavedJob.job_id == job_id,
        )
    )

    assert saved_job is not None
    assert saved_job.job_id == job_id


def test_candidate_can_save_multiple_jobs(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-multiple@example.com",
    )

    first_job_id = create_published_job(
        client,
        db_session,
        "saved-first-employer@example.com",
    )

    second_job_id = create_published_job(
        client,
        db_session,
        "saved-second-employer@example.com",
    )

    first_response = save_job(
        client,
        first_job_id,
        candidate_token,
    )

    second_response = save_job(
        client,
        second_job_id,
        candidate_token,
    )

    assert first_response.status_code == 201, first_response.text
    assert second_response.status_code == 201, second_response.text


# --------------------------------------------------
# GET SAVED JOBS
# --------------------------------------------------

def test_candidate_can_get_saved_jobs(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-get@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-get-employer@example.com",
    )

    save_response = save_job(
        client,
        job_id,
        candidate_token,
    )

    assert save_response.status_code == 201, save_response.text

    response = client.get(
        f"{BASE}/saved-jobs/",
        headers=headers(candidate_token),
    )

    assert response.status_code == 200, response.text

    data = response.json()

    assert len(data) == 1
    assert data[0]["job_id"] == job_id


def test_candidate_gets_empty_list_when_no_saved_jobs(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-empty@example.com",
    )

    response = client.get(
        f"{BASE}/saved-jobs/",
        headers=headers(candidate_token),
    )

    assert response.status_code == 200
    assert response.json() == []


def test_candidate_can_only_see_own_saved_jobs(client, db_session):
    _, first_candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-owner@example.com",
    )

    _, second_candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-other@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-owner-employer@example.com",
    )

    save_response = save_job(
        client,
        job_id,
        first_candidate_token,
    )

    assert save_response.status_code == 201, save_response.text

    response = client.get(
        f"{BASE}/saved-jobs/",
        headers=headers(second_candidate_token),
    )

    assert response.status_code == 200
    assert response.json() == []


# --------------------------------------------------
# AUTHENTICATION AND AUTHORIZATION
# --------------------------------------------------

def test_saving_job_requires_authentication(client, db_session):
    job_id = create_published_job(
        client,
        db_session,
        "saved-auth-employer@example.com",
    )

    response = client.post(
        f"{BASE}/saved-jobs/{job_id}",
    )

    assert response.status_code == 401


def test_employer_cannot_save_job(client, db_session):
    _, employer_token = create_employer_with_profile(
        client,
        "saved-employer-denied@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-employer-job@example.com",
    )

    response = save_job(
        client,
        job_id,
        employer_token,
    )

    assert response.status_code == 403


def test_candidate_without_profile_cannot_save_job(client, db_session):
    _, candidate_token = create_candidate(
        client,
        "saved-no-profile@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-no-profile-employer@example.com",
    )

    response = save_job(
        client,
        job_id,
        candidate_token,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == (
        "Candidate profile not found. Create your profile first."
    )


def test_employer_cannot_get_saved_jobs(client):
    _, employer_token = create_employer(
        client,
        "saved-get-employer@example.com",
    )

    response = client.get(
        f"{BASE}/saved-jobs/",
        headers=headers(employer_token),
    )

    assert response.status_code == 403


# --------------------------------------------------
# VALIDATION AND DUPLICATE PREVENTION
# --------------------------------------------------

def test_candidate_cannot_save_same_job_twice(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-duplicate@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-duplicate-employer@example.com",
    )

    first_response = save_job(
        client,
        job_id,
        candidate_token,
    )

    second_response = save_job(
        client,
        job_id,
        candidate_token,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert second_response.json()["detail"] == (
        "You have already saved this job."
    )


def test_candidate_cannot_save_draft_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-draft@example.com",
    )

    _, employer_token = create_employer_with_profile(
        client,
        "saved-draft-employer@example.com",
    )

    response = create_job(client, employer_token)

    assert response.status_code == 201, response.text

    job_id = response.json()["id"]

    save_response = save_job(
        client,
        job_id,
        candidate_token,
    )

    assert save_response.status_code == 404
    assert save_response.json()["detail"] == "Published job not found."


def test_candidate_cannot_save_missing_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-missing@example.com",
    )

    response = save_job(
        client,
        999999,
        candidate_token,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Published job not found."


# --------------------------------------------------
# REMOVE SAVED JOB
# --------------------------------------------------

def test_candidate_can_remove_saved_job(client, db_session):
    candidate_id, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-remove@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-remove-employer@example.com",
    )

    save_response = save_job(
        client,
        job_id,
        candidate_token,
    )

    assert save_response.status_code == 201, save_response.text

    response = client.delete(
        f"{BASE}/saved-jobs/{job_id}",
        headers=headers(candidate_token),
    )

    assert response.status_code == 200, response.text
    assert response.json()["job_id"] == job_id

    saved_job = db_session.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == candidate_id,
            SavedJob.job_id == job_id,
        )
    )

    assert saved_job is None


def test_candidate_cannot_remove_unsaved_job(client, db_session):
    _, candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-remove-missing@example.com",
    )

    response = client.delete(
        f"{BASE}/saved-jobs/999999",
        headers=headers(candidate_token),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Saved job not found."


def test_candidate_cannot_remove_another_candidates_saved_job(
    client,
    db_session,
):
    _, first_candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-remove-owner@example.com",
    )

    _, second_candidate_token = create_candidate_with_profile(
        client,
        db_session,
        "saved-remove-other@example.com",
    )

    job_id = create_published_job(
        client,
        db_session,
        "saved-remove-owner-employer@example.com",
    )

    save_response = save_job(
        client,
        job_id,
        first_candidate_token,
    )

    assert save_response.status_code == 201, save_response.text

    response = client.delete(
        f"{BASE}/saved-jobs/{job_id}",
        headers=headers(second_candidate_token),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Saved job not found."
