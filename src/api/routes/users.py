from fastapi import APIRouter, Path

router = APIRouter()


@router.get("/me")
def get_profile():
    return {"user": {}}


@router.put("/me")
def update_profile():
    return {}


@router.get("/{username}")
def get_user(username: str = Path(min_length=3, max_length=30)):
    return {"username": username}
