from fastapi import APIRouter, Path, Query, status, Depends
from sqlalchemy.orm import Session
from typing import Annotated
from schemas import conversation
from api import dependencies
from schemas.message import MessageCreateRequest
from schemas.common import ListParams
from models import MessageRole
from services import conversation as conversation_service
from services import message as message_service

router = APIRouter()


@router.get("", response_model=list[conversation.ConversationResponse])
def list_conversations(
    db: Annotated[Session, Depends(dependencies.get_db)],
    user_id: int,
    params: Annotated[ListParams, Query()],
):
    return conversation_service.list_conversations(db, user_id, params)


@router.post(
    "",
    response_model=conversation.ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    data: conversation.ConversationCreate,
    db: Annotated[Session, Depends(dependencies.get_db)],
    user_id: int,
):
    return conversation_service.create_conversation(db, data, user_id)


@router.get("/{conversation_id}", response_model=conversation.ConversationResponse)
def get_conversation(
    db: Annotated[Session, Depends(dependencies.get_db)],
    conversation_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, 1)
    return conversation


@router.delete("{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    db: Annotated[Session, Depends(dependencies.get_db)], conversation_id: int
):
    conversation_service.delete_conversation(db, conversation_id, 1)


@router.get("{conversation_id}/messages/{message_id}")
def get_message(conversation_id: int = Path(gt=0), message_id: int = Path(gt=0)):
    return {"conversation_id": conversation_id, "message_id": message_id}


@router.post("{conversation_id}/messages/", status_code=status.HTTP_201_CREATED)
def create_message(
    data: MessageCreateRequest,
    db: Annotated[Session, Depends(dependencies.get_db)],
    conversation_id: int = Path(ge=1),
):
    conversation = conversation_service.get_conversation(db, conversation_id, 2)
    return message_service.create_message(
        db, conversation, MessageRole.USER, data.content
    )
