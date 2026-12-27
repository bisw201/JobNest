
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import require_role
from app.database.session import get_db
from app.models.users import User
from app.models.job_posting import JobPosting
from app.schemas.users import UserResponse
from app.schemas.job_posting import JobPostingResponse, AdminJobStatusUpdate


router = APIRouter(
    prefix="/admin",
    tags=["Admin Management"],
)


# --------------------------------------------------
# USER MANAGEMENT
# --------------------------------------------------

@router.get(
    "/users",
    response_model=list[UserResponse],
)
def get_all_users(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    try:
        users = db.scalars(
            select(User).order_by(User.id)
        ).all()

        return users

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while fetching users.",
        )


@router.get(
    "/users/{user_id}",
    response_model=UserResponse,
)
def get_user_details(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    return user


@router.patch(
    "/users/{user_id}/activate",
    response_model=UserResponse,
)
def activate_user(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    try:
        user.is_active = True

        db.commit()
        db.refresh(user)

        return user

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while activating user.",
        )


@router.patch(
    "/users/{user_id}/deactivate",
    response_model=UserResponse,
)
def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot deactivate your own account.",
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    try:
        user.is_active = False

        db.commit()
        db.refresh(user)

        return user

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while deactivating user.",
        )


# --------------------------------------------------
# JOB MANAGEMENT
# --------------------------------------------------

@router.get(
    "/jobs",
    response_model=list[JobPostingResponse],
)
def get_all_jobs(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    try:
        jobs = db.scalars(
            select(JobPosting).order_by(JobPosting.created_at.desc())
        ).all()

        return jobs

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while fetching job postings.",
        )


@router.delete(
    "/jobs/{job_id}",
    response_model=JobPostingResponse,
)
def delete_job(
    job_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    job = db.get(JobPosting, job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job posting not found.",
        )

    deleted_job = JobPostingResponse.model_validate(job)

    try:
        db.delete(job)
        db.commit()

        return deleted_job

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while deleting job posting.",
        )



@router.patch(
    "/jobs/{job_id}/status",
    response_model=JobPostingResponse,
)
def moderate_job(
    job_id: int,
    status_data: AdminJobStatusUpdate,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    job = db.get(JobPosting, job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    new_status = status_data.status
    current_status = job.status

    # Repeating the current status is safe and idempotent.
    if current_status == new_status:
        return job

    allowed_transitions = {
        "draft": {"published"},
        "published": {"closed"},
        "closed": {"published"},
    }

    if new_status not in allowed_transitions.get(current_status, set()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot change job status from '{current_status}' to '{new_status}'.",
        )

    try:
        job.status = new_status
        db.commit()
        db.refresh(job)

        return job

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while moderating job.",
        )
