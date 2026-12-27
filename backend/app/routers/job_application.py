from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import require_role
from app.database.session import get_db
from app.models.candidate_profile import CandidateProfile
from app.models.job_application import JobApplication
from app.models.job_posting import JobPosting
from app.models.users import User
from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationResponse,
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
    # Check whether the candidate has a profile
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

    # Check whether the job exists and is published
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

    # Check whether the candidate has already applied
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
