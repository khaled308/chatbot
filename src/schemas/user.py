from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

from models import UserRole


class RegisterRequest(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=30)
    ]
    email: Annotated[EmailStr, AfterValidator(str.lower), Field(max_length=255)]
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: UserRole


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserUpdate(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=30)
    ]
