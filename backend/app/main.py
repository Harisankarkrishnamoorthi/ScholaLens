import logging

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.routes import auth, chat, documents, research, student
from app.core.config import get_settings
from app.db.session import check_db_connection, get_db

logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Full-stack API for ScholaLens (Phase 3). "
        "Auth, sessions, document ingestion/RAG indexing, multi-document chat, "
        "MCQ quiz generation & grading, and research comparison/gap assistance are live."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def safe_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Prevent internal stack traces or secrets from leaking to API clients."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected internal server error occurred."},
    )


@app.get("/health", tags=["Health"], summary="API and database health check")
def health_check(db: Session = Depends(get_db)) -> dict:
    try:
        db_ok = check_db_connection(db)
    except Exception:
        return JSONResponse(  # type: ignore[return-value]
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "degraded", "database": "unreachable"},
        )
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "connected" if db_ok else "unreachable",
    }


app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(student.router)
app.include_router(research.router)
