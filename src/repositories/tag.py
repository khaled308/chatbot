from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Tag


def get_all(db: Session, user_id: int):
    return db.scalars(
        select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
    ).all()


def get_by_id(db: Session, tag_id: int, user_id: int):
    statement = select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id)
    return db.scalar(statement)


def get_by_name(db: Session, user_id: int, name: str):
    statement = select(Tag).where(Tag.user_id == user_id, Tag.name == name)
    return db.scalar(statement)


def add(db: Session, tag: Tag):
    db.add(tag)


def delete(db: Session, tag: Tag):
    db.delete(tag)
