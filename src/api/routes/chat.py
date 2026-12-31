from fastapi import APIRouter
from schemas import chat
from services import chat as chat_service
from api.dependencies import CurrentUser, DbSession

router = APIRouter()


@router.post("")
async def send_message(db: DbSession, user: CurrentUser, data: chat.ChatRequest):

    response = await chat_service.send_message(
        db, data.conversation_id, user.id, data.message
    )
    return response
