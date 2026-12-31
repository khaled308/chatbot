import httpx
import openai
import pytest

from models import Conversation, Message, MessageRole
from services import chat as chat_service


def fake_stream(*parts):
    async def generate(messages):
        for part in parts:
            yield part

    return generate


def collect(client, headers, payload):
    with client.stream("POST", "/chat", json=payload, headers=headers) as response:
        body = "".join(response.iter_text())
        return response.status_code, body


def events(body):
    return [
        line.split("data: ", 1)[1]
        for line in body.splitlines()
        if line.startswith("event: ")
    ]


def test_chat_requires_auth(client, conversation):
    response = client.post(
        "/chat", json={"message": "hello", "conversation_id": conversation.id}
    )
    assert response.status_code == 401


def test_chat_rejects_unknown_conversation(client, auth_headers):
    status, _ = collect(client, auth_headers, {"message": "hello", "conversation_id": 999})
    assert status == 404


def test_chat_rejects_another_users_conversation(
    client, db, auth_headers, other_user
):
    conversation = Conversation(title="Private", user_id=other_user.id)
    db.add(conversation)
    db.commit()

    status, body = collect(
        client, auth_headers, {"message": "hello", "conversation_id": conversation.id}
    )

    assert status == 404
    assert db.query(Message).count() == 0


def test_chat_streams_and_persists_the_reply(
    client, db, auth_headers, conversation, monkeypatch
):
    monkeypatch.setattr(
        chat_service, "generate_response", fake_stream("Two tokens then: ", "a hash on the row.")
    )

    status, body = collect(
        client, auth_headers, {"message": "how do I refresh?", "conversation_id": conversation.id}
    )

    assert status == 200
    assert '"conversation_id": %d' % conversation.id in body
    assert body.count("event: token") == 2
    assert "event: done" in body

    messages = db.query(Message).order_by(Message.id).all()
    assert [message.role for message in messages] == [
        MessageRole.USER,
        MessageRole.ASSISTANT,
    ]
    assert messages[1].content == "Two tokens then: a hash on the row."


def test_chat_creates_a_conversation_when_none_is_given(
    client, db, auth_headers, user, monkeypatch
):
    monkeypatch.setattr(chat_service, "generate_response", fake_stream("ok"))

    status, body = collect(
        client, auth_headers, {"message": "  Docker compose for Postgres, how?  "}
    )

    assert status == 200
    conversations = db.query(Conversation).all()
    assert len(conversations) == 1
    assert conversations[0].title == "Docker compose for Postgres, h"
    assert len(conversations[0].title) == 30
    assert conversations[0].user_id == user.id
    assert conversations[0].id in [message.conversation_id for message in db.query(Message)]


def test_chat_saves_a_reply_longer_than_the_old_column(
    client, db, auth_headers, conversation, monkeypatch
):
    long_reply = "x" * 8000
    monkeypatch.setattr(chat_service, "generate_response", fake_stream(long_reply))

    status, body = collect(
        client, auth_headers, {"message": "long one", "conversation_id": conversation.id}
    )

    assert status == 200
    assert "event: done" in body
    assert db.query(Message).filter(Message.role == MessageRole.ASSISTANT).one().content == long_reply


def test_chat_maps_provider_errors_to_an_event(
    client, db, auth_headers, conversation, monkeypatch
):
    def boom():
        async def generate(messages):
            raise openai.AuthenticationError(
                "Incorrect API key provided",
                response=httpx.Response(
                    401, request=httpx.Request("POST", "http://provider/v1/chat/completions")
                ),
                body=None,
            )
            yield ""

        return generate

    monkeypatch.setattr(chat_service, "generate_response", boom())

    status, body = collect(
        client, auth_headers, {"message": "hello", "conversation_id": conversation.id}
    )

    assert status == 200
    assert "event: error" in body
    assert "API key" in body
    assert db.query(Message).filter(Message.role == MessageRole.ASSISTANT).count() == 0


def test_chat_rejects_an_empty_conversation_id(client, auth_headers):
    status, _ = collect(client, auth_headers, {"message": "hello", "conversation_id": 0})
    assert status == 422


def test_error_messages_cover_the_provider_failures():
    request = httpx.Request("POST", "http://provider/v1/chat/completions")
    response = httpx.Response(429, request=request)

    assert "rate limiting" in chat_service.describe_error(
        openai.RateLimitError("slow down", response=response, body=None)
    )
    assert "too long" in chat_service.describe_error(openai.APITimeoutError(request=request))
    assert "Could not reach" in chat_service.describe_error(
        openai.APIConnectionError(request=request)
    )
    assert "could not generate" in chat_service.describe_error(ValueError("boom"))
