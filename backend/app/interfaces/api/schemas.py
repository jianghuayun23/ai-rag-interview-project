from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email: str = Field(examples=["interviewer@example.com"])
    password: str = Field(examples=["password"])


class LoginResponse(BaseModel):
    token: str
    user: dict[str, str]


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    bytes_size: int
    chunk_count: int
    chunk_strategy: str


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=800, examples=["候选人有哪些 Java 后端项目经验？"])
    top_k: int | None = Field(default=None, ge=1, le=10)


class HealthResponse(BaseModel):
    status: str
    collection_count: int
