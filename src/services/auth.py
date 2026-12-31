import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.config import settings
from core.exceptions import AppError
from core.security import DUMMY_HASH, create_token, password_hasher
from models import User
from repositories import user as user_repo
from schemas.auth import TokenResponse
from schemas.user import RegisterRequest


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_tokens(db: Session, user: User) -> TokenResponse:
    refresh_token = secrets.token_urlsafe(48)
    user.refresh_token_hash = hash_token(refresh_token)
    user.refresh_token_expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    db.commit()

    return TokenResponse(
        access_token=create_token(
            user.id, "access", timedelta(minutes=15), user.token_version
        ),
        refresh_token=refresh_token,
    )


def allowed_to_register(email: str) -> bool:
    """Open registration unless REGISTRATION_ALLOWED_EMAILS lists addresses."""
    allowed = [
        item.strip().lower()
        for item in settings.registration_allowed_emails.split(",")
        if item.strip()
    ]
    return not allowed or email.lower() in allowed


def register(db: Session, data: RegisterRequest) -> User:
    if not allowed_to_register(data.email):
        raise AppError("Registration is limited to invited emails", 403)

    if user_repo.get_by_email(db, data.email):
        raise AppError("Email already registered", 409)

    user = User(
        name=data.name,
        email=data.email,
        password_hash=password_hasher.hash(data.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError("Email already registered", 409)

    db.refresh(user)
    return user


def login(db: Session, email: str, password: str) -> TokenResponse:
    user = user_repo.get_by_email(db, email.lower())
    valid = password_hasher.verify(password, user.password_hash if user else DUMMY_HASH)
    if user is None or not valid or not user.is_active:
        raise AppError("Invalid email or password", 401)

    return issue_tokens(db, user)


def refresh(db: Session, token: str) -> TokenResponse:
    user_id = user_repo.consume_refresh_token(db, hash_token(token))
    user = user_repo.get_by_id(db, user_id) if user_id else None
    if user is None or not user.is_active:
        raise AppError("Invalid refresh token", 401)

    return issue_tokens(db, user)


def logout(db: Session, token: str) -> None:
    user_id = user_repo.consume_refresh_token(db, hash_token(token))
    user = user_repo.get_by_id(db, user_id) if user_id else None
    if user is not None:
        user.token_version += 1
    db.commit()
