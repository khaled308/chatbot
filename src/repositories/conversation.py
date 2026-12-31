from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Conversation, Message
from repositories.common import apply_list_params
from schemas.common import ListParams


def get_all(db: Session, user_id: int, params: ListParams):
    statement = select(Conversation).where(Conversation.user_id == user_id)
    statement = apply_list_params(statement, Conversation, params, Conversation.title)
    return db.scalars(statement).all()


def get_previews(db: Session, conversation_ids: list[int]) -> dict[int, str]:
    """The newest message of each conversation, for the sidebar."""
    if not conversation_ids:
        return {}

    ranked = (
        select(
            Message.conversation_id,
            Message.content,
            func.row_number()
            .over(
                partition_by=Message.conversation_id,
                order_by=Message.id.desc(),
            )
            .label("position"),
        )
        .where(Message.conversation_id.in_(conversation_ids))
        .subquery()
    )

    rows = db.execute(
        select(ranked.c.conversation_id, ranked.c.content).where(
            ranked.c.position == 1
        )
    ).all()

    return {conversation_id: content for conversation_id, content in rows}


def get_by_id(db: Session, user_id: int, conversation_id: int):
    statement = select(Conversation).where(
        Conversation.user_id == user_id, Conversation.id == conversation_id
    )
    return db.scalar(statement)


def add(db: Session, conversation: Conversation):
    db.add(conversation)


def delete(db: Session, conversation: Conversation):
    db.delete(conversation)
