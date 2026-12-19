
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.database.session import get_db
from app.models import User, CandidateProfile
from app.schemas.candidate import (
    CandidateProfileCreate,
    CandidateProfileUpdate,
    CandidateProfileResponse,
)
from app.core.dependencies import get_current_user, require_role


router = APIRouter(prefix="/candidate", tags=["Candidate"])


# -------------------------------------------------
# CREATE CANDIDATE PROFILE
# -------------------------------------------------

@router.post(
    "/profile",
    response_model=CandidateProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_candidate_profile(
    profile_data: CandidateProfileCreate,
    user_id: int = Query(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Only the account owner or an admin can create the profile.
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot create a profile for another user",
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User Not Found",
        )

    if user.role != "candidate":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only candidate accounts can have candidate profiles",
        )

    existing_profile = db.get(CandidateProfile, user_id)

    if existing_profile is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Candidate Profile Already Exists",
        )

    new_profile = CandidateProfile(
        user_id=user_id,
        **profile_data.model_dump(exclude_unset=True),
    )

    try:
        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Candidate data already exists",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error Occurred during candidate profile creation",
        )

    return new_profile


# -------------------------------------------------
# GET ALL CANDIDATE PROFILES (ADMIN ONLY)
# -------------------------------------------------

@router.get(
    "/",
    response_model=list[CandidateProfileResponse],
    status_code=status.HTTP_200_OK,
)
def get_all_candidate_profiles(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    try:
        candidate_data = db.scalars(
            select(CandidateProfile)
        ).all()

        return candidate_data

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error Occurred During Candidate Data Fetching",
        )


# -------------------------------------------------
# GET CANDIDATE PROFILE BY USER ID
# -------------------------------------------------

@router.get(
    "/{user_id}",
    response_model=CandidateProfileResponse,
    status_code=status.HTTP_200_OK,
)
def get_candidate_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another user's candidate profile",
        )

    try:
        candidate_data = db.get(CandidateProfile, user_id)

        if candidate_data is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate Data Does not Exist",
            )

        return candidate_data

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error Occurred During Candidate Data Fetching",
        )


# -------------------------------------------------
# UPDATE CANDIDATE PROFILE
# -------------------------------------------------

@router.patch(
    "/profile/{user_id}",
    response_model=CandidateProfileResponse,
    status_code=status.HTTP_200_OK,
)
def update_candidate_profile(
    user_id: int,
    candidate_data: CandidateProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another user's candidate profile",
        )

    try:
        candidate = db.get(CandidateProfile, user_id)

        if candidate is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate Profile Does not exist",
            )

        update_data = candidate_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(candidate, field, value)

        db.commit()
        db.refresh(candidate)

        return candidate

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error Occurred During Profile Updation",
        )


# -------------------------------------------------
# DELETE CANDIDATE PROFILE
# -------------------------------------------------

@router.delete(
    "/profile/{user_id}",
    response_model=CandidateProfileResponse,
    status_code=status.HTTP_200_OK,
)
def delete_candidate_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another user's candidate profile",
        )

    try:
        candidate = db.get(CandidateProfile, user_id)

        if candidate is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate Profile Not Found",
            )

        deleted_candidate = CandidateProfileResponse.model_validate(
            candidate
        )

        db.delete(candidate)
        db.commit()

        return deleted_candidate

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error Occurred During Candidate Deletion",
        )
