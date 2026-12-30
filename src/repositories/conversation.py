from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Conversation
from repositories.common import apply_list_params
from schemas.common import ListParams


def get_all(db: Session, user_id: int, params: ListParams):
    statement = select(Conversation).where(Conversation.user_id == user_id)
    statement = apply_list_params(statement, Conversation, params, Conversation.title)
    return db.scalars(statement).all()


def get_by_id(db: Session, user_id: int, conversation_id: int):
    statement = select(Conversation).where(
        Conversation.user_id == user_id, Conversation.id == conversation_id
    )
    return db.scalar(statement)


def add(db: Session, conversation: Conversation):
    db.add(conversation)


def delete(db: Session, conversation: Conversation):
    db.delete(conversation)
