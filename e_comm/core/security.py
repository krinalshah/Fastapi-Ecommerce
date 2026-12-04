import os
import jwt

from datetime import datetime, timedelta, timezone
from uuid import uuid4
from pwdlib import PasswordHash
from dotenv import load_dotenv
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

password_hash = PasswordHash.recommended()


# Password hashing
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Verify password
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# Generate access token
def create_access_token(user_id: str):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "jti": str(uuid4()),
        "type": "access",
        "iat": now,
        "exp": now + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# Generate refresh token
def create_refresh_token(user_id: str):

    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "jti": str(uuid4()),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
    }

    return jwt.encode(
        payload,
        REFRESH_SECRET_KEY,
        algorithm=ALGORITHM
    )


# Decode and validate access token
def decode_access_token(token: str):

    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError(
            "Invalid access token type"
        )

    return payload


# Decode and validate refresh token
def decode_refresh_token(token: str):

    payload = jwt.decode(
        token,
        REFRESH_SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    if payload.get("type") != "refresh":
        raise jwt.InvalidTokenError(
            "Invalid refresh token type"
        )

    return payload
