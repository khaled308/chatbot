from fastapi import APIRouter
from schemas import chat

router = APIRouter()


@router.post("", response_model=chat.ChatResponse)
def send_message(data: chat.ChatRequest):
    return {"response": f"You said: {data.message}", "conversation_id": 1}
