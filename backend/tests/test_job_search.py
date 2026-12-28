
from datetime import date, timedelta

import pytest

from app.models import JobPosting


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


def create_employer_with_profile(client, email):
    response = register_user(
        client,
        email,
        role="employer",
        name="Search Test Employer",
    )

    assert response.status_code == 201, response.text

    token = login_token(client, email)

    profile_response = client.post(
        f"{BASE}/employer/profile",
        json={
            "company_name": "Search Test Technologies",
            "industry": "Information Technology",
            "location": "Kolkata",
        },
        headers=headers(token),
    )

    assert profile_response.status_code == 201, profile_response.text

    return token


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
            "application_deadline": str(
                date.today() + timedelta(days=30)
            ),
        }

    response = client.post(
        f"{BASE}/jobs/",
        json=data,
        headers=headers(token),
    )

    assert response.status_code == 201, response.text
    return response.json()["id"]


def publish_job(client, db_session, token, job_id):
    job = db_session.get(JobPosting, job_id)
    assert job is not None

    job.status = "published"
    db_session.commit()
    db_session.refresh(job)

    return job


def create_published_job(client, db_session, token, data=None):
    job_id = create_job(client, token, data)
    publish_job(client, db_session, token, job_id)
    return job_id


# --------------------------------------------------
# SEARCH TESTS
# --------------------------------------------------

def test_search_jobs_by_title(client, db_session):
    token = create_employer_with_profile(
        client, "search-title@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Python Backend Engineer",
            "description": "Build backend services for our team.",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "Python Backend"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_search_jobs_by_description(client, db_session):
    token = create_employer_with_profile(
        client, "search-description@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Software Engineer",
            "description": (
                "Build distributed microservices using FastAPI."
            ),
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "microservices"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_search_jobs_by_requirements(client, db_session):
    token = create_employer_with_profile(
        client, "search-requirements@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Backend Engineer",
            "description": "Work on our backend platform.",
            "requirements": "Redis and PostgreSQL expertise",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "Redis"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_search_is_case_insensitive(client, db_session):
    token = create_employer_with_profile(
        client, "search-case@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Python Backend Developer",
            "description": "Develop backend applications.",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "PYTHON"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_search_returns_empty_items_when_no_match(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "nonexistent-job-keyword-xyz"},
    )

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


# --------------------------------------------------
# FILTER TESTS
# --------------------------------------------------

def test_filter_jobs_by_location(client, db_session):
    token = create_employer_with_profile(
        client, "filter-location@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Kolkata Developer",
            "description": "Developer role based in Kolkata.",
            "location": "Kolkata, West Bengal",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"location": "Kolkata"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_filter_jobs_by_job_type(client, db_session):
    token = create_employer_with_profile(
        client, "filter-type@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Remote Developer",
            "description": "Work remotely with our team.",
            "job_type": "remote",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"job_type": "remote"},
    )

    assert response.status_code == 200
    assert all(
        job["job_type"] == "remote"
        for job in response.json()["items"]
    )
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )


def test_filter_jobs_by_experience_level(client, db_session):
    token = create_employer_with_profile(
        client, "filter-experience@example.com"
    )

    job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Fresher Developer",
            "description": "Opportunity for fresh graduates.",
            "job_type": "full_time",
            "experience_level": "fresher",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"experience_level": "fresher"},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == job_id
        for job in response.json()["items"]
    )
    assert all(
        job["experience_level"] == "fresher"
        for job in response.json()["items"]
    )


def test_filter_jobs_by_minimum_salary(client, db_session):
    token = create_employer_with_profile(
        client, "filter-min-salary@example.com"
    )

    matching_job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "High Salary Developer",
            "description": "A well-paid developer position.",
            "job_type": "full_time",
            "salary_min": 50000,
            "salary_max": 90000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"salary_min": 60000},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == matching_job_id
        for job in response.json()["items"]
    )


def test_filter_jobs_by_maximum_salary(client, db_session):
    token = create_employer_with_profile(
        client, "filter-max-salary@example.com"
    )

    matching_job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Affordable Developer",
            "description": "Developer position with a salary range.",
            "job_type": "full_time",
            "salary_min": 20000,
            "salary_max": 40000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"salary_max": 45000},
    )

    assert response.status_code == 200
    assert any(
        job["id"] == matching_job_id
        for job in response.json()["items"]
    )


def test_filter_jobs_by_combined_salary_range(client, db_session):
    token = create_employer_with_profile(
        client, "filter-combined-salary@example.com"
    )

    matching_job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Mid Salary Developer",
            "description": "Developer position with competitive pay.",
            "job_type": "full_time",
            "salary_min": 40000,
            "salary_max": 80000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={
            "salary_min": 50000,
            "salary_max": 70000,
        },
    )

    assert response.status_code == 200
    assert any(
        job["id"] == matching_job_id
        for job in response.json()["items"]
    )


def test_combined_job_filters(client, db_session):
    token = create_employer_with_profile(
        client, "filter-combined@example.com"
    )

    matching_job_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Python Remote Developer",
            "description": "Build Python services remotely.",
            "location": "Kolkata",
            "job_type": "remote",
            "experience_level": "fresher",
            "salary_min": 30000,
            "salary_max": 60000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={
            "search": "Python",
            "location": "Kolkata",
            "job_type": "remote",
            "experience_level": "fresher",
            "salary_min": 40000,
            "salary_max": 70000,
        },
    )

    assert response.status_code == 200
    assert any(
        job["id"] == matching_job_id
        for job in response.json()["items"]
    )


# --------------------------------------------------
# SORTING TESTS
# --------------------------------------------------

def test_sort_jobs_by_newest(client, db_session):
    token = create_employer_with_profile(
        client, "sort-newest@example.com"
    )

    first_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "First Developer",
            "description": "First developer job listing.",
            "job_type": "full_time",
        },
    )

    second_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Second Developer",
            "description": "Second developer job listing.",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"sort_by": "newest"},
    )

    assert response.status_code == 200

    ids = [job["id"] for job in response.json()["items"]]

    assert ids.index(second_id) < ids.index(first_id)


def test_sort_jobs_by_oldest(client, db_session):
    token = create_employer_with_profile(
        client, "sort-oldest@example.com"
    )

    first_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "First Oldest Job",
            "description": "First job for oldest sorting.",
            "job_type": "full_time",
        },
    )

    second_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Second Oldest Job",
            "description": "Second job for oldest sorting.",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"sort_by": "oldest"},
    )

    assert response.status_code == 200

    ids = [job["id"] for job in response.json()["items"]]

    assert ids.index(first_id) < ids.index(second_id)


def test_sort_jobs_by_highest_salary(client, db_session):
    token = create_employer_with_profile(
        client, "sort-high-salary@example.com"
    )

    low_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Low Salary Job",
            "description": "Lower salary developer position.",
            "job_type": "full_time",
            "salary_min": 20000,
            "salary_max": 30000,
        },
    )

    high_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "High Salary Job",
            "description": "Higher salary developer position.",
            "job_type": "full_time",
            "salary_min": 80000,
            "salary_max": 120000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"sort_by": "salary_high"},
    )

    assert response.status_code == 200

    ids = [job["id"] for job in response.json()["items"]]

    assert ids.index(high_id) < ids.index(low_id)


def test_sort_jobs_by_lowest_salary(client, db_session):
    token = create_employer_with_profile(
        client, "sort-low-salary@example.com"
    )

    high_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "High Salary Job",
            "description": "Higher salary developer position.",
            "job_type": "full_time",
            "salary_min": 80000,
            "salary_max": 120000,
        },
    )

    low_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Low Salary Job",
            "description": "Lower salary developer position.",
            "job_type": "full_time",
            "salary_min": 20000,
            "salary_max": 30000,
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={"sort_by": "salary_low"},
    )

    assert response.status_code == 200

    ids = [job["id"] for job in response.json()["items"]]

    assert ids.index(low_id) < ids.index(high_id)


# --------------------------------------------------
# PAGINATION TESTS
# --------------------------------------------------

def test_job_search_pagination(client, db_session):
    token = create_employer_with_profile(
        client, "pagination@example.com"
    )

    for index in range(3):
        create_published_job(
            client,
            db_session,
            token,
            {
                "title": f"Pagination Developer {index}",
                "description": (
                    f"Developer job for pagination test number {index}."
                ),
                "job_type": "full_time",
            },
        )

    response = client.get(
        f"{BASE}/jobs/",
        params={
            "page": 1,
            "page_size": 2,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert data["page"] == 1
    assert data["page_size"] == 2
    assert data["total_pages"] == 2
    assert len(data["items"]) == 2


def test_job_search_second_page(client, db_session):
    token = create_employer_with_profile(
        client, "pagination-second@example.com"
    )

    for index in range(3):
        create_published_job(
            client,
            db_session,
            token,
            {
                "title": f"Second Page Developer {index}",
                "description": (
                    f"Developer job for second page test {index}."
                ),
                "job_type": "full_time",
            },
        )

    response = client.get(
        f"{BASE}/jobs/",
        params={
            "page": 2,
            "page_size": 2,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 2
    assert len(data["items"]) == 1


def test_job_search_page_beyond_results(client, db_session):
    token = create_employer_with_profile(
        client, "pagination-empty@example.com"
    )

    create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Only Available Job",
            "description": "A single job for pagination testing.",
            "job_type": "full_time",
        },
    )

    response = client.get(
        f"{BASE}/jobs/",
        params={
            "page": 5,
            "page_size": 10,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"] == []
    assert data["page"] == 5


def test_job_search_rejects_zero_page(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"page": 0},
    )

    assert response.status_code == 422


def test_job_search_rejects_zero_page_size(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"page_size": 0},
    )

    assert response.status_code == 422


def test_job_search_rejects_page_size_above_limit(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"page_size": 101},
    )

    assert response.status_code == 422


# --------------------------------------------------
# VALIDATION TESTS
# --------------------------------------------------

def test_job_search_rejects_negative_minimum_salary(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"salary_min": -1000},
    )

    assert response.status_code == 422


def test_job_search_rejects_negative_maximum_salary(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"salary_max": -1000},
    )

    assert response.status_code == 422


def test_job_search_rejects_invalid_salary_range(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={
            "salary_min": 80000,
            "salary_max": 40000,
        },
    )

    assert response.status_code == 422


def test_job_search_rejects_invalid_sort_option(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"sort_by": "random"},
    )

    assert response.status_code == 422


def test_job_search_rejects_empty_search(client):
    response = client.get(
        f"{BASE}/jobs/",
        params={"search": ""},
    )

    assert response.status_code == 422


# --------------------------------------------------
# PUBLIC VISIBILITY TESTS
# --------------------------------------------------

def test_public_search_excludes_draft_and_closed_jobs(
    client,
    db_session,
):
    token = create_employer_with_profile(
        client, "search-visibility@example.com"
    )

    draft_id = create_job(
        client,
        token,
        {
            "title": "Draft Search Job",
            "description": "This draft must not be publicly visible.",
            "job_type": "full_time",
        },
    )

    closed_id = create_job(
        client,
        token,
        {
            "title": "Closed Search Job",
            "description": "This closed job must not be publicly visible.",
            "job_type": "full_time",
        },
    )

    published_id = create_published_job(
        client,
        db_session,
        token,
        {
            "title": "Published Search Job",
            "description": "This published job should be visible.",
            "job_type": "full_time",
        },
    )

    closed_job = db_session.get(JobPosting, closed_id)
    closed_job.status = "closed"
    db_session.commit()

    response = client.get(
        f"{BASE}/jobs/",
        params={"search": "Search Job"},
    )

    assert response.status_code == 200

    returned_ids = {
        job["id"]
        for job in response.json()["items"]
    }

    assert published_id in returned_ids
    assert draft_id not in returned_ids
    assert closed_id not in returned_ids
