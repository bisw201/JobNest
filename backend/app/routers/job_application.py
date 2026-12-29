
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
    EmployerApplicationResponse,
)

router = APIRouter(
    prefix="/applications",
    tags=["Job Applications"],
)


# --------------------------------------------------
# Apply for a job
# --------------------------------------------------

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


# --------------------------------------------------
# Get candidate's own applications
# --------------------------------------------------

@router.get(
    "/my-applications",
    response_model=list[JobApplicationResponse],
    status_code=status.HTTP_200_OK,
)
def get_my_applications(
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db),
):
    try:
        applications = db.scalars(
            select(JobApplication)
            .where(
                JobApplication.candidate_id == current_user.id
            )
            .order_by(JobApplication.applied_at.desc())
        ).all()

        return applications

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while fetching applications.",
        )


# --------------------------------------------------
# Get applications received by an employer
# --------------------------------------------------

@router.get(
    "/received",
    response_model=list[EmployerApplicationResponse],
    status_code=status.HTTP_200_OK,
)
def get_received_applications(
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    try:
        results = db.execute(
            select(
                JobApplication,
                JobPosting.title.label("job_title"),
                User.name.label("candidate_name"),
                User.email.label("candidate_email"),
                CandidateProfile.headline,
                CandidateProfile.location,
                CandidateProfile.bio,
                CandidateProfile.skills,
                CandidateProfile.experience_years,
                CandidateProfile.resume_url.label(
                    "candidate_resume_url"
                ),
                CandidateProfile.linkedin_url,
                CandidateProfile.github_url,
                CandidateProfile.portfolio_url,
            )
            .join(
                JobPosting,
                JobApplication.job_id == JobPosting.id,
            )
            .join(
                User,
                JobApplication.candidate_id == User.id,
            )
            .outerjoin(
                CandidateProfile,
                CandidateProfile.user_id == User.id,
            )
            .where(
                JobPosting.employer_id == current_user.id
            )
            .order_by(
                JobApplication.applied_at.desc()
            )
        ).all()

        applications = []

        for row in results:
            application = row[0]

            applications.append(
                EmployerApplicationResponse(
                    id=application.id,
                    candidate_id=application.candidate_id,
                    job_id=application.job_id,

                    job_title=row.job_title,

                    candidate_name=row.candidate_name,
                    candidate_email=row.candidate_email,

                    candidate_headline=row.headline,
                    candidate_location=row.location,
                    candidate_bio=row.bio,
                    candidate_skills=row.skills,
                    candidate_experience_years=row.experience_years,

                    candidate_resume_url=row.candidate_resume_url,
                    candidate_linkedin_url=row.linkedin_url,
                    candidate_github_url=row.github_url,
                    candidate_portfolio_url=row.portfolio_url,

                    cover_letter=application.cover_letter,
                    resume_url=application.resume_url,

                    status=application.status,
                    applied_at=application.applied_at,
                    updated_at=application.updated_at,
                )
            )

        return applications

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while fetching received applications.",
        )


# --------------------------------------------------
# Update application status
# --------------------------------------------------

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

        db.commit()
        db.refresh(application)

        return application

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error while updating application status.",
        )
