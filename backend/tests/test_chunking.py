from app.application.chunking import ResumeChunker


def test_resume_chunker_keeps_section_metadata() -> None:
    text = "Summary\nJava engineer.\n\nProjects\nBuilt a RAG assistant with Chroma and OpenAI." * 20
    chunks = ResumeChunker(chunk_size=180, overlap=40).split("doc-1", text, "resume.pdf")
    assert chunks
    assert chunks[0].metadata["filename"] == "resume.pdf"
    assert "chunk_strategy" in chunks[0].metadata
    assert all(chunk.chunk_index == index for index, chunk in enumerate(chunks))
