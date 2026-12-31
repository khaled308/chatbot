from models import Message, MessageRole

CHARS_PER_TOKEN = 2


def estimate_tokens(text: str) -> int:
    return len(text) // CHARS_PER_TOKEN + 4


def build_context(
    messages: list[Message], system_prompt: str, max_tokens: int = 4000
) -> list[dict[str, str]]:
    used = estimate_tokens(system_prompt)
    window: list[Message] = []

    for message in reversed(messages):
        cost = estimate_tokens(message.content)
        if window and used + cost > max_tokens:
            break
        window.append(message)
        used += cost

    window.reverse()

    while window and window[0].role != MessageRole.USER:
        window.pop(0)

    return [{"role": "system", "content": system_prompt}] + [
        {"role": m.role.value, "content": m.content} for m in window
    ]
