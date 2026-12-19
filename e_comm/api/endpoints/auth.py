"""
Authentication API
==================

HTTP endpoints for user authentication, token management, and role creation.

Router prefix: /auth

Endpoints:
    GET  /auth/me       Return the authenticated user's profile.
    POST /auth/signup   Register a user account.
    POST /auth/login    Authenticate a user and issue JWTs.
    POST /auth/refresh  Rotate a refresh token.
    POST /auth/logout   Revoke the current access and refresh tokens.
    POST /auth/         Create a role.

Engineering notes:
    - Authentication and token creation are delegated to core.security.
    - Database models and request/response schemas remain in their own modules.
    - SMTP credentials are read from environment variables.
    - Token revocation relies on the RevokedToken table.
"""


import logging
import os
import smtplib
import ssl
from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Any, Callable


import jwt
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session


from e_comm.core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)
from e_comm.database.session import get_db
from e_comm.models.models import RevokedToken, Role, User
from e_comm.schemas.auth import (
    LoginSchema,
    LogoutRequest,
    RefreshRequest,
    RoleCreate,
    SignupSchema,
    TokenResponse,
    UserResponse,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

bearer_scheme = HTTPBearer(auto_error=False)


DEFAULT_USER_ROLE_ID = 1

SMTP_TIMEOUT_SECONDS = 10


def _raise_invalid_token(
    token: str,
    decoder: Callable[[str], dict[str, Any]],
    *,
    expired_detail: str,
    invalid_detail: str,
) -> dict[str, Any]:
    """Decode a JWT and translate JWT errors into consistent HTTP errors."""
    try:
        return decoder(token)
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=expired_detail,
        ) from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=invalid_detail,
        ) from exc


def _get_required_token_claims(payload: dict[str, Any],) -> tuple[str, str, datetime]:
    """
    Extract the subject, token ID, and expiry from a decoded JWT.

    A token without these claims cannot be safely checked or revoked.
    """
    subject = payload.get("sub")
    token_id = payload.get("jti")
    expires_at = payload.get("exp")

    if not subject or not token_id or expires_at is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    try:
        expiry = datetime.fromtimestamp(
            float(expires_at),
            tz=timezone.utc,
        )
    except (TypeError, ValueError, OverflowError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token expiry",
        ) from exc

    return str(subject), str(token_id), expiry


def _is_token_revoked(db: Session, token_id: str) -> bool:
    """Return whether a token ID is present in the revocation table."""
    return (
        db.query(RevokedToken)
        .filter(RevokedToken.jti == token_id)
        .first()
        is not None
    )


def _revoke_token(
    db: Session,
    *,
    token_id: str,
    expires_at: datetime,
) -> None:
    """Add a token to the revocation table if it is not already revoked."""
    if _is_token_revoked(db, token_id):
        return

    db.add(
        RevokedToken(
            jti=token_id,
            expires_at=expires_at,
        )
    )


def _get_user_by_id(db: Session, user_id: str) -> User | None:
    """Retrieve a user by primary key."""
    return db.query(User).filter(User.id == user_id).first()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Authenticate the request using its bearer access token.

    Validation includes JWT signature/expiry, required claims, revocation,
    and the user's active status.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = _raise_invalid_token(
        credentials.credentials,
        decode_access_token,
        expired_detail="Access token expired",
        invalid_detail="Invalid access token",
    )

    user_id, token_id, _ = _get_required_token_claims(payload)

    if _is_token_revoked(db, token_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )

    user = _get_user_by_id(db, user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return user


def send_welcome_email(name: str, email: str) -> None:
    """
    Send a welcome email using SMTP.

    Required environment variables:
        SMTP_HOST
        SMTP_USER
        SMTP_PASSWORD

    Optional environment variable:
        SMTP_PORT (defaults to 587)

    Email delivery is best-effort: a mail-server failure is logged and does
    not undo a successfully created user account.
    """
    smtp_host = os.getenv("SMTP_HOST")
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))

    if not all((smtp_host, smtp_user, smtp_password)):
        logger.error("Welcome email skipped: SMTP configuration is incomplete")
        return

    message = EmailMessage()
    message["Subject"] = "Welcome to Our Platform!"
    message["From"] = smtp_user
    message["To"] = email
    message.set_content(
        f"""Hello {name},

Welcome to our platform!

Your account has been successfully created.

Thank you for registering!

Regards,
Team
"""
    )

    try:
        with smtplib.SMTP(
            smtp_host,
            smtp_port,
            timeout=SMTP_TIMEOUT_SECONDS,
        ) as server:
            server.ehlo()
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.send_message(message)

    except (OSError, smtplib.SMTPException):

        logger.exception("Failed to send welcome email")


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Return the profile of the currently authenticated user.",
)
def get_me(
    current_user: User = Depends(get_current_user),
) -> User:
    """Return the authenticated user's profile."""
    return current_user


@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register user",
    description="Create a user account and schedule a welcome email.",
)
def signup(
    data: SignupSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> User:
    """
    Register a new user.

    The database should enforce a UNIQUE constraint on User.email. The
    pre-insert lookup improves the common-case response; the constraint is
    what protects against concurrent registration requests.
    """
    normalized_email = data.email.strip().lower()

    existing_user = (
        db.query(User)
        .filter(User.email == normalized_email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    new_user = User(
        name=data.name.strip(),
        email=normalized_email,
        password=hash_password(data.password),
        role_id=DEFAULT_USER_ROLE_ID,
        is_active=True,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError as exc:
        db.rollback()
        logger.warning("User registration rejected by a database constraint")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Unable to register user with the supplied details",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database error during user registration")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create user",
        ) from exc


    background_tasks.add_task(
        send_welcome_email,
        new_user.name,
        new_user.email,
    )

    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Log in",
    description="Verify user credentials and issue access and refresh tokens.",
)
def login(
    data: LoginSchema,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Authenticate a user and return a token pair with the user profile."""
    normalized_email = data.email.strip().lower()

    user = (
        db.query(User)
        .filter(User.email == normalized_email)
        .first()
    )


    if user is None or not verify_password(data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive",
        )

    return {
        "access_token": create_access_token(str(user.id)),
        "refresh_token": create_refresh_token(str(user.id)),
        "token_type": "bearer",
        "user": user,
    }


@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
    summary="Refresh tokens",
    description="Revoke the submitted refresh token and issue a new token pair.",
)
def refresh_token(
    data: RefreshRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """
    Rotate a refresh token.

    For concurrency-safe rotation, RevokedToken.jti must have a database
    UNIQUE constraint. Consider storing refresh-token families or sessions
    if the application needs reuse detection across an entire token family.
    """
    payload = _raise_invalid_token(
        data.refresh_token,
        decode_refresh_token,
        expired_detail="Refresh token expired. Please log in again.",
        invalid_detail="Invalid refresh token",
    )

    user_id, old_token_id, old_expiry = _get_required_token_claims(payload)

    if _is_token_revoked(db, old_token_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token already used or revoked. Please log in again.",
        )

    user = _get_user_by_id(db, user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    try:
        _revoke_token(
            db,
            token_id=old_token_id,
            expires_at=old_expiry,
        )

        new_access_token = create_access_token(str(user.id))
        new_refresh_token = create_refresh_token(str(user.id))

        db.commit()

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database error during refresh-token rotation")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to refresh token",
        ) from exc

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Log out",
    description="Revoke the current access token and the user's refresh token.",
)
def logout(
    data: LogoutRequest,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Revoke both tokens belonging to the authenticated user."""


    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    access_payload = _raise_invalid_token(
        credentials.credentials,
        decode_access_token,
        expired_detail="Access token expired",
        invalid_detail="Invalid access token",
    )
    refresh_payload = _raise_invalid_token(
        data.refresh_token,
        decode_refresh_token,
        expired_detail="Refresh token expired",
        invalid_detail="Invalid refresh token",
    )

    access_user_id, access_token_id, access_expiry = (
        _get_required_token_claims(access_payload)
    )
    refresh_user_id, refresh_token_id, refresh_expiry = (
        _get_required_token_claims(refresh_payload)
    )


    if (
        access_user_id != str(current_user.id)
        or refresh_user_id != str(current_user.id)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token ownership",
        )

    try:
        _revoke_token(
            db,
            token_id=access_token_id,
            expires_at=access_expiry,
        )
        _revoke_token(
            db,
            token_id=refresh_token_id,
            expires_at=refresh_expiry,
        )
        db.commit()

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database error during logout")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed",
        ) from exc

    return {"message": "Successfully logged out"}


@router.post(
    "/",
    response_model=RoleCreate,
    status_code=status.HTTP_201_CREATED,
    summary="Create role",
    description="Create a role after checking for an existing role name.",
)
def create_role(
    role: RoleCreate,
    db: Session = Depends(get_db),
) -> Role:
    """
    Create a role.

    IMPORTANT: Protect this endpoint with an administrator authorization
    dependency before using it in production. Authentication alone is not
    sufficient authorization for role management.
    """
    normalized_role_name = role.name.strip()

    existing_role = (
        db.query(Role)
        .filter(Role.name == normalized_role_name)
        .first()
    )

    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Role already exists",
        )

    new_role = Role(name=normalized_role_name)

    try:
        db.add(new_role)
        db.commit()
        db.refresh(new_role)

    except IntegrityError as exc:
        db.rollback()
        logger.warning("Role creation rejected by a database constraint")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Role already exists",
        ) from exc

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database error during role creation")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create role",
        ) from exc

    return new_role


# Get role list
@router.get(
    "/roles",
    response_model=list[RoleCreate],
    status_code=status.HTTP_200_OK,
    summary="List roles",
    description="Return a list of all roles.",
)
def list_roles(
    db: Session = Depends(get_db),
) -> list[Role]:
    """Return a list of all roles."""
    return db.query(Role).all()