from fastapi import APIRouter, Depends, File, UploadFile

from app.application.ingestion_service import IngestionService
from app.core.dependencies import ingestion_service
from app.interfaces.api.schemas import UploadResponse

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    service: IngestionService = Depends(ingestion_service),
) -> UploadResponse:
    result = await service.ingest_pdf(file)
    return UploadResponse(**result)
