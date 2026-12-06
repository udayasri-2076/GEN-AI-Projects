import logging
import re
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.errors import PDFProcessingError
from app.db import get_db
from app.models import Document, User
from app.rag.service import RagService, get_rag_service
from app.schemas import DocumentOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


def _safe_name(name: str | None) -> str:
    name = (name or "document.pdf").replace("\\", "/").split("/")[-1]
    return re.sub(r"[^\w.\- ]", "_", name)[:200] or "document.pdf"


@router.post("", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def upload_document(
    file: UploadFile,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rag: RagService = Depends(get_rag_service),
):
    filename = _safe_name(file.filename)
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only .pdf files are supported")

    limit = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "File is too large")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This file is not a valid PDF")

    document_id = uuid.uuid4().hex
    try:
        pages, chunks = rag.index_pdf(data, document_id, filename)
    except PDFProcessingError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))

    doc = Document(
        id=document_id, user_id=user.id, filename=filename, page_count=pages, chunk_count=chunks
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(
        select(Document).where(Document.user_id == user.id).order_by(Document.created_at.desc())
    ).all()


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    rag: RagService = Depends(get_rag_service),
):
    doc = db.get(Document, document_id)
    if not doc or doc.user_id != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    db.delete(doc)
    db.commit()
    rag.delete_index(document_id)
