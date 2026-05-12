from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.application.rag_service import RagService
from app.core.dependencies import rag_service
from app.interfaces.api.schemas import ChatRequest

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/stream")
async def stream_chat(payload: ChatRequest, service: RagService = Depends(rag_service)) -> StreamingResponse:
    return StreamingResponse(
        service.answer_stream(payload.question, payload.top_k),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
