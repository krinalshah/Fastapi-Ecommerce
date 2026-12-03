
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


# JWT response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# Schema
class RoleCreate(BaseModel):
    name: str
    id :int | None = None

