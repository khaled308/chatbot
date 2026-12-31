from sqlalchemy import select

from core.database import SessionLocal
from models import Conversation, Tag, User, UserRole
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

USERS = [
    ("Admin", "admin@example.com", "admin12345", UserRole.ADMIN),
    ("Khaled", "khaled@example.com", "user12345", UserRole.USER),
]

TAGS = ["python", "fastapi", "docker"]

CONVERSATIONS = [
    ("khaled@example.com", "Learning FastAPI", ["python", "fastapi"]),
    ("khaled@example.com", "Docker setup", ["docker"]),
    ("admin@example.com", "Admin test chat", ["python"]),
]


def seed():
    with SessionLocal() as db, db.begin():
        users = {}
        for name, email, password, role in USERS:
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(
                    name=name,
                    email=email,
                    password_hash=password_hash.hash(password),
                    role=role,
                )
                db.add(user)
            users[email] = user

        db.flush()  # gives new users their ids

        tags = {}
        for email, user in users.items():
            for name in TAGS:
                tag = db.scalar(
                    select(Tag)
                    .where(Tag.user_id == user.id, Tag.name == name)
                    .limit(1)
                )
                if tag is None:
                    tag = Tag(name=name, user_id=user.id)
                    db.add(tag)
                tags[(email, name)] = tag

        for email, title, tag_names in CONVERSATIONS:
            user = users[email]
            exists = db.scalar(
                select(Conversation.id)
                .where(Conversation.user_id == user.id, Conversation.title == title)
                .limit(1)
            )
            if exists is None:
                db.add(
                    Conversation(
                        title=title,
                        user=user,
                        tags=[tags[(email, n)] for n in tag_names],
                    )
                )

    print("Seed completed")


if __name__ == "__main__":
    seed()
