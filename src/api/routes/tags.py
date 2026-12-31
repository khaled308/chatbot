from fastapi import APIRouter, Path, status

from api.dependencies import CurrentUser, DbSession
from schemas.tag import TagCreate, TagResponse
from services import tag as tag_service

router = APIRouter()


@router.get("", response_model=list[TagResponse])
def list_tags(db: DbSession, user: CurrentUser):
    return tag_service.list_tags(db, user.id)


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag(data: TagCreate, db: DbSession, user: CurrentUser):
    return tag_service.create_tag(db, data, user.id)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(db: DbSession, user: CurrentUser, tag_id: int = Path(gt=0)):
    tag_service.delete_tag(db, tag_id, user.id)
