from llm.context import build_context, estimate_tokens
from models import Message, MessageRole

SYSTEM = "You are a helpful AI assistant."


def message(role, content, message_id):
    return Message(id=message_id, conversation_id=1, role=role, content=content)


def test_context_keeps_the_newest_messages_in_order():
    history = [
        message(MessageRole.USER, "first question", 1),
        message(MessageRole.ASSISTANT, "first answer", 2),
        message(MessageRole.USER, "second question", 3),
    ]

    context = build_context(history, SYSTEM, max_tokens=1000)

    assert context[0] == {"role": "system", "content": SYSTEM}
    assert [item["content"] for item in context[1:]] == [
        "first question",
        "first answer",
        "second question",
    ]


def test_context_drops_the_oldest_messages_first():
    history = [
        message(MessageRole.USER, "a" * 200, 1),
        message(MessageRole.ASSISTANT, "b" * 200, 2),
        message(MessageRole.USER, "newest question", 3),
    ]
    budget = estimate_tokens(SYSTEM) + estimate_tokens("newest question") + 10

    context = build_context(history, SYSTEM, max_tokens=budget)

    assert [item["content"] for item in context[1:]] == ["newest question"]


def test_context_always_keeps_the_newest_message_even_if_it_is_huge():
    history = [message(MessageRole.USER, "z" * 10000, 1)]

    context = build_context(history, SYSTEM, max_tokens=10)

    assert len(context) == 2
    assert context[1]["content"] == "z" * 10000


def test_context_starts_with_a_user_message():
    history = [
        message(MessageRole.ASSISTANT, "an answer with no question", 1),
        message(MessageRole.USER, "question", 2),
        message(MessageRole.ASSISTANT, "answer", 3),
        message(MessageRole.USER, "follow up", 4),
    ]

    context = build_context(history, SYSTEM, max_tokens=1000)

    assert [item["role"] for item in context[1:]] == ["user", "assistant", "user"]
