from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from schemas import chat
from services import chat as chat_service
from api.dependencies import CurrentUser, DbSession
from core.config import settings

router = APIRouter()


@router.post("")
async def send_message(db: DbSession, user: CurrentUser, data: chat.ChatRequest):

    conversation, context = chat_service.start_message(
        db,
        data.conversation_id,
        user.id,
        data.message,
    )

    return StreamingResponse(
        chat_service.stream_reply(conversation.id, context),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/model", response_model=chat.ChatModelResponse)
def get_model():
    return chat.ChatModelResponse(model=settings.llm_model)
