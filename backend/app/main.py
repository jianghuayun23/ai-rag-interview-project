import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.interfaces.api import routes_auth, routes_chat, routes_documents, routes_health

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    description="FastAPI + Chroma + OpenAI RAG backend for an AI resume knowledge base assistant.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(ValueError)
async def value_error_handler(_: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def generic_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logging.exception("Unhandled API error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error", "error": str(exc)})


app.include_router(routes_health.router, prefix=settings.api_prefix)
app.include_router(routes_auth.router, prefix=settings.api_prefix)
app.include_router(routes_documents.router, prefix=settings.api_prefix)
app.include_router(routes_chat.router, prefix=settings.api_prefix)
