from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "samples" / "sample_resume.pdf"

RESUME_TEXT = [
    "Alex Chen - Java Backend / AI Engineer",
    "Summary",
    "Java backend engineer with 5 years of experience building Spring Boot services, distributed systems, and AI-enabled internal tools.",
    "Skills",
    "Java 17, Spring Boot, MySQL, Redis, Kafka, Docker, Kubernetes, FastAPI, LangChain, OpenAI API, RAG, Chroma, prompt engineering.",
    "Projects",
    "AI Resume Knowledge Base Assistant: built PDF ingestion, section-aware chunking, OpenAI text-embedding-3-small embeddings, Chroma vector retrieval, top-k context injection, streaming answers, and token usage logging.",
    "Inventory Risk Control Platform: designed order review workflows, RBAC, audit logs, and async stock events using Spring Boot, Redis, and MySQL.",
    "Experience",
    "Led backend API design, wrote integration tests, tuned SQL queries, and introduced observability dashboards for latency and error tracking.",
    "Education",
    "B.S. Computer Science.",
]


def main() -> None:
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    pdf = canvas.Canvas(str(TARGET), pagesize=letter)
    width, height = letter
    y = height - 64
    pdf.setFont("Helvetica", 11)
    for line in RESUME_TEXT:
        if y < 72:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 64
        pdf.drawString(56, y, line[:110])
        y -= 22
    pdf.save()
    print(TARGET)


if __name__ == "__main__":
    main()
