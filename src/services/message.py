from sqlalchemy import func
from sqlalchemy.orm import Session

from core.exceptions import NotFoundError
from models import Conversation, Message, MessageRole
from repositories import message as repo
from schemas.common import MessageListParams


def create_message(
    db: Session, conversation: Conversation, role: MessageRole, content: str
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        role=role,
        content=content,
    )
    db.add(message)
    conversation.updated_at = func.now()
    db.commit()
    db.refresh(message)
    return message


def list_messages(
    db: Session, conversation_id: int, params: MessageListParams
) -> list[Message]:
    return repo.get_all(db, conversation_id, params)


def get_message(db: Session, conversation_id: int, message_id: int) -> Message:
    message = repo.get_by_id(db, conversation_id, message_id)
    if message is None:
        raise NotFoundError(f"/conversation/{conversation_id}/messages/{message_id}")
    return message
