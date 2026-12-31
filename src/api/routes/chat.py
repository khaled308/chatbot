from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from schemas import chat
from services import chat as chat_service
from api.dependencies import CurrentUser, DbSession

router = APIRouter()


@router.post("")
async def send_message(db: DbSession, user: CurrentUser, data: chat.ChatRequest):

    return StreamingResponse(
        chat_service.send_message(
            db,
            data.conversation_id,
            user.id,
            data.message,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
