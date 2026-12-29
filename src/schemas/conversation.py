from pydantic import BaseModel


class ConversationResponse(BaseModel):
    id: int
    title: str
    user_id: int
    is_archived: bool
