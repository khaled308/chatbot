from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from models import MessageRole


class MessageCreateRequest(BaseModel):
    content: str = Field(min_length=2)


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    role: MessageRole
    content: str
    created_at: datetime
