from pydantic import BaseModel, Field


class Attachment(BaseModel):
    filename: str
    file_type: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    conversation_id: int | None = Field(default=None, ge=1)
    model: str = Field(default="default")
    attachment: Attachment | None = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: int


class ChatModelResponse(BaseModel):
    model: str
