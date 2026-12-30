from sqlalchemy import select
from fastapi import APIRouter, Path, Query, status, Depends
from sqlalchemy.orm import Session
from typing import Literal
from schemas import conversation
from api import dependencies
from models import User

router = APIRouter()


@router.get("")
def get_conversations(
    limit: int = Query(default=10, ge=1, le=100),
    page: int = Query(default=1, ge=1),
    search: str | None = Query(default=None, min_length=1),
    sorted_by: Literal["created_at", "updated_at"] = "created_at",
    db: Session = Depends(dependencies.get_db),
):
    statement = select(User)
    result = db.execute(statement)
    conversations = result.scalars().all()

    return {
        "limit": limit,
        "page": page,
        "search": search,
        "sorted_by": sorted_by,
        "conversations": conversations,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_conversation():
    return {}


@router.get("/{conversation_id}", response_model=conversation.ConversationResponse)
def get_conversation(conversation_id: int = Path(gt=0)):
    return {
        "id": conversation_id,
        "title": "My first conversation",
        "user_id": 1,
        "is_archived": False,
        "internal_data": "should not be returned",
    }


@router.delete("{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: int):
    return


@router.get("{conversation_id}/messages/{message_id}")
def get_message(conversation_id: int = Path(gt=0), message_id: int = Path(gt=0)):
    return {"conversation_id": conversation_id, "message_id": message_id}
