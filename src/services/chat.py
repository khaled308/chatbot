import json

from sqlalchemy.orm import Session

from llm.client import generate_response
from llm.context import build_context
from llm.prompts import SYSTEM_PROMPT
from models import MessageRole
from repositories import message as message_repo
from services import conversation as conversation_service
from services import message as message_service


async def send_message(
    db: Session,
    conversation_id: int,
    user_id: int,
    content: str,
):
    conversation = conversation_service.get_conversation(db, conversation_id, user_id)

    message_service.create_message(db, conversation, MessageRole.USER, content)

    history = message_repo.get_recent(db, conversation.id)
    context = build_context(history, SYSTEM_PROMPT)

    full_response = ""

    try:
        async for chunk in generate_response(context):
            full_response += chunk

            yield f"event: token\ndata: {json.dumps({'content': chunk})}\n\n"

        message = message_service.create_message(
            db,
            conversation,
            MessageRole.ASSISTANT,
            full_response,
        )

        yield f"event: done\ndata: {json.dumps({'message_id': message.id})}\n\n"

    except Exception:
        yield f"event: error\ndata: {json.dumps({'message': 'Generation failed'})}\n\n"
