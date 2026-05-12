import chromadb

from app.core.config import Settings
from app.domain.models import RetrievedChunk, TextChunk
from app.infrastructure.openai_gateway import OpenAIGateway


class ChromaVectorStore:
    def __init__(self, settings: Settings, openai_gateway: OpenAIGateway) -> None:
        self.settings = settings
        self.openai = openai_gateway
        self.client = chromadb.PersistentClient(path=settings.chroma_path)
        self.collection = self.client.get_or_create_collection(name=settings.collection_name, metadata={"hnsw:space": "cosine"})

    def upsert_chunks(self, chunks: list[TextChunk]) -> None:
        if not chunks:
            return
        embeddings = self.openai.embed([chunk.content for chunk in chunks])
        self.collection.upsert(
            ids=[chunk.id for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk.content for chunk in chunks],
            metadatas=[
                {
                    **chunk.metadata,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                }
                for chunk in chunks
            ],
        )

    def search(self, question: str, top_k: int) -> list[RetrievedChunk]:
        embedding = self.openai.embed([question])[0]
        result = self.collection.query(query_embeddings=[embedding], n_results=top_k, include=["documents", "metadatas", "distances"])
        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        chunks: list[RetrievedChunk] = []
        for chunk_id, content, metadata, distance in zip(ids, documents, metadatas, distances, strict=False):
            score = max(0.0, 1.0 - float(distance))
            chunks.append(
                RetrievedChunk(
                    chunk_id=chunk_id,
                    document_id=str(metadata.get("document_id", "")),
                    chunk_index=int(metadata.get("chunk_index", 0)),
                    content=content,
                    score=score,
                    metadata=dict(metadata),
                )
            )
        return chunks

    def count(self) -> int:
        return self.collection.count()
