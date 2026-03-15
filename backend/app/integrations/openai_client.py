from __future__ import annotations

import logging
from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_openai_client() -> AsyncOpenAI:
    return AsyncOpenAI(
        api_key=settings.euri_api_key,
        base_url=settings.euri_base_url,
    )


async def chat_completion(
    messages: list[dict],
    model: str = None,
    temperature: float = None,
    max_tokens: int = None,
) -> str:
    client = get_openai_client()
    response = await client.chat.completions.create(
        model=model or settings.default_model,
        messages=messages,
        temperature=temperature if temperature is not None else settings.default_temperature,
        max_tokens=max_tokens or settings.default_max_tokens,
    )
    return response.choices[0].message.content


async def generate_embedding(text: str) -> list[float]:
    client = get_openai_client()
    response = await client.embeddings.create(
        model=settings.euri_embedding_model,
        input=text,
    )
    return response.data[0].embedding


async def chat_completion_stream(
    messages: list[dict],
    model: str = None,
    temperature: float = None,
) -> AsyncGenerator[str, None]:
    client = get_openai_client()
    stream = await client.chat.completions.create(
        model=model or settings.default_model,
        messages=messages,
        temperature=temperature if temperature is not None else settings.default_temperature,
        stream=True,
    )
    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
