import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import auth, chats, documents
from app.core.config import get_settings
from app.core.errors import ExternalServiceError, PDFProcessingError
from app.core.logging import setup_logging
from app.db import Base, engine
from app import models  # noqa: F401  (registers the tables)

settings = get_settings()
setup_logging(settings.log_level)
logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database ready")
    yield


app = FastAPI(title="Chat with PDF API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    logger.info("%s %s -> %s (%.0f ms)", request.method, request.url.path, response.status_code, ms)
    return response


@app.exception_handler(ExternalServiceError)
async def external_error_handler(request: Request, exc: ExternalServiceError):
    return JSONResponse({"detail": str(exc)}, status_code=502)


@app.exception_handler(PDFProcessingError)
async def pdf_error_handler(request: Request, exc: PDFProcessingError):
    return JSONResponse({"detail": str(exc)}, status_code=400)


app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chats.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
