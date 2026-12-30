from sqlalchemy import Table, Column, ForeignKey
from core import database

conversation_tags = Table(
    "conversation_tags",
    database.Base.metadata,
    Column("conversation_id", ForeignKey("conversations.id"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)
