from sqlalchemy import select

from app.models.users import User
from app.routers.users import password_hash
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings


def test_user_registration(client, db_session):
    response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Test Candidate",
            "email": "pytest_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["name"] == "Test Candidate"
    assert response_data["email"] == "pytest_candidate@example.com"
    assert response_data["role"] == "candidate"

    # Verifying that the user was saved in the test database
    user = db_session.scalar(
        select(User).where(
            User.email == "pytest_candidate@example.com"
        )
    )

    assert user is not None

    # Verifying that the password is hashed
    assert user.password_hash != "TestPassword@123"
    assert password_hash.verify(
        "TestPassword@123",
        user.password_hash
    )


def test_duplicate_email_registration(client):
    user_data = {
        "name": "Duplicate Candidate",
        "email": "duplicate@example.com",
        "password": "TestPassword@123",
        "role": "candidate"
    }

    first_response = client.post(
        "/api/v1/users/register",
        json=user_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/users/register",
        json=user_data
    )

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "User email already exists"


def test_user_login_success(client):

    registration_data = {
        "name": "Login Candidate",
        "email": "login_candidate@example.com",
        "password": "TestPassword@123",
        "role": "candidate"
    }

    resgister_response = client.post(
        "/api/v1/users/register",
        json=registration_data
    )

    assert resgister_response.status_code == 201

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "login_candidate@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    response_data = login_response.json()

    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"
    assert len(response_data["access_token"]) > 0


def test_user_login_wrong_password(client):
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Wrong Password User",
            "email": "wrongpass@example.com",
            "password": "CorrectPassword@123",
            "role": "candidate"
        }
    )

    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "wrongpass@example.com",
            "password": "IncorrectPassword@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_user_login_nonexistent_user(client):
    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "unknown@example.com",
            "password": "SomePassword@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_inactive_user_login(client, db_session):
    from sqlalchemy import select 
    from app.models.users import User

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Inactive Candidate",
            "email": "inactive@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    user = db_session.scalar(
        select(User).where(User.email == "inactive@example.com")
    )

    assert user is not None

    user.is_active = False
    db_session.commit()

    response = client.post(
        "/api/v1/users/login",

        json={
            "email": "inactive@example.com",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Your account is inactive"


def test_get_my_profile(client):

    resgistration_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "JWT Candidate",
            "email": "jwt_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate" 
        }
    )

    assert resgistration_response.status_code == 201

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "jwt_candidate@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization" : f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "jwt_candidate@example.com"
    assert response.json()["role"] == "candidate"


def test_get_my_profile_without_token(client):
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401

def test_get_my_profile_with_invalid_token(client):
    response = client.get(
        "/api/v1/users/me",
        headers = {
            "Authorization": "Bearer invalid.token.value"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_get_my_profile_with_expired_token(client):
    expired_payload = {
        "sub" : "1",
        "exp" : datetime.now(timezone.utc) - timedelta(minutes=5)
    }

    expired_token = jwt.encode(
        expired_payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    response = client.get(
        "/api/v1/users/me",
        headers={
            "Authorization" : f"Bearer {expired_token}"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"

def test_candidate_cannot_access_admin_dashboard(client):
    client.post(
        "/api/v1/users/register",
        json={
            "name": "RBAC Candidate",
            "email": "rbac_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "rbac_candidate@example.com",
            "password": "TestPassword@123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You don't have permission to access this resource"
    )

def test_employer_cannot_access_admin_dashboard(client):
    # Register an employer
    client.post(
        "/api/v1/users/register",
        json={
            "name": "RBAC Employer",
            "email": "rbac_employer@example.com",
            "password": "TestPassword@123",
            "role": "employer"
        }
    )

    # Login
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "rbac_employer@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Attempt to access admin dashboard
    response = client.get(
        "/api/v1/users/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You don't have permission to access this resource"
    )

def test_candidate_cannot_access_employer_dashboard(client):
    # Register a candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Employer Access Test",
            "email": "employer_access_test@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    # Login
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "employer_access_test@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Attempt to access employer dashboard
    response = client.get(
        "/api/v1/users/employer/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You don't have permission to access this resource"
    )

def test_employer_can_access_employer_dashboard(client):
    # Register an employer
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Authorized Employer",
            "email": "authorized_employer@example.com",
            "password": "TestPassword@123",
            "role": "employer"
        }
    )

    # Login
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "authorized_employer@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Access employer dashboard
    response = client.get(
        "/api/v1/users/employer/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "employer"
    assert response.json()["message"] == "Welcome to the Employer Dashboard"


def test_admin_can_access_admin_dashboard(client, db_session):
    from sqlalchemy import select 
    from app.models.users import User

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Admin Test User",
            "email": "admin_test@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    user = db_session.scalar(
        select(User).where(User.email == "admin_test@example.com")
    )

    assert user is not None

    user.role = "admin"
    db_session.commit()

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "admin_test@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"
    assert response.json()["message"] == "Welcome to the Admin Dashboard"



def test_admin_can_access_employer_dashboard(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register a candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Admin Employer Test",
            "email": "admin_employer@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    # Promote candidate to admin
    user = db_session.scalar(
        select(User).where(User.email == "admin_employer@example.com")
    )

    assert user is not None

    user.role = "admin"
    db_session.commit()

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "admin_employer@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Access employer dashboard
    response = client.get(
        "/api/v1/users/employer/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"
    assert response.json()["message"] == "Welcome to the Employer Dashboard"


def test_admin_can_change_user_role(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Role Admin",
            "email": "role_admin@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    admin_user = db_session.scalar(
            select(User).where(User.email == "role_admin@example.com")
        )

    assert admin_user is not None

    admin_user.role = "admin"
    db_session.commit()

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Role Candidate",
            "email": "role_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    candidate = db_session.scalar(
        select(User).where(User.email == "role_candidate@example.com")
    )

    assert candidate is not None

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "role_admin@example.com",
            "password": "TestPassword@123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/change-role/{candidate.id}",
        headers = {"Authorization": f"Bearer {token}"},
        json={"role": "employer"}
    )

    assert response.status_code == 200
    assert response.json()["role"] == "employer"

def test_candidtate_cannot_change_user_role(client, db_session):
    from sqlalchemy import select 
    from app.models.users import User

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Unauthorized Candidate",
            "email": "unauthorized_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Target Candidate",
            "email": "target_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    targeted_user = db_session.scalar(
        select(User).where(User.email == "target_candidate@example.com")
    )  

    assert targeted_user is not None

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "unauthorized_candidate@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/change-role/{targeted_user.id}",
        headers = {"Authorization": f"Bearer {token}"},
        json={"role" :"employer"}
    )

    assert response.status_code == 403


def test_employer_cannot_change_user_role(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    client.post(
        "/api/v1/users/register",
        json={
            "name": "Unauthorized Employer",
            "email": "unauthorized_employer@example.com",
            "password": "TestPassword@123",
            "role": "employer"
        }
    )


    client.post(
        "/api/v1/users/register",
        json={
            "name": "Target Candidate",
            "email": "target_role_candidate@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    targeted_user = db_session.scalar(
        select(User).where(User.email == "target_role_candidate@example.com")
    )

    assert targeted_user is not None

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email" : "unauthorized_employer@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/change-role/{targeted_user.id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"role":"employer"}
    )

    assert response.status_code == 403



def test_admin_cannot_assign_admin_role(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register a candidate who will become an admin
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Role Validation Admin",
            "email": "role_validation_admin@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    admin_user = db_session.scalar(
        select(User).where(
            User.email == "role_validation_admin@example.com"
        )
    )

    assert admin_user is not None

    admin_user.role = "admin"
    db_session.commit()

    # Register a target candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Role Validation Target",
            "email": "role_validation_target@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    target_user = db_session.scalar(
        select(User).where(
            User.email == "role_validation_target@example.com"
        )
    )

    assert target_user is not None

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "role_validation_admin@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Attempt to assign admin role
    response = client.patch(
        f"/api/v1/users/change-role/{target_user.id}",
        headers={"Authorization": f"Bearer {token}"},
        json={"role": "admin"}
    )

    assert response.status_code == 422


def test_admin_change_role_user_not_found(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register an admin account
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Not Found Admin",
            "email": "notfound_admin@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    admin = db_session.scalar(
        select(User).where(
            User.email == "notfound_admin@example.com"
        )
    )

    assert admin is not None

    admin.role = "admin"
    db_session.commit()

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "notfound_admin@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Try to change a nonexistent user's role
    response = client.patch(
        "/api/v1/users/change-role/999999",
        headers={"Authorization": f"Bearer {token}"},
        json={"role": "employer"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"



def test_get_all_users(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register first user
    client.post(
        "/api/v1/users/register",
        json={
            "name": "First Test User",
            "email": "first_test@example.com",
            "password": "TestPassword@123",
            "role": "candidate"
        }
    )

    # Register second user
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Second Test User",
            "email": "second_test@example.com",
            "password": "TestPassword@123",
            "role": "employer"
        }
    )

    # Promote first user to admin
    admin = db_session.scalar(
        select(User).where(User.email == "first_test@example.com")
    )

    assert admin is not None

    admin.role = "admin"
    db_session.commit()

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "first_test@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Fetch all users using admin token
    response = client.get(
        "/api/v1/users/get-users",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 201

    users = response.json()

    assert len(users) >= 2

    assert any(
        user["email"] == "first_test@example.com"
        for user in users
    )

    assert any(
        user["email"] == "second_test@example.com"
        for user in users
    )



def test_get_user_by_id(client):
    # Register a user
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Test User",
            "email": "getuser@example.com",
            "password": "password123",
        },
    )
    assert register_response.status_code == 201
    user_id = register_response.json()["id"]

    # Authenticate as the owner
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "getuser@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.get(
        f"/api/v1/users/get-user-by-id/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "getuser@example.com"
    assert response.json()["id"] == user_id


def test_get_user_by_id_not_found(client):
    # A valid authenticated user is required before checking the missing ID.
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Not Found Requester",
            "email": "notfound_requester@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "notfound_requester@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/get-user-by-id/999999",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User Details Not Found"


def test_update_user(client):
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Original Name",
            "email": "updateuser@example.com",
            "password": "password123",
        },
    )
    assert register_response.status_code == 201
    user_id = register_response.json()["id"]

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "updateuser@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/Update/{user_id}",
        json={"name": "Updated Name"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["email"] == "updateuser@example.com"


def test_update_user_not_found(client):
    # Authenticate first, otherwise the endpoint returns 401 before checking the ID.
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Update Not Found Requester",
            "email": "update_notfound@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "update_notfound@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.patch(
        "/api/v1/users/Update/999999",
        json={"name": "New Name"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_delete_user(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    registration_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Delete Test User",
            "email": "delete_test@example.com",
            "password": "TestPassword@123",
            "role": "candidate",
        },
    )
    assert registration_response.status_code == 201
    user_id = registration_response.json()["id"]

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "delete_test@example.com",
            "password": "TestPassword@123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.delete(
        f"/api/v1/users/delete/{user_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    deleted_user = db_session.scalar(
        select(User).where(User.id == user_id)
    )
    assert deleted_user is None


def test_delete_user_not_found(client):
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Delete Not Found Requester",
            "email": "delete_notfound@example.com",
            "password": "password123",
        },
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "delete_notfound@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    response = client.delete(
        "/api/v1/users/delete/999999",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "user not found"



def test_get_user_by_id_without_token(client):
    response = client.get(
        "/api/v1/users/get-user-by-id/1"
    )

    assert response.status_code == 401


def test_candidate_cannot_get_another_users_details(client):
    # Register two candidates
    client.post(
        "/api/v1/users/register",
        json={
            "name": "First Candidate",
            "email": "first_candidate_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Second Candidate",
            "email": "second_candidate_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as the first candidate
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "first_candidate_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    # Try accessing the second candidate's details
    response = client.get(
        f"/api/v1/users/get-user-by-id/{target_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_can_get_another_users_details(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register an admin candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Details Admin",
            "email": "details_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    # Promote the account to admin
    admin = db_session.scalar(
        select(User).where(
            User.email == "details_admin_auth@example.com"
        )
    )

    assert admin is not None
    admin.role = "admin"
    db_session.commit()

    # Register another user
    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Details Target",
            "email": "details_target_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "details_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        f"/api/v1/users/get-user-by-id/{target_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "details_target_auth@example.com"



def test_update_user_without_token(client):
    response = client.patch(
        "/api/v1/users/Update/1",
        json={"name": "Unauthorized Update"},
    )

    assert response.status_code == 401


def test_candidate_cannot_update_another_users_details(client):
    # Register two candidates
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Update Requester",
            "email": "update_requester_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Update Target",
            "email": "update_target_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as the first candidate
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "update_requester_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/Update/{target_id}",
        json={"name": "Unauthorized Name Change"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_can_update_another_users_details(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register admin candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Update Admin",
            "email": "update_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    admin = db_session.scalar(
        select(User).where(
            User.email == "update_admin_auth@example.com"
        )
    )

    assert admin is not None
    admin.role = "admin"
    db_session.commit()

    # Register target user
    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Original Target Name",
            "email": "update_target_admin@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "update_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.patch(
        f"/api/v1/users/Update/{target_id}",
        json={"name": "Updated By Admin"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated By Admin"



def test_delete_user_without_token(client):
    response = client.delete(
        "/api/v1/users/delete/1"
    )

    assert response.status_code == 401


def test_candidate_cannot_delete_another_users_account(client):
    # Register two candidates
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Delete Requester",
            "email": "delete_requester_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Delete Target",
            "email": "delete_target_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as the first candidate
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "delete_requester_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.delete(
        f"/api/v1/users/delete/{target_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_admin_can_delete_another_users_account(client, db_session):
    from sqlalchemy import select
    from app.models.users import User

    # Register admin candidate
    client.post(
        "/api/v1/users/register",
        json={
            "name": "Delete Admin",
            "email": "delete_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    admin = db_session.scalar(
        select(User).where(
            User.email == "delete_admin_auth@example.com"
        )
    )

    assert admin is not None
    admin.role = "admin"
    db_session.commit()

    # Register target user
    target_response = client.post(
        "/api/v1/users/register",
        json={
            "name": "Admin Delete Target",
            "email": "admin_delete_target@example.com",
            "password": "TestPassword@123",
        },
    )

    target_id = target_response.json()["id"]

    # Login as admin
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "delete_admin_auth@example.com",
            "password": "TestPassword@123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.delete(
        f"/api/v1/users/delete/{target_id}",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    # Verify that the target account was deleted
    deleted_user = db_session.scalar(
        select(User).where(User.id == target_id)
    )

    assert deleted_user is None
