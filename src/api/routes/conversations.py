from fastapi import APIRouter, Path, Query, status
from typing import Annotated
from schemas import conversation
from schemas.common import ListParams, MessageListParams
from schemas.message import MessageCreateRequest, MessageResponse
from schemas.tag import TagResponse
from api.dependencies import CurrentUser, DbSession
from models import MessageRole
from services import conversation as conversation_service
from services import message as message_service
from services import tag as tag_service

router = APIRouter()


@router.get("", response_model=list[conversation.ConversationResponse])
def list_conversations(
    db: DbSession,
    user: CurrentUser,
    params: Annotated[ListParams, Query()],
):
    return conversation_service.list_conversations(db, user.id, params)


@router.post(
    "",
    response_model=conversation.ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    data: conversation.ConversationCreate,
    db: DbSession,
    user: CurrentUser,
):
    return conversation_service.create_conversation(db, data, user.id)


@router.get("/{conversation_id}", response_model=conversation.ConversationResponse)
def get_conversation(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
):
    return conversation_service.get_conversation(db, conversation_id, user.id)


@router.put("/{conversation_id}", response_model=conversation.ConversationResponse)
def update_conversation(
    data: conversation.ConversationUpdate,
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
):
    return conversation_service.update_conversation(db, conversation_id, user.id, data)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
):
    conversation_service.delete_conversation(db, conversation_id, user.id)


@router.get(
    "/{conversation_id}/messages", response_model=list[MessageResponse]
)
def list_messages(
    db: DbSession,
    user: CurrentUser,
    params: Annotated[MessageListParams, Query()],
    conversation_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    return message_service.list_messages(db, conversation.id, params)


@router.get(
    "/{conversation_id}/messages/{message_id}", response_model=MessageResponse
)
def get_message(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
    message_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    return message_service.get_message(db, conversation.id, message_id)


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_message(
    data: MessageCreateRequest,
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    return message_service.create_message(
        db, conversation, MessageRole.USER, data.content
    )


@router.get("/{conversation_id}/tags", response_model=list[TagResponse])
def list_conversation_tags(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    return tag_service.list_conversation_tags(conversation)


@router.post("/{conversation_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def attach_tag(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
    tag_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    tag_service.attach_tag(db, conversation, tag_id, user.id)


@router.delete(
    "/{conversation_id}/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT
)
def detach_tag(
    db: DbSession,
    user: CurrentUser,
    conversation_id: int = Path(gt=0),
    tag_id: int = Path(gt=0),
):
    conversation = conversation_service.get_conversation(db, conversation_id, user.id)
    tag_service.detach_tag(db, conversation, tag_id, user.id)
