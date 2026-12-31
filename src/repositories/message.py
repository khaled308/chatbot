from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Message
from schemas.common import MessageListParams


def get_all(db: Session, conversation_id: int, params: MessageListParams):
    statement = select(Message).where(Message.conversation_id == conversation_id)

    if params.search:
        statement = statement.where(
            Message.content.icontains(params.search, autoescape=True)
        )

    return (
        db.scalars(
            statement.order_by(Message.id).limit(params.limit).offset(params.offset)
        ).all()
    )


def get_by_id(db: Session, conversation_id: int, message_id: int):
    statement = select(Message).where(
        Message.conversation_id == conversation_id, Message.id == message_id
    )
    return db.scalar(statement)
