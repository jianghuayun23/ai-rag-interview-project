from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Resume RAG Assistant"
    api_prefix: str = "/api"
    frontend_origin: str = "http://localhost:3000"
    openai_api_key: str = Field(default="", validation_alias="OPENAI_API_KEY")
    openai_base_url: str = Field(default="https://api.openai.com/v1", validation_alias="OPENAI_BASE_URL")
    openai_chat_model: str = Field(default="gpt-4o-mini", validation_alias="OPENAI_CHAT_MODEL")
    openai_embedding_model: str = Field(default="text-embedding-3-small", validation_alias="OPENAI_EMBEDDING_MODEL")
    mock_llm: bool = Field(default=True, validation_alias="MOCK_LLM")
    chroma_path: str = Field(default="./data/chroma", validation_alias="CHROMA_PATH")
    upload_dir: str = Field(default="./data/uploads", validation_alias="UPLOAD_DIR")
    collection_name: str = Field(default="resume_chunks", validation_alias="CHROMA_COLLECTION")
    chunk_size: int = Field(default=900, validation_alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=160, validation_alias="CHUNK_OVERLAP")
    retrieval_top_k: int = Field(default=5, validation_alias="RETRIEVAL_TOP_K")
    max_upload_mb: int = Field(default=8, validation_alias="MAX_UPLOAD_MB")
    mock_auth_token: str = Field(default="mock-jwt-token-for-interview", validation_alias="MOCK_AUTH_TOKEN")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def upload_path(self) -> Path:
        return Path(self.upload_dir).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
