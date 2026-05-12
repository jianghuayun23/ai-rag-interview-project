from pathlib import Path

from pypdf import PdfReader


class PdfTextLoader:
    def load(self, path: Path) -> str:
        reader = PdfReader(str(path))
        pages: list[str] = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            pages.append(f"[page {index}]\n{text}")
        return "\n\n".join(pages).strip()
