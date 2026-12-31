from typing import Literal

from pydantic import BaseModel, Field


class ListParams(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    page: int = Field(default=1, ge=1)
    search: str | None = Field(default=None, min_length=1)
    sorted_by: Literal["created_at", "updated_at"] = "created_at"

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


class MessageListParams(BaseModel):
    limit: int = Field(default=50, ge=1, le=100)
    page: int = Field(default=1, ge=1)
    search: str | None = Field(default=None, min_length=1)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit
