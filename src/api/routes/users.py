from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated
from sqlalchemy.orm import Session
from api import dependencies
from models import User

router = APIRouter()


@router.get("/me")
def get_profile():
    return {"user": {}}


@router.put("/me")
def update_profile():
    return {}


@router.get("/{user_id}")
def get_user(user_id: int, db: Annotated[Session, Depends(dependencies.get_db)]):
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    return user
