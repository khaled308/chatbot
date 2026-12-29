from fastapi import APIRouter

router = APIRouter()


@router.post("/register")
def register():
    return {"status": "ok"}


@router.post("/login")
def login():
    return {"status": "ok"}
