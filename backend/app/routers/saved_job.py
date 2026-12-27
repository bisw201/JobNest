
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.dependencies import require_role
from app.database.session import get_db
from app.models.candidate_profile import CandidateProfile
from app.models.job_posting import JobPosting
from app.models.saved_job import SavedJob
from app.models.users import User
from app.schemas.saved_job import SavedJobResponse


router = APIRouter(
    prefix="/saved-jobs",
    tags=["Saved Jobs"],
)


@router.post(
    "/{job_id}",
    response_model=SavedJobResponse,
    status_code=status.HTTP_201_CREATED,
)
def save_job(
    job_id: int,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    # Check whether the candidate profile exists.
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

    # Check whether the job exists and is published.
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

    # Prevent duplicate saved jobs.
    existing_saved_job = db.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == candidate.user_id,
            SavedJob.job_id == job_id,
        )
    )

    if existing_saved_job is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already saved this job.",
        )

    try:
        saved_job = SavedJob(
            candidate_id=candidate.user_id,
            job_id=job_id,
        )

        db.add(saved_job)
        db.commit()
        db.refresh(saved_job)

        return saved_job

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already saved this job.",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while saving job.",
        )


@router.get(
    "/",
    response_model=list[SavedJobResponse],
    status_code=status.HTTP_200_OK,
)
def get_saved_jobs(
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    saved_jobs = db.scalars(
        select(SavedJob)
        .where(SavedJob.candidate_id == current_user.id)
        .order_by(SavedJob.saved_at.desc())
    ).all()

    return saved_jobs


@router.delete(
    "/{job_id}",
    response_model=SavedJobResponse,
    status_code=status.HTTP_200_OK,
)
def remove_saved_job(
    job_id: int,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    saved_job = db.scalar(
        select(SavedJob).where(
            SavedJob.candidate_id == current_user.id,
            SavedJob.job_id == job_id,
        )
    )

    if saved_job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Saved job not found.",
        )

    try:
        db.delete(saved_job)
        db.commit()

        return saved_job

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while removing saved job.",
        )
