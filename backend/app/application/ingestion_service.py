from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.application.chunking import ResumeChunker
from app.core.config import Settings
from app.domain.models import ResumeDocument
from app.infrastructure.chroma_store import ChromaVectorStore
from app.infrastructure.pdf_loader import PdfTextLoader


class IngestionService:
    def __init__(self, settings: Settings, chunker: ResumeChunker, pdf_loader: PdfTextLoader, vector_store: ChromaVectorStore) -> None:
        self.settings = settings
        self.chunker = chunker
        self.pdf_loader = pdf_loader
        self.vector_store = vector_store

    async def ingest_pdf(self, file: UploadFile) -> dict:
        self._validate(file)
        self.settings.upload_path.mkdir(parents=True, exist_ok=True)
        document_id = str(uuid4())
        filename = Path(file.filename or "resume.pdf").name
        target = self.settings.upload_path / f"{document_id}-{filename}"
        content = await file.read()
        target.write_bytes(content)
        document = ResumeDocument(id=document_id, filename=filename, path=str(target), bytes_size=len(content))
        text = self.pdf_loader.load(target)
        chunks = self.chunker.split(document.id, text, filename)
        self.vector_store.upsert_chunks(chunks)
        return {
            "document_id": document.id,
            "filename": document.filename,
            "bytes_size": document.bytes_size,
            "chunk_count": len(chunks),
            "chunk_strategy": chunks[0].metadata["chunk_strategy"] if chunks else "empty document",
        }

    def _validate(self, file: UploadFile) -> None:
        filename = file.filename or ""
        if not filename.lower().endswith(".pdf"):
            raise ValueError("Only PDF resumes are supported")
        max_bytes = self.settings.max_upload_mb * 1024 * 1024
        size = getattr(file, "size", None)
        if size is None and hasattr(file, "file"):
            position = file.file.tell()
            file.file.seek(0, 2)
            size = file.file.tell()
            file.file.seek(position)
        if size is not None and size > max_bytes:
            raise ValueError(f"File is too large. Max size is {self.settings.max_upload_mb}MB")
