from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core import database
from models import associations


class Tag(database.Base):
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_tags_user_id_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(30), nullable=False)

    user: Mapped["User"] = relationship()

    conversations: Mapped[list["Conversation"]] = relationship(
        secondary=associations.conversation_tags, back_populates="tags"
    )
