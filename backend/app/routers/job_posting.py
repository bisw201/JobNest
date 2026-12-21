from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import EmployerProfile, JobPosting
from app.models.users import User
from app.schemas.job_posting import (
    JobPostingCreate,
    JobPostingResponse,
    JobPostingUpdate,
)
from app.core.dependencies import require_role


router = APIRouter(
    prefix="/jobs",
    tags=["Job Postings"]
)


# CREATE JOB POSTING (EMPLOYER ONLY)
@router.post(
    "/",
    response_model=JobPostingResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job_posting(
    job_data: JobPostingCreate,
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    try: 
        employer_profile = db.get(
            EmployerProfile,
            current_user.id,
        )

        if employer_profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer profile not found."
            )

        new_job = JobPosting(
            employer_id = employer_profile.user_id,
            **job_data.model_dump(),
        )

        db.add(new_job)
        db.commit()
        db.refresh(new_job)

        return new_job

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during job posting creation."
        )


# GET ALL PUBLISHED JOBS (PUBLIC)
@router.get("/", response_model=list[JobPostingResponse],)
def get_all_job_postings(db: Session = Depends(get_db),):

    try:
        jobs = db.scalars(
            select(JobPosting).where(JobPosting.status == "published")
            .order_by(JobPosting.created_at.desc())
        ).all()

        return jobs

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during job postings fetching."
        )


# GET EMPLOYER'S OWN JOBS
@router.get("/my-jobs", response_model=list[JobPostingResponse])
def get_my_job_postings(current_user: User = Depends(require_role("employer")), db: Session = Depends(get_db)):
    try: 
        jobs = db.scalars(
            select(JobPosting)
            .where(JobPosting.employer_id == current_user.id)
            .order_by(JobPosting.created_at.desc())
        ).all()

        return jobs

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during your job postings fetching."
        )

    
# GET JOB BY ID (PUBLIC, PUBLISHED JOBS ONLY)
@router.get("/{job_id}",response_model=JobPostingResponse,)
def get_job_posting_by_id( job_id: int, db: Session = Depends(get_db)):
    try:
        job = db.scalar(
            select(JobPosting)
            .where(JobPosting.id == job_id
            ,JobPosting.status == "published",)
        )

        if job is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job posting not found."
            )

        return job

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during job posting fetching."
        )


# UPDATE JOB POSTING (OWNER OR ADMIN)
@router.patch("/{job_id}", response_model=JobPostingResponse,)
def update_job_posting(
    job_id: int,
    job_data: JobPostingUpdate,
    current_user: User = Depends(require_role("employer", "admin")),
    db: Session = Depends(get_db) 
):
    try:
        job = db.get(JobPosting, job_id)

        if job is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job posting not found.",
            )

        if (
            current_user.role == "employer" and job.employer_id != current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot update another employer's job posting."
            )

        update_data = job_data.model_dump(exclude_unset=True)

        non_nullable_fields = {
            "title",
            "description",
            "job_type",
            "status",
        }

        for field in non_nullable_fields:
            if field in update_data and update_data[field] is None:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"{field} cannot be null."
                )

        # Validate the combined salary range, including unchanged values.
        new_salary_min = update_data.get(
            "salary_min",
            job.salary_min,
        )

        new_salary_max = update_data.get(
            "salary_max",
            job.salary_max,
        )

        if (new_salary_min is not None and new_salary_max is not None and new_salary_max < new_salary_min):
            
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Maximum salary cannot be lower than minimum salary."
            )


        for field, value in update_data.items():
            setattr(job, field, value)

        db.commit()
        db.refresh(job)

        return job

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during job posting updation."
        )


# DELETE JOB POSTING (OWNER OR ADMIN)
@router.delete("/{job_id}", response_model=JobPostingResponse)
def delete_job_posting(job_id : int, current_user: User = Depends(require_role("employer", "admin")), db: Session = Depends(get_db),):
    try:
        job = db.get(JobPosting, job_id)

        if job is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job posting not found."
            )
        if (
            current_user.role == "employer" and job.employer_id != current_user.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another employer's job posting."
            )

        deleted_job = JobPostingResponse.model_validate(job)

        db.delete(job)
        db.commit()

        return deleted_job

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during job posting deletion."
        )