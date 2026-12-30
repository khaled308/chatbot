from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core import database
from models import associations


class Tag(database.Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)

    conversations: Mapped[list["Conversation"]] = relationship(
        secondary=associations.conversation_tags, back_populates="tags"
    )
