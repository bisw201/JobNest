from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas.candidate import CandidateProfileCreate, CandidateProfileUpdate, CandidateProfileResponse
from app.database.session import get_db
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.models import User, CandidateProfile
from sqlalchemy import select


router = APIRouter(prefix="/candidate", tags=["candidate"])


@router.post("/profile", response_model=CandidateProfileResponse, status_code=201)
def Creating_Profile(profile_data : CandidateProfileCreate,user_id : int = Query(..., description="Id of the registered user"), db : Session = Depends(get_db)):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User Not Found"
        )

    existing_profile = db.get(CandidateProfile, user.id)

    if existing_profile is not None:
        raise HTTPException(
            status_code=409,
            detail="Candidate Profile Already Exists"
        )

    new_profile = CandidateProfile(
        user_id = user_id,
        **profile_data.model_dump(exclude_unset=True)
    )

    db.add(new_profile)   

    try:
        db.commit()

        db.refresh(new_profile)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Candidate data already exists"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error Occured during candidate profile creation"
        )

    return new_profile


@router.get("/", response_model=list[CandidateProfileResponse], summary="Get Canditate Profile", status_code= 200)
def get_all_candidate(db : Session = Depends(get_db)):
    try:

        candidate_data = db.scalars(select(CandidateProfile)).all()

        return candidate_data

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Error Occured During Candidate Data Fetching"
        )



@router.get("/{user_id}", response_model=CandidateProfileResponse, summary="Get Candidate Profile By User Id", status_code=200)
def get_candidate(user_id : int, db : Session = Depends(get_db)):
    try:

        candidate_data = db.get(CandidateProfile, user_id)

        if candidate_data is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate Data Does not Exist"
            )

        return candidate_data

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Error Occured During Candidate Data Fetching."
        )


@router.patch("/profile/{user_id}", response_model=CandidateProfileResponse, summary="Update candidate profile", status_code=200)
def Update_profile(user_id : int, candidate_data : CandidateProfileUpdate, db : Session = Depends(get_db)):
    try:
        candidate = db.get(CandidateProfile, user_id)

        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate Profile Does not exist"
            )

        update_data = candidate_data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(candidate,field,value)

        db.commit()
        db.refresh(candidate)

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error Occured During Profile Updation"
        )

    return candidate


@router.delete("/profile/{user_id}", response_model=CandidateProfileResponse, summary="Delete Candidate Profile", status_code=200)
def Delete_profile(user_id : int, db : Session = Depends(get_db)):
    try:

        candidate = db.get(CandidateProfile, user_id)

        if candidate is None:
            raise HTTPException(
                status_code=404,
                detail="Candidate Profile Not Found"
            )

        deleted_candidate = CandidateProfileResponse.model_validate(candidate)

        db.delete(candidate)
        db.commit()

        return deleted_candidate

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error Occoured During Candidate Deletion"
        )

    
    
        