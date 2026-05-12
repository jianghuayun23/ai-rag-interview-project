import logging
import hashlib
import math
from collections.abc import AsyncIterator

from openai import AsyncOpenAI, OpenAI

from app.core.config import Settings

logger = logging.getLogger("token_usage")


class OpenAIGateway:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.mock = settings.mock_llm or not settings.openai_api_key
        client_kwargs = {"api_key": settings.openai_api_key or "missing-key", "base_url": settings.openai_base_url}
        self.client = None if self.mock else OpenAI(**client_kwargs)
        self.async_client = None if self.mock else AsyncOpenAI(**client_kwargs)

    def embed(self, texts: list[str]) -> list[list[float]]:
        if self.mock:
            return [self._hash_embedding(text) for text in texts]
        response = self.client.embeddings.create(model=self.settings.openai_embedding_model, input=texts)
        usage = getattr(response, "usage", None)
        if usage:
            logger.info("embedding model=%s prompt_tokens=%s total_tokens=%s", self.settings.openai_embedding_model, usage.prompt_tokens, usage.total_tokens)
        return [item.embedding for item in response.data]

    async def stream_chat(self, messages: list[dict[str, str]]) -> AsyncIterator[tuple[str, dict[str, int] | None]]:
        if self.mock:
            answer = self._mock_answer(messages)
            for token in answer.split():
                yield token + " ", None
            yield "", {"prompt_tokens": 0, "completion_tokens": len(answer.split()), "total_tokens": len(answer.split())}
            return
        stream = await self.async_client.chat.completions.create(
            model=self.settings.openai_chat_model,
            messages=messages,
            temperature=0.2,
            stream=True,
            stream_options={"include_usage": True},
        )
        async for event in stream:
            if event.usage:
                usage = {
                    "prompt_tokens": event.usage.prompt_tokens,
                    "completion_tokens": event.usage.completion_tokens,
                    "total_tokens": event.usage.total_tokens,
                }
                logger.info("chat model=%s usage=%s", self.settings.openai_chat_model, usage)
                yield "", usage
            if event.choices:
                delta = event.choices[0].delta.content
                if delta:
                    yield delta, None

    def _mock_answer(self, messages: list[dict[str, str]]) -> str:
        question = messages[-1]["content"]
        context_marker = "Retrieved resume context:\n"
        context_text = question.split(context_marker, 1)[1] if context_marker in question else question
        snippets = [line.strip() for line in context_text.splitlines() if line.strip().startswith("[")]
        insight = snippets[0] if snippets else "the resume context is limited"
        return (
            f"基于知识库中的简历内容，候选人最突出的亮点是能把 Java 后端、RAG、Chroma 和 OpenAI 串成完整闭环。"
            f" 其中最直接的证据是 {insight}。"
            f" 如果面试追问落地细节，可以重点讲 chunk strategy、top-k retrieval、prompt engineering 和 streaming response。"
        )

    def _hash_embedding(self, text: str, dims: int = 1536) -> list[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: list[float] = []
        while len(values) < dims:
            for index in range(0, len(digest), 4):
                raw = int.from_bytes(digest[index:index + 4], "big", signed=False)
                values.append((raw % 1000) / 500.0 - 1.0)
                if len(values) >= dims:
                    break
            digest = hashlib.sha256(digest).digest()
        norm = math.sqrt(sum(value * value for value in values)) or 1.0
        return [value / norm for value in values]
