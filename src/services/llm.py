"""The seam where the chatbot plugs in.

Nothing here talks to a provider. This module only fixes the shape of the call
so the API layer and the model layer can be built separately:

    client = get_llm_client()                       # your client, once you register it
    reply = await client.complete(messages, model)  # returns the assistant text

To plug your own implementation in, subclass LLMClient (a provider module under
services/ is the natural place), then return an instance from get_llm_client or
override that dependency in the router/tests.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

LLMRole = Literal["system", "user", "assistant", "tool"]


@dataclass(frozen=True)
class LLMMessage:
    role: LLMRole
    content: str


class LLMClient(ABC):
    @abstractmethod
    async def complete(self, messages: list[LLMMessage], model: str) -> str:
        """Return the assistant reply for this conversation history."""


def get_llm_client() -> LLMClient:
    raise NotImplementedError(
        "No LLM client is registered yet: implement LLMClient and return it here"
    )
