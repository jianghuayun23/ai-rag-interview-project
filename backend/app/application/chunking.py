import re

from app.domain.models import TextChunk, new_id


class ResumeChunker:
    """Interview-visible chunk strategy: section-aware splitting with overlap."""

    SECTION_PATTERN = re.compile(
        r"(?im)^(summary|experience|projects|skills|education|certifications|awards|work experience|professional experience)\b.*$"
    )

    def __init__(self, chunk_size: int, overlap: int) -> None:
        if overlap >= chunk_size:
            raise ValueError("chunk overlap must be smaller than chunk size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, document_id: str, text: str, filename: str) -> list[TextChunk]:
        normalized = self._normalize(text)
        sections = self._section_blocks(normalized)
        chunks: list[TextChunk] = []
        for section_name, section_text in sections:
            for piece in self._window(section_text):
                chunks.append(
                    TextChunk(
                        id=new_id(),
                        document_id=document_id,
                        chunk_index=len(chunks),
                        content=piece,
                        metadata={
                            "filename": filename,
                            "section": section_name,
                            "chunk_strategy": f"section-aware fixed window {self.chunk_size}/{self.overlap}",
                        },
                    )
                )
        return chunks

    def _normalize(self, text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _section_blocks(self, text: str) -> list[tuple[str, str]]:
        matches = list(self.SECTION_PATTERN.finditer(text))
        if not matches:
            return [("resume", text)]
        blocks: list[tuple[str, str]] = []
        for index, match in enumerate(matches):
            start = match.start()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            title = match.group(0).strip().lower()
            blocks.append((title, text[start:end].strip()))
        intro = text[: matches[0].start()].strip()
        if intro:
            blocks.insert(0, ("profile", intro))
        return blocks

    def _window(self, text: str) -> list[str]:
        if len(text) <= self.chunk_size:
            return [text]
        pieces: list[str] = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end))
            if boundary > start + self.chunk_size * 0.55:
                end = boundary + 1
            pieces.append(text[start:end].strip())
            if end >= len(text):
                break
            start = max(0, end - self.overlap)
        return [piece for piece in pieces if piece]
