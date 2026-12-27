
from datetime import date, timedelta

from sqlalchemy import select

from app.models import EmployerProfile, JobPosting, User
from app.models.candidate_profile import CandidateProfile
from app.models.job_application import JobApplication
from app.models.notification import Notification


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


def create_candidate(client, db_session, email):
    response = register_user(client, email)

    assert response.status_code == 201, response.text

    candidate_id = response.json()["id"]
    token = login_token(client, email)

    profile = CandidateProfile(user_id=candidate_id)
    db_session.add(profile)
    db_session.commit()

    return candidate_id, token


def create_employer(client, email):
    response = register_user(
        client,
        email,
        role="employer",
        name="Test Employer",
    )

    assert response.status_code == 201, response.text

    employer_id = response.json()["id"]
    token = login_token(client, email)

    profile_response = client.post(
        f"{BASE}/employer/profile",
        json={
            "company_name": "Test Technologies",
            "industry": "Information Technology",
            "location": "Kolkata",
        },
        headers=headers(token),
    )

    assert profile_response.status_code == 201, profile_response.text

    return employer_id, token


def create_published_job(client, db_session, employer_token):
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

    job_id = response.json()["id"]

    job = db_session.get(JobPosting, job_id)
    assert job is not None

    job.status = "published"
    db_session.commit()

    return job_id


def create_application(
    client,
    db_session,
    candidate_token,
    employer_token,
):
    job_id = create_published_job(
        client,
        db_session,
        employer_token,
    )

    response = client.post(
        f"{BASE}/applications/{job_id}",
        json={
            "cover_letter": "I am interested in this position.",
            "resume_url": "https://example.com/resume.pdf",
        },
        headers=headers(candidate_token),
    )

    assert response.status_code == 201, response.text

    return response.json()["id"]


def update_status(client, application_id, token, new_status):
    return client.patch(
        f"{BASE}/applications/{application_id}/status",
        json={"status": new_status},
        headers=headers(token),
    )


# --------------------------------------------------
# SUCCESSFUL STATUS UPDATE
# --------------------------------------------------

def test_employer_can_update_application_status(
    client, db_session
):
    candidate_id, candidate_token = create_candidate(
        client,
        db_session,
        "status-success-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-success-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "shortlisted",
    )

    assert response.status_code == 200, response.text
    assert response.json()["status"] == "shortlisted"

    notification = db_session.scalar(
        select(Notification).where(
            Notification.user_id == candidate_id,
            Notification.notification_type
            == "application_status_changed",
        )
    )

    assert notification is not None
    assert notification.title == "You've been shortlisted!"
    assert "shortlisted" in notification.message.lower()
    assert notification.is_read is False


# --------------------------------------------------
# STATUS UPDATE NOTIFICATIONS
# --------------------------------------------------

def test_candidate_receives_reviewing_notification(
    client, db_session
):
    candidate_id, candidate_token = create_candidate(
        client,
        db_session,
        "status-reviewing-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-reviewing-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "reviewing",
    )

    assert response.status_code == 200

    notification = db_session.scalar(
        select(Notification).where(
            Notification.user_id == candidate_id,
            Notification.notification_type
            == "application_status_changed",
        )
    )

    assert notification is not None
    assert notification.title == "Application under review"


def test_candidate_receives_rejected_notification(
    client, db_session
):
    candidate_id, candidate_token = create_candidate(
        client,
        db_session,
        "status-rejected-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-rejected-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "rejected",
    )

    assert response.status_code == 200

    notification = db_session.scalar(
        select(Notification).where(
            Notification.user_id == candidate_id,
            Notification.notification_type
            == "application_status_changed",
        )
    )

    assert notification is not None
    assert notification.title == "Application status updated"


def test_candidate_receives_accepted_notification(
    client, db_session
):
    candidate_id, candidate_token = create_candidate(
        client,
        db_session,
        "status-accepted-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-accepted-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "accepted",
    )

    assert response.status_code == 200

    notification = db_session.scalar(
        select(Notification).where(
            Notification.user_id == candidate_id,
            Notification.notification_type
            == "application_status_changed",
        )
    )

    assert notification is not None
    assert notification.title == "Congratulations!"


# --------------------------------------------------
# AUTHENTICATION AND AUTHORIZATION
# --------------------------------------------------

def test_candidate_cannot_update_application_status(
    client, db_session
):
    _, candidate_token = create_candidate(
        client,
        db_session,
        "status-candidate-denied@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-candidate-denied-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        candidate_token,
        "shortlisted",
    )

    assert response.status_code == 403


def test_another_employer_cannot_update_application(
    client, db_session
):
    _, candidate_token = create_candidate(
        client,
        db_session,
        "status-other-employer-candidate@example.com",
    )

    _, owner_token = create_employer(
        client,
        "status-owner-employer@example.com",
    )

    _, another_employer_token = create_employer(
        client,
        "status-another-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        owner_token,
    )

    response = update_status(
        client,
        application_id,
        another_employer_token,
        "shortlisted",
    )

    assert response.status_code == 404

    application = db_session.get(
        JobApplication,
        application_id,
    )

    assert application.status == "pending"


def test_status_update_requires_authentication(
    client, db_session
):
    _, candidate_token = create_candidate(
        client,
        db_session,
        "status-auth-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-auth-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = client.patch(
        f"{BASE}/applications/{application_id}/status",
        json={"status": "shortlisted"},
    )

    assert response.status_code == 401


# --------------------------------------------------
# VALIDATION AND EDGE CASES
# --------------------------------------------------

def test_invalid_application_status_is_rejected(
    client, db_session
):
    _, candidate_token = create_candidate(
        client,
        db_session,
        "status-invalid-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-invalid-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "invalid_status",
    )

    assert response.status_code == 422


def test_updating_to_same_status_does_not_create_notification(
    client, db_session
):
    candidate_id, candidate_token = create_candidate(
        client,
        db_session,
        "status-same-candidate@example.com",
    )

    _, employer_token = create_employer(
        client,
        "status-same-employer@example.com",
    )

    application_id = create_application(
        client,
        db_session,
        candidate_token,
        employer_token,
    )

    response = update_status(
        client,
        application_id,
        employer_token,
        "pending",
    )

    assert response.status_code == 200

    notifications = db_session.scalars(
        select(Notification).where(
            Notification.user_id == candidate_id,
            Notification.notification_type
            == "application_status_changed",
        )
    ).all()

    assert len(notifications) == 0


def test_status_update_for_missing_application(
    client, db_session
):
    _, employer_token = create_employer(
        client,
        "status-missing-employer@example.com",
    )

    response = update_status(
        client,
        999999,
        employer_token,
        "shortlisted",
    )

    assert response.status_code == 404
