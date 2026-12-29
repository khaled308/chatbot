from fastapi import FastAPI
from api.routes import auth, conversations, users, chat

app = FastAPI()

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(conversations.router, prefix="/conversations", tags=["conversation"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])


@app.get("/")
def root():
    return {"message": "Welcome to AI Chatbot API"}


@app.get("/health")
def health():
    return {"status": "ok"}
