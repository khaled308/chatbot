import pytest

from core.config import settings
from services import chat as chat_service


def fake_stream(*parts):
    async def generate(messages):
        for part in parts:
            yield part

    return generate


def send(client, headers, conversation_id, message):
    with client.stream(
        "POST",
        "/chat",
        json={"message": message, "conversation_id": conversation_id},
        headers=headers,
    ) as response:
        body = "".join(response.iter_text())
        return response.status_code, body


def test_a_user_is_cut_off_after_the_daily_limit(
    client, auth_headers, conversation, monkeypatch
):
    monkeypatch.setattr(chat_service, "generate_response", fake_stream("ok"))
    monkeypatch.setattr(settings, "daily_message_limit", 2)

    first = send(client, auth_headers, conversation.id, "one")
    second = send(client, auth_headers, conversation.id, "two")
    third = send(client, auth_headers, conversation.id, "three")

    assert first[0] == 200
    assert second[0] == 200
    assert third[0] == 429
    assert "Daily message limit reached (2 messages)" in third[1]


def test_no_limit_when_the_setting_is_zero(
    client, auth_headers, conversation, monkeypatch
):
    monkeypatch.setattr(chat_service, "generate_response", fake_stream("ok"))
    monkeypatch.setattr(settings, "daily_message_limit", 0)

    for index in range(3):
        assert send(client, auth_headers, conversation.id, f"m{index}")[0] == 200


def test_the_reply_token_ceiling_is_passed_to_the_provider(monkeypatch):
    import llm.client as llm_client

    captured = {}

    class FakeCompletions:
        async def create(self, **kwargs):
            captured.update(kwargs)

            async def empty():
                return
                yield

            return empty()

    class FakeClient:
        chat = type("C", (), {"completions": FakeCompletions()})()

    monkeypatch.setattr(llm_client, "client", FakeClient())
    monkeypatch.setattr(settings, "max_reply_tokens", 500)

    import asyncio

    async def drain():
        async for _ in llm_client.generate_response([{"role": "user", "content": "hi"}]):
            pass

    asyncio.run(drain())
    assert captured["max_tokens"] == 500
