from openai import AsyncOpenAI
from core.config import settings

client = AsyncOpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


async def generate_response(messages: list[dict[str, str]]) -> str:

    response = await client.chat.completions.create(
        model=settings.llm_model, messages=messages
    )

    return response.choices[0].message.content or ""
