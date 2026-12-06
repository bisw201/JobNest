from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from app.schemas.users import UserCreate, UserUpdate , UserResponse
from sqlalchemy import select
from pwdlib import PasswordHash
from app.database.session import get_db
from app.models.users import User


router = APIRouter(prefix="/users", tags=["Users"])

password_hash = PasswordHash.recommended()

@router.post("/register", response_model=UserResponse, status_code=201, summary="Register a new User", description="Create a new JobNest account using name, email and password.")
def register_user(user_data : UserCreate, db : Session = Depends(get_db)):

    # 1. Check whether email already exists
    existing_user = db.scalar(select(User).where(User.email == user_data.email))

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="User email already exists"
        )

    #2.Hash the Password

    hashed_password = password_hash.hash(user_data.password)

    #3.Creating the new user
    new_user = User(
        name = user_data.name,
        email = user_data.email,
        password_hash = hashed_password
    )

    db.add(new_user)

    try:
        db.commit()

        db.refresh(new_user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Could not register user. Email may already exist."
        )

    return new_user

@router.get("/get-users", response_model=list[UserResponse], status_code=201, summary="get user details", description="Get all the user details")
def get_users(db : Session = Depends(get_db)):

    try:

        existing_users = db.scalars(select(User)).all()

        if existing_users is None:
            raise HTTPException(
                status_code=404,
                detail="No user has been found"
            )

        return existing_users

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database error while fetching users"
        )

    

@router.get("/get-user-by-id/{user_id}",response_model=UserResponse, status_code=200, summary= "get user details", description="get single user details by id")
def get_user_by_id(user_id : int, db : Session = Depends(get_db)):
    try:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User Details Not Found"
            )

        return user

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database Error Occured While Fetching User"
        )

        
@router.delete("/delete/{user_id}", response_model=UserResponse, status_code=200, summary="Delete User", description="Deleting User from Users")
def delete_user(user_id : int, db : Session = Depends(get_db)):
    
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="user not found"
        )

    deleted_user = UserResponse.model_validate(user)
    try:
        db.delete(user)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error Occured During User Deletion"
        )

    return deleted_user


@router.patch("/Update/{user_id}", response_model=UserResponse, status_code=200, summary="Update User", description="Update user name and email using")
def Update_data(user_id : int, user_data : UserUpdate , db : Session = Depends(get_db)):
    try:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        updated_data = user_data.model_dump(exclude_unset= True)

        for field, value in updated_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error occured during updation"
        )

    return user