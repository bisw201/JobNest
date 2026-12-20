from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import EmployerProfile
from app.schemas.employer import (
    EmployerProfileCreate,
    EmployerProfileResponse,
    EmployerProfileUpdate,
)
from app.core.dependencies import get_current_user, require_role
from app.models.users import User

router = APIRouter(
    prefix="/employer",
    tags=["Employer"]
)

#Create Employer Profile
@router.post("/profile", response_model=EmployerProfileResponse, status_code=status.HTTP_201_CREATED,)
def create_employer_profile(
    profile_data: EmployerProfileCreate,
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):

    existing_profile = db.get(EmployerProfile, current_user.id)

    if existing_profile is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employer Profile Already Exists",
        )

    new_profile = EmployerProfile(
        user_id=current_user.id,
        **profile_data.model_dump(mode="json"),
    )

    try:
        db.add(new_profile)
        db.commit()
        db.refresh(new_profile)

        return new_profile

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employer Profile Already Exists"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occured during employer profile creation",
        )


# GET CURRENT EMPLOYER PROFILE
@router.get(
    "/profile/me",
    response_model=EmployerProfileResponse,
)
def get_my_employer_profile(
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    try:

        employer_profile = db.get(EmployerProfile, current_user.id)

        if employer_profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer Profile Not Found",
            )

        return employer_profile

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occured during employer profile fetching",
        )


# GET ALL EMPLOYER PROFILES (ADMIN ONLY)

@router.get(
    "/profiles",
    response_model=list[EmployerProfileResponse], 
)
def get_all_employer_profiles(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    try:
        employer_profile = db.scalars(
            select(EmployerProfile).order_by(EmployerProfile.user_id)
        ).all()

        return employer_profile

    except SQLAlchemyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during employer profiles fetching"
        )


# UPDATE CURRENT EMPLOYER PROFILE
@router.patch("/profile/me", response_model=EmployerProfileResponse)
def update_employer_profile(
    profile_data: EmployerProfileUpdate,
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    try:
        employer_profile = db.get(EmployerProfile, current_user.id)

        if employer_profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer Profile Not Found",
            )

        update_data = profile_data.model_dump(
            mode="json",
            exclude_unset=True,
        )

        for field, value in update_data.items():
            setattr(employer_profile, field, value)


        db.commit()
        db.refresh(employer_profile)

        return employer_profile

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during employer profile updation"
        )

# DELETE CURRENT EMPLOYER PROFILE
@router.delete(
    "/profile/me",
    response_model=EmployerProfileResponse,
)
def delete_employer_profile(
    current_user: User = Depends(require_role("employer")),
    db: Session = Depends(get_db),
):
    try:
        employer_profile = db.get(EmployerProfile, current_user.id)

        if employer_profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer Profile Not Found",
            )

        deleted_profile = EmployerProfileResponse.model_validate(employer_profile)

        db.delete(employer_profile)
        db.commit()

        return deleted_profile

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during employer profile deletion",
        )


# DELETE ANY EMPLOYER PROFILE (ADMIN ONLY)
@router.delete(
    "/profiles/{user_id}",
    response_model=EmployerProfileResponse,
)
def admin_delete_employer_profile(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    try:
        employer_profile = db.get(EmployerProfile, user_id)

        if employer_profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Employer Profile Not Found",
            )

        deleted_profile = EmployerProfileResponse.model_validate(employer_profile)

        db.delete(employer_profile)
        db.commit()

        return deleted_profile

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error occurred during employer profile deletion",
        )