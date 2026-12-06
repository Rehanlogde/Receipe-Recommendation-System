import uuid
from fastapi import HTTPException, status

from app.core.security import create_access_token, hash_password, verify_password
from app.db.database import db_session
from app.schemas.auth import (
    AuthResponse,
    ForgotPasswordResponse,
    LoginRequest,
    SignUpRequest,
    UserResponse,
)


def _row_to_user(row) -> UserResponse:
    return UserResponse(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        photoUrl=row["photo_url"],
    )


def register_user(payload: SignUpRequest) -> AuthResponse:
    email = payload.email.strip().lower()
    name = payload.name.strip()
    if not name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name is required.",
        )

    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE lower(email) = ?",
            (email,),
        ).fetchone()
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        user_id = f"user-{uuid.uuid4().hex[:12]}"
        pw_hash = hash_password(payload.password)
        conn.execute(
            """
            INSERT INTO users (id, name, email, password_hash, photo_url)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, name, email, pw_hash, None),
        )
        row = conn.execute(
            "SELECT id, name, email, photo_url FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

    user = _row_to_user(row)
    token = create_access_token(subject=user.id, extra_claims={"email": user.email})
    return AuthResponse(accessToken=token, user=user)


def authenticate_user(payload: LoginRequest) -> AuthResponse:
    email = payload.email.strip().lower()
    with db_session() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash, photo_url FROM users WHERE lower(email) = ?",
            (email,),
        ).fetchone()

    if row is None or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    user = _row_to_user(row)
    token = create_access_token(subject=user.id, extra_claims={"email": user.email})
    return AuthResponse(accessToken=token, user=user)


def get_user_by_id(user_id: str) -> UserResponse | None:
    with db_session() as conn:
        row = conn.execute(
            "SELECT id, name, email, photo_url FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    if row is None:
        return None
    return _row_to_user(row)


def handle_forgot_password(email: str) -> ForgotPasswordResponse:
    _ = email.strip().lower()
    return ForgotPasswordResponse(
        message=(
            "Demo mode: password reset emails are not configured in this local backend. "
            "Please sign up with a new account or use the seeded demo credentials."
        ),
        demoMode=True,
    )
