
import os
import jwt
import smtplib

from email.message import EmailMessage
from fastapi import BackgroundTasks

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from database.session import get_db
from models.models import User, RevokedToken, Role
from schemas.auth import (
    SignupSchema,
    LoginSchema,
    TokenResponse,
    UserResponse,
    RoleCreate
)

from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

bearer_scheme = HTTPBearer(auto_error=False)


# --------------------------------
# Decode and validate JWT
# --------------------------------

def decode_access_token(token: str):

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


# --------------------------------
# Get current authenticated user
# --------------------------------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    payload = decode_access_token(credentials.credentials)

    user_id = payload.get("sub")
    jti = payload.get("jti")

    if not user_id or not jti:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )

    # Check whether token is revoked
    revoked_token = db.query(RevokedToken).filter(
        RevokedToken.jti == jti
    ).first()

    if revoked_token:
        raise HTTPException(
            status_code=401,
            detail="Token has been revoked. Please login again."
        )

    # Find user
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return user

# --------------------------------
# Send email function
# --------------------------------


def send_welcome_email(name: str, email: str):

    msg = EmailMessage()

    msg["Subject"] = "Welcome to Our Platform!"
    msg["From"] = os.getenv("SMTP_USER")
    msg["To"] = email

    msg.set_content(f"""
        Hello {name},

        Welcome to our platform!

        Your account has been successfully created.

        Thank you for registering!

        Regards,
        Team
        """)

    with smtplib.SMTP(
        os.getenv("SMTP_HOST"),
        int(os.getenv("SMTP_PORT", 587))
    ) as server:

        server.starttls()

        server.login(
            os.getenv("SMTP_USER"),
            os.getenv("SMTP_PASSWORD")
        )

        server.send_message(msg)



# --------------------------------
# SIGNUP
# --------------------------------

@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=201
)
def signup(
    data: SignupSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    # Check existing email
    existing_user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )


    # Create user
    new_user = User(
        name=data.name,
        email=data.email.lower(),
        password=hash_password(data.password),
        role_id= 1,
        is_active=True
    )

    db.add(new_user)

    try:
        db.commit()
        db.refresh(new_user)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Unable to create user"
        )

    # Send welcome email in background
    background_tasks.add_task(
        send_welcome_email,
        new_user.name,
        new_user.email
    )


    return new_user


# --------------------------------
# LOGIN
# --------------------------------

@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: LoginSchema,
    db: Session = Depends(get_db)
):

    # Find user by email
    user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    # Verify email and password
    if not user or not verify_password(
        data.password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    # Generate JWT
    access_token = create_access_token(
        str(user.id)
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


# --------------------------------
# GET CURRENT USER
# --------------------------------

@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: User = Depends(get_current_user)
):

    return current_user


# --------------------------------
# LOGOUT
# --------------------------------

@router.post("/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = decode_access_token(token)

    jti = payload["jti"]

    # Store revoked token
    revoked_token = RevokedToken(
        jti=jti,
        expires_at=datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc
        )
    )

    db.add(revoked_token)
    db.commit()

    return {
        "message": "Successfully logged out"
    }


# Create Role
@router.post("/", response_model=RoleCreate)
def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    existing_role = db.query(Role).filter(
        Role.name == role.name
    ).first()

    if existing_role:
        raise HTTPException(status_code=400, detail="Role already exists")

    new_role = Role(name=role.name)

    db.add(new_role)
    db.commit()
    db.refresh(new_role)

    return new_role