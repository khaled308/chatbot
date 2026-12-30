from sqlalchemy import func
from sqlalchemy.orm import Session

from models import Conversation, Message, MessageRole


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
