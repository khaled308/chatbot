from sqlalchemy.orm import Session

from core.exceptions import NotFoundError
from models import User
from repositories import user as repo
from schemas.user import UserUpdate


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
