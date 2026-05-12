from fastapi import APIRouter

from app.core.dependencies import vector_store
from app.interfaces.api.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", collection_count=vector_store().count())
