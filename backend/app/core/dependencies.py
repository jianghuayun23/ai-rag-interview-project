from functools import lru_cache

from app.application.chunking import ResumeChunker
from app.application.ingestion_service import IngestionService
from app.application.rag_service import RagService
from app.core.config import get_settings
from app.infrastructure.chroma_store import ChromaVectorStore
from app.infrastructure.openai_gateway import OpenAIGateway
from app.infrastructure.pdf_loader import PdfTextLoader


@lru_cache
def openai_gateway() -> OpenAIGateway:
    return OpenAIGateway(get_settings())


@lru_cache
def vector_store() -> ChromaVectorStore:
    return ChromaVectorStore(get_settings(), openai_gateway())


def ingestion_service() -> IngestionService:
    settings = get_settings()
    return IngestionService(
        settings=settings,
        chunker=ResumeChunker(settings.chunk_size, settings.chunk_overlap),
        pdf_loader=PdfTextLoader(),
        vector_store=vector_store(),
    )


def rag_service() -> RagService:
    return RagService(get_settings(), vector_store(), openai_gateway())
