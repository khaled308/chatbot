from fastapi import APIRouter, status

from api.dependencies import CurrentUser, DbSession
from schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from schemas.user import RegisterRequest, UserResponse
from services import auth as service

router = APIRouter()


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(data: RegisterRequest, db: DbSession):
    return service.register(db, data)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: DbSession):
    return service.login(db, data.email, data.password)


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: DbSession):
    return service.refresh(db, data.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(data: RefreshRequest, db: DbSession):
    service.logout(db, data.refresh_token)


@router.get("/me", response_model=UserResponse)
def me(user: CurrentUser):
    return user
