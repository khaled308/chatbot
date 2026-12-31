from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.exceptions import AppError, NotFoundError
from models import Conversation, Tag
from repositories import tag as repo
from schemas.tag import TagCreate


def create_tag(db: Session, data: TagCreate, user_id: int) -> Tag:
    if repo.get_by_name(db, user_id, data.name):
        raise AppError("Tag already exists", 409)

    tag = Tag(name=data.name, user_id=user_id)
    repo.add(db, tag)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError("Tag already exists", 409)

    db.refresh(tag)
    return tag


def list_tags(db: Session, user_id: int) -> list[Tag]:
    return repo.get_all(db, user_id)


def get_tag(db: Session, tag_id: int, user_id: int) -> Tag:
    tag = repo.get_by_id(db, tag_id, user_id)
    if tag is None:
        raise NotFoundError(f"/tag/{tag_id}")
    return tag


def delete_tag(db: Session, tag_id: int, user_id: int) -> None:
    tag = get_tag(db, tag_id, user_id)
    repo.delete(db, tag)
    db.commit()


def list_conversation_tags(conversation: Conversation) -> list[Tag]:
    return conversation.tags


def attach_tag(db: Session, conversation: Conversation, tag_id: int, user_id: int):
    tag = get_tag(db, tag_id, user_id)
    if tag not in conversation.tags:
        conversation.tags.append(tag)
        db.commit()
    return tag


def detach_tag(db: Session, conversation: Conversation, tag_id: int, user_id: int):
    tag = get_tag(db, tag_id, user_id)
    if tag not in conversation.tags:
        raise NotFoundError(f"/conversation/{conversation.id}/tags/{tag_id}")
    conversation.tags.remove(tag)
    db.commit()
