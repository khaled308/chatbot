from fastapi import APIRouter, status

from api.dependencies import AdminUser, CurrentUser, DbSession
from schemas.user import PasswordChangeRequest, UserResponse, UserUpdate
from services import user as user_service

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def get_profile(user: CurrentUser):
    return user


@router.put("/me", response_model=UserResponse)
def update_profile(data: UserUpdate, db: DbSession, user: CurrentUser):
    return user_service.update_profile(db, user, data)


@router.put("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(data: PasswordChangeRequest, db: DbSession, user: CurrentUser):
    user_service.change_password(db, user, data)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: DbSession, admin: AdminUser):
    return user_service.get_user(db, user_id)
