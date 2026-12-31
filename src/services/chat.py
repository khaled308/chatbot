from sqlalchemy.orm import Session

from llm.client import generate_response
from llm.context import build_context
from llm.prompts import SYSTEM_PROMPT
from models import MessageRole
from repositories import message as message_repo
from services import conversation as conversation_service
from services import message as message_service


async def send_message(db: Session, conversation_id: int, user_id: int, content: str):
    conversation = conversation_service.get_conversation(db, conversation_id, user_id)

    message_service.create_message(db, conversation, MessageRole.USER, content)

    history = message_repo.get_recent(db, conversation.id)
    reply = await generate_response(build_context(history, SYSTEM_PROMPT))

    return message_service.create_message(
        db, conversation, MessageRole.ASSISTANT, reply
    )
