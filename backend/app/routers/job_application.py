
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import require_role
from app.database.session import get_db
from app.models.candidate_profile import CandidateProfile
from app.models.job_application import JobApplication
from app.models.job_posting import JobPosting
from app.models.notification import Notification
from app.models.users import User
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationResponse,
    JobApplicationStatusUpdate,
)

router = APIRouter(
    prefix="/applications",
    tags=["Job Applications"],
)


@router.post(
    "/{job_id}",
    response_model=JobApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def apply_for_job(
    job_id: int,
    application_data: JobApplicationCreate,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    candidate = db.scalar(
        select(CandidateProfile).where(
            CandidateProfile.user_id == current_user.id
        )
    )

    if candidate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found. Create your profile first.",
        )

    job = db.scalar(
        select(JobPosting).where(
            JobPosting.id == job_id,
            JobPosting.status == "published",
        )
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Published job not found.",
        )

    existing_application = db.scalar(
        select(JobApplication).where(
            JobApplication.candidate_id == candidate.user_id,
            JobApplication.job_id == job_id,
        )
    )

    if existing_application is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied for this job.",
        )

    try:
        application = JobApplication(
            candidate_id=candidate.user_id,
            job_id=job_id,
            **application_data.model_dump(mode="json"),
        )

        db.add(application)
        db.flush()

        notification = Notification(
            user_id=job.employer_id,
            title="New job application",
            message=(
                f"{current_user.name} has applied for your job "
                f"'{job.title}'."
            ),
            notification_type="application_submitted",
        )

        db.add(notification)

        db.commit()
        db.refresh(application)

        return application

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already applied for this job.",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while submitting application.",
        )


@router.patch(
    "/{application_id}/status",
    response_model=JobApplicationResponse,
    status_code=status.HTTP_200_OK,
)
def update_application_status(
    application_id: int,
    status_data: JobApplicationStatusUpdate,
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    # Find the application and its associated job.
    application = db.scalar(
        select(JobApplication)
        .join(
            JobPosting,
            JobApplication.job_id == JobPosting.id,
        )
        .where(
            JobApplication.id == application_id,
            JobPosting.employer_id == current_user.id,
        )
    )

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job application not found.",
        )

    new_status = status_data.status
    old_status = application.status

    # Avoid generating duplicate notifications for unchanged status.
    if old_status == new_status:
        return application

    job = db.get(JobPosting, application.job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    try:
        application.status = new_status

        notification_messages = {
            "pending": (
                f"Your application for '{job.title}' "
                "has been marked as pending."
            ),
            "reviewing": (
                f"Your application for '{job.title}' "
                "is now under review."
            ),
            "shortlisted": (
                f"Congratulations! You have been shortlisted "
                f"for '{job.title}'."
            ),
            "rejected": (
                f"Your application for '{job.title}' "
                "was not selected."
            ),
            "accepted": (
                f"Congratulations! Your application for "
                f"'{job.title}' has been accepted."
            ),
        }

        notification_titles = {
            "pending": "Application status updated",
            "reviewing": "Application under review",
            "shortlisted": "You've been shortlisted!",
            "rejected": "Application status updated",
            "accepted": "Congratulations!",
        }

        notification = Notification(
            user_id=application.candidate_id,
            title=notification_titles[new_status],
            message=notification_messages[new_status],
            notification_type="application_status_changed",
        )

        db.add(notification)

        # Commit the application update and notification together.
        db.commit()
        db.refresh(application)

        return application

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while updating application status.",
        )
