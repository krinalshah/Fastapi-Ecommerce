
from pydantic import BaseModel, EmailStr, Field
import uuid

# Signup request
class SignupSchema(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)


# Login request
class LoginSchema(BaseModel):
    email: EmailStr
    password: str


# User response
class UserResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: EmailStr
    role_id: int
    is_active: bool

    class Config:
        from_attributes = True


class RoleCreate(BaseModel):
    name: str
    id :int | None = None


# JWT token response
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str
