from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from models import User


def get_by_id(db: Session, user_id: int):
    return db.get(User, user_id)


def get_by_email(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email))


def consume_refresh_token(db: Session, token_hash: str) -> int | None:
    """Clear a valid token and return its user id, in one query."""
    return db.scalar(
        update(User)
        .where(
            User.refresh_token_hash == token_hash,
            User.refresh_token_expires_at > func.now(),
        )
        .values(refresh_token_hash=None, refresh_token_expires_at=None)
        .returning(User.id)
    )
