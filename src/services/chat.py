import json
import logging
from datetime import datetime, time, timezone

from sqlalchemy.orm import Session

import openai

from core.config import settings
from core.database import SessionLocal
from core.exceptions import AppError
from llm.client import generate_response
from llm.context import build_context
from llm.prompts import SYSTEM_PROMPT
from models import Conversation, Message, MessageRole
from repositories import message as message_repo
from schemas.conversation import ConversationCreate
from services import conversation as conversation_service
from services import message as message_service

logger = logging.getLogger(__name__)

TITLE_MAX_LENGTH = 30
DEFAULT_TITLE = "New chat"


def _event(name: str, data: dict) -> str:
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _title_from(message: str) -> str:
    title = " ".join(message.split())
    return title[:TITLE_MAX_LENGTH].strip() or DEFAULT_TITLE


def start_message(
    db: Session,
    conversation_id: int | None,
    user_id: int,
    content: str,
) -> tuple[Conversation, list[dict[str, str]]]:
    """Ownership check, the user's message and the model context, before streaming.

    Everything that can fail with a normal HTTP status happens here, so a bad
    conversation id never reaches the stream and leaves a half-open 200 response.
    """
    if settings.daily_message_limit > 0:
        start_of_day = datetime.combine(
            datetime.now(timezone.utc).date(), time.min, tzinfo=timezone.utc
        )
        used = message_repo.count_user_messages_since(db, user_id, start_of_day)
        if used >= settings.daily_message_limit:
            raise AppError(
                f"Daily message limit reached ({settings.daily_message_limit} messages). "
                "Try again tomorrow.",
                429,
            )

    if conversation_id is None:
        conversation = conversation_service.create_conversation(
            db, ConversationCreate(title=_title_from(content)), user_id
        )
    else:
        conversation = conversation_service.get_conversation(
            db, conversation_id, user_id
        )

    message_service.create_message(db, conversation, MessageRole.USER, content)

    history = message_repo.get_recent(db, conversation.id)
    return conversation, build_context(history, SYSTEM_PROMPT)


def save_reply(conversation_id: int, content: str) -> Message:
    """Persist the assistant reply in its own session.

    The request session is already closed while the stream runs, and holding its
    connection for the length of a generation would tie up the pool.
    """
    with SessionLocal() as db:
        conversation = db.get(Conversation, conversation_id)
        if conversation is None:
            raise LookupError(f"conversation {conversation_id} no longer exists")
        return message_service.create_message(
            db, conversation, MessageRole.ASSISTANT, content
        )


def describe_error(exc: Exception) -> str:
    if isinstance(exc, openai.APITimeoutError):
        return "The model took too long to answer. Try again."
    if isinstance(exc, openai.AuthenticationError):
        return "The model provider rejected the API key."
    if isinstance(exc, openai.RateLimitError):
        return "The model provider is rate limiting requests. Try again in a moment."
    if isinstance(exc, openai.APIConnectionError):
        return "Could not reach the model provider."
    if isinstance(exc, openai.BadRequestError):
        return "The model provider rejected the request."
    return "The model could not generate a reply."


async def stream_reply(conversation_id: int, context: list[dict[str, str]]):
    full_response = ""
    completed = False

    try:
        yield _event("meta", {"conversation_id": conversation_id})

        async for chunk in generate_response(context):
            full_response += chunk
            yield _event("token", {"content": chunk})

        completed = True

    except Exception as exc:
        logger.exception("Streaming failed for conversation %s", conversation_id)
        yield _event("error", {"message": describe_error(exc)})
        return

    finally:
        # A client that closes the tab mid-answer, or a provider that dies
        # half-way, still leaves the part of the reply the user already read.
        if not completed and full_response.strip():
            try:
                save_reply(conversation_id, full_response)
            except Exception:
                logger.exception("Could not save a partial reply")

    if not full_response.strip():
        yield _event("error", {"message": "The model returned an empty reply."})
        return

    try:
        message = save_reply(conversation_id, full_response)
    except Exception:
        logger.exception("Could not save the reply for conversation %s", conversation_id)
        yield _event("error", {"message": "The reply could not be saved."})
        return

    yield _event(
        "done",
        {
            "message_id": message.id,
            "conversation_id": conversation_id,
            "content": full_response,
        },
    )
