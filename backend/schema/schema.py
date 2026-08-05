from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    fullname: str
    email: EmailStr

class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str
class UserResponse(UserBase):
    id: int

    model_config = {
        "from_attributes": True
    }


class ForgotPasswordRequest(BaseModel):
    email: EmailStr



class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str



class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str
    new_password: str