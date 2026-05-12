import json
from collections.abc import AsyncIterator

from app.core.config import Settings
from app.domain.models import RetrievedChunk
from app.infrastructure.chroma_store import ChromaVectorStore
from app.infrastructure.openai_gateway import OpenAIGateway


class RagService:
    def __init__(self, settings: Settings, vector_store: ChromaVectorStore, openai_gateway: OpenAIGateway) -> None:
        self.settings = settings
        self.vector_store = vector_store
        self.openai = openai_gateway

    async def answer_stream(self, question: str, top_k: int | None = None) -> AsyncIterator[str]:
        k = top_k or self.settings.retrieval_top_k
        retrieved = self.vector_store.search(question, k)
        citations = [self._citation(index + 1, chunk) for index, chunk in enumerate(retrieved)]
        yield self._sse("contexts", {"contexts": citations, "top_k": k})
        messages = self._messages(question, retrieved)
        answer_parts: list[str] = []
        usage: dict[str, int] | None = None
        async for token, token_usage in self.openai.stream_chat(messages):
            if token_usage:
                usage = token_usage
            if token:
                answer_parts.append(token)
                yield self._sse("token", {"token": token})
        final_answer = "".join(answer_parts)
        if retrieved and "[1]" not in final_answer:
            yield self._sse("token", {"token": " [1]"})
        yield self._sse("done", {"answer": final_answer, "contexts": citations, "usage": usage or {}})

    def _messages(self, question: str, chunks: list[RetrievedChunk]) -> list[dict[str, str]]:
        context = self._inject_context(chunks)
        system = (
            "You are an AI resume knowledge base assistant for Java backend and AI interviews. "
            "Answer only from the provided resume context. If context is insufficient, say so clearly. "
            "Cite supporting chunks with [1], [2]. Do not invent projects, employers, numbers, or dates."
        )
        user = f"""Question:
{question}

Retrieved resume context:
{context}

Answer requirements:
- Start with a direct answer.
- Use concise interview-ready language.
- Cite facts using chunk numbers.
- If the resume does not contain the answer, say the knowledge base does not provide enough evidence.
"""
        return [{"role": "system", "content": system}, {"role": "user", "content": user}]

    def _inject_context(self, chunks: list[RetrievedChunk]) -> str:
        if not chunks:
            return "NO_RELEVANT_CONTEXT"
        blocks = []
        for index, chunk in enumerate(chunks, start=1):
            blocks.append(
                f"[{index}] score={chunk.score:.3f} section={chunk.metadata.get('section', 'resume')}\n{chunk.content}"
            )
        return "\n\n".join(blocks)

    def _citation(self, rank: int, chunk: RetrievedChunk) -> dict:
        return {
            "rank": rank,
            "chunk_id": chunk.chunk_id,
            "document_id": chunk.document_id,
            "chunk_index": chunk.chunk_index,
            "score": round(chunk.score, 4),
            "section": chunk.metadata.get("section", "resume"),
            "snippet": chunk.content[:520].replace("\n", " "),
        }

    def _sse(self, event: str, payload: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
