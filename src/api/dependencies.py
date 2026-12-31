from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from core.database import SessionLocal
from core.security import decode_token
from models import User, UserRole
from repositories import user as user_repo

bearer_scheme = HTTPBearer()


def get_db():
    with SessionLocal() as db:
        yield db


DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: DbSession,
) -> User:
    claims = decode_token(credentials.credentials, "access")
    user = user_repo.get_by_id(db, claims.user_id) if claims else None
    if (
        user is None
        or not user.is_active
        or claims.token_version != user.token_version
    ):
        raise HTTPException(
            401, "Invalid or expired token", {"WWW-Authenticate": "Bearer"}
        )
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_user_id(user: CurrentUser) -> int:
    return user.id


CurrentUserId = Annotated[int, Depends(get_current_user_id)]


def require_admin(user: CurrentUser) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(403, "Admin access required")
    return user


AdminUser = Annotated[User, Depends(require_admin)]
