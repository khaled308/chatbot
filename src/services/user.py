from sqlalchemy.orm import Session

from core.exceptions import AppError, NotFoundError
from core.security import password_hasher
from models import User
from repositories import user as repo
from schemas.user import PasswordChangeRequest, UserUpdate


def get_user(db: Session, user_id: int) -> User:
    user = repo.get_by_id(db, user_id)
    if user is None:
        raise NotFoundError(f"/user/{user_id}")
    return user


def update_profile(db: Session, user: User, data: UserUpdate) -> User:
    user.name = data.name
    db.commit()
    db.refresh(user)
    return user


def change_password(db: Session, user: User, data: PasswordChangeRequest) -> None:
    if not password_hasher.verify(data.current_password, user.password_hash):
        raise AppError("Current password is incorrect", 400)

    user.password_hash = password_hasher.hash(data.new_password)
    user.token_version += 1
    user.refresh_token_hash = None
    user.refresh_token_expires_at = None
    db.commit()
