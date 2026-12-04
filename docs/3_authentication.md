# FastAPI Authentication Documentation

## Step 1: `core/security.py`

- JWT Configurations
- Password hashing
- Verify Password
- Generate access token
- Generate refresh token
- Decode and validate access token
- Decode and validate refresh token

## Step 2: `schemas/auth.py`

- Pydantic classes

## Step 3: `api/auth.py`

- Authentication logic

## Step 8: Complete Authentication Flow

Let's understand what happens in a real application.

| Step | Action | Result |
|---|---|---|
| 1 | User logs in | Both tokens generated |
| 2 | User calls API | Access token validated |
| 3 | Access token expires | API returns 401 |
| 4 | Frontend calls `/refresh` | Refresh token validated |
| 5 | FastAPI generates new access token | User continues working |
| 6 | Refresh token expires | User logs in again |

### Important Points

- Refresh token is valid → New access token generated.
- Refresh token expired → User must log in again.
- Invalid refresh token → Request rejected.

Your existing authentication system is already well structured. You have implemented several important security features:

- JWT access token with `jti`.
- Access token expiration.
- Password hashing using `pwdlib`.
- Token revocation using the `RevokedToken` table.
- Current-user authentication dependency.
- Logout functionality.

## Step 12: Final API Structure

After these changes, your authentication endpoints will look like this:

| Endpoint | Method | Purpose |
|---|---|---|
| `/auth/signup` | POST | Register user |
| `/auth/login` | POST | Generate access + refresh tokens |
| `/auth/me` | GET | Get current user |
| `/auth/refresh` | POST | Generate new token pair |
| `/auth/logout` | POST | Revoke both tokens |