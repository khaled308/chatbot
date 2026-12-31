from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Conversation, Message, MessageRole
from schemas.common import MessageListParams


def get_all(db: Session, conversation_id: int, params: MessageListParams):
    statement = select(Message).where(Message.conversation_id == conversation_id)

    if params.search:
        statement = statement.where(
            Message.content.icontains(params.search, autoescape=True)
        )

    return db.scalars(
        statement.order_by(Message.id).limit(params.limit).offset(params.offset)
    ).all()


def get_by_id(db: Session, conversation_id: int, message_id: int):
    statement = select(Message).where(
        Message.conversation_id == conversation_id, Message.id == message_id
    )
    return db.scalar(statement)


def get_recent(db: Session, conversation_id: int, limit: int = 30):
    statement = (
        select(Message)
        .where(
            Message.conversation_id == conversation_id,
            Message.role != MessageRole.SYSTEM,
        )
        .order_by(Message.id.desc())
        .limit(limit)
    )
    return list(reversed(db.scalars(statement).all()))


def count_user_messages_since(db: Session, user_id: int, since: datetime) -> int:
    statement = (
        select(func.count())
        .select_from(Message)
        .join(Conversation, Conversation.id == Message.conversation_id)
        .where(
            Conversation.user_id == user_id,
            Message.role == MessageRole.USER,
            Message.created_at >= since,
        )
    )
    return db.scalar(statement) or 0
