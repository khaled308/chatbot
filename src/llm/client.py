from openai import AsyncOpenAI

from core.config import settings

client = AsyncOpenAI(
    api_key=settings.llm_api_key,
    base_url=settings.llm_base_url,
    timeout=60.0,
)


async def generate_response(messages: list[dict[str, str]]):
    stream = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        stream=True,
        max_tokens=settings.max_reply_tokens,
    )

    async for chunk in stream:
        if not chunk.choices:
            continue

        content = chunk.choices[0].delta.content

        if content:
            yield content
