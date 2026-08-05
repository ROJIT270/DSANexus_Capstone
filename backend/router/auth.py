from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import schema.schema as schema
import random

from model.models import User
from database.database import get_db
import asyncio
from email_service import send_otp_email
from utils.security import hash_password, verify_password
from utils.jwt_handler import create_access_token
from utils.auth import get_current_user, verify_token
from fastapi import UploadFile, File
from pathlib import Path
import shutil
import uuid

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/register",
    response_model=schema.UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_in: schema.UserCreate,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(User)
        .filter(User.fullname == user_in.fullname)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Fullname already exists"
        )

    existing_email = (
        db.query(User)
        .filter(User.email == user_in.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )


   

    new_user = User(
    fullname=user_in.fullname,
    email=user_in.email,
   
    password=hash_password(user_in.password)
)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login")
def login_user(
    user_in: schema.UserLogin,
    db: Session = Depends(get_db)
):

    user = (
        db.query(User)
        .filter(User.email == user_in.email)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password"
        )

    

    if not verify_password(
    user_in.password,
    user.password
):
     raise HTTPException(
        status_code=400,
        detail="Invalid email or password"
    )

    token = create_access_token(
    data={
        "sub": user.email
    }
)

    return {
    "message": "Login successful",
    "access_token": token,
    "token_type": "bearer",
    "user": {
        "id": user.id,
        "fullname": user.fullname,
        "email": user.email,
        "profile_image": user.profile_image
    }
}

@router.post("/profile/image")
async def upload_profile_image(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload an image."
        )

    upload_dir = Path("uploads/profile")
    upload_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(image.filename).suffix

    filename = f"{uuid.uuid4()}{extension}"

    filepath = upload_dir / filename

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    current_user.profile_image = f"/uploads/profile/{filename}"

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "profile_image": current_user.profile_image
    }

@router.post("/forgot-password")
async def forgot_password(
    data: schema.ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == data.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    otp = str(random.randint(100000, 999999))

    user.otp = otp
    db.commit()

    print("OTP GENERATED:", otp)

    try:
        await send_otp_email(user.email, otp)
        print("EMAIL SENT")
    except Exception as e:
     print("EMAIL ERROR:", repr(e))
     raise HTTPException(
        status_code=500,
        detail="Failed to send OTP email."
     )

    return {"message": "OTP sent"}

@router.post("/verify-otp")
def verify_otp(
    data: schema.VerifyOTPRequest,
    db: Session = Depends(get_db)
):

    user = (
        db.query(User)
        .filter(User.email == data.email)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.otp != data.otp:
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP"
        )

    return {
        "message": "OTP verified"
    }

@router.post("/reset-password")
def reset_password(
    data: schema.ResetPasswordRequest,
    db: Session = Depends(get_db)
):

    user = (
        db.query(User)
        .filter(User.email == data.email)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.otp != data.otp:
        raise HTTPException(
            status_code=400,
            detail="Invalid OTP"
        )

    

    user.password = hash_password(data.new_password)

    user.otp = None

    db.commit()

    return {
        "message": "Password reset successful"
    }



@router.get("/profile")
def profile(
    email: str = Depends(verify_token)
):
    return {
        "message": "Protected route",
        "email": email
    }