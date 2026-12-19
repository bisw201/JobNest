from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from app.schemas.users import UserCreate, UserUpdate, UserResponse, UserRoleUpdate
from sqlalchemy import select
from pwdlib import PasswordHash
from app.database.session import get_db
from app.models.users import User
from app.schemas.users import UserLogin, Token
from app.core.security import create_access_token
from app.core.dependencies import get_current_user
from app.core.dependencies import require_role


router = APIRouter(prefix="/users", tags=["Users"])

password_hash = PasswordHash.recommended()

@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user : User = Depends(get_current_user)):
    return current_user


@router.get("/admin/dashboard")
def admin_dashboard(current_user : User = Depends(require_role("admin"))):
    return {
        "message": "Welcome to the Admin Dashboard",
        "user_id": current_user.id,
        "role": current_user.role
    }

@router.get("/employer/dashboard")
def employer_dashboard(current_user : User = Depends(require_role("admin","employer"))):
    return{
        "message": "Welcome to the Employer Dashboard",
        "user_id": current_user.id,
        "role": current_user.role
    }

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
        password_hash = hashed_password,
        role = user_data.role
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

@router.get("/get-users", response_model=list[UserResponse], status_code=201, summary="get user details")
def get_users(db : Session = Depends(get_db), current_user: User = Depends(require_role("admin"))):

    try:
        existing_users = db.scalars(select(User)).all()
        return existing_users

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database error while fetching users"
        )

    

@router.get("/get-user-by-id/{user_id}",response_model=UserResponse, status_code=200, summary= "get user details", description="get single user details by id")
def get_user_by_id(user_id : int, db : Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User Details Not Found"
            )

        if current_user.id != user_id and current_user.role != "admin":
            raise HTTPException(
                status_code=403,
                detail="You don't have permission to access this user"
            )

        return user

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database Error Occured While Fetching User"
        )

        
@router.delete("/delete/{user_id}", response_model=UserResponse, status_code=200, summary="Delete User")
def delete_user(user_id : int, db : Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="user not found"
        )

    if current_user.id != user_id and current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="You don't have permission to delete this user"
        )

    deleted_user = UserResponse.model_validate(user)
    try:
        db.delete(user)
        db.commit()

        return deleted_user

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error Occured During User Deletion"
        )



@router.patch("/Update/{user_id}", response_model=UserResponse, status_code=200, summary="Update User")
def Update_data(user_id : int, user_data : UserUpdate , db : Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if current_user.id != user_id and current_user.role != "admin":
            raise HTTPException(
                status_code=403,
                detail="You don't have permission to update this user"
            )

        updated_data = user_data.model_dump(exclude_unset= True)

        for field, value in updated_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)

        return user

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


@router.patch("/change-role/{user_id}", response_model= UserResponse, status_code= 200, summary="Change User Role (Admin Only)") 
def change_user_role(user_id : int, role_data : UserRoleUpdate, db : Session = Depends(get_db),
                     current_user : User = Depends(require_role("admin"))):
    try:
        user = db.get(User, user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        user.role = role_data.role

        db.commit()
        db.refresh(user)

        return user

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail= "Database error while changing user role"
        )


@router.post("/login",response_model=Token, status_code=200, summary="User Login")
def user_login(login_data : UserLogin, db : Session = Depends(get_db)):

    try:
        user = db.scalar(
            select(User).where(User.email == login_data.email)
        )

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        password_valid = password_hash.verify(
            login_data.password,
            user.password_hash
        )

        if not password_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Your account is inactive"
            )

        access_token = create_access_token(user.id)

        return{
            "access_token" : access_token,
            "token_type" : "bearer"
        }

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Error occured during login"
        )