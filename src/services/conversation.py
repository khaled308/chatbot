from sqlalchemy.orm import Session
from models import Conversation
from repositories import conversation as repo
from core.exceptions import NotFoundError
from schemas.conversation import ConversationCreate, ConversationResponse
from schemas.common import ListParams


def list_conversations(
    db: Session, user_id: int, params: ListParams
) -> list[ConversationResponse]:
    conversations = repo.get_all(db, user_id, params)
    previews = repo.get_previews(db, [conversation.id for conversation in conversations])

    return [
        ConversationResponse(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            preview=previews.get(conversation.id),
        )
        for conversation in conversations
    ]


def get_conversation(db: Session, conversation_id: int, user_id: int):
    conversation = repo.get_by_id(db, user_id, conversation_id)
    if conversation is None:
        raise NotFoundError(f"/conversation/{conversation_id}")
    return conversation


def delete_conversation(db: Session, conversation_id: int, user_id: int):
    conversation = get_conversation(db, conversation_id, user_id)
    repo.delete(db, conversation)
    db.commit()


def update_conversation(
    db: Session, conversation_id: int, user_id: int, data: ConversationCreate
):
    conversation = get_conversation(db, conversation_id, user_id)
    conversation.title = data.title
    db.commit()
    db.refresh(conversation)
    return conversation


def create_conversation(db: Session, data: ConversationCreate, user_id: int):
    conversation = Conversation(title=data.title, user_id=user_id)
    repo.add(db, conversation)
    db.commit()
    db.refresh(conversation)
    return conversation
