import os
import re
import tempfile

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from app.core.errors import PDFProcessingError


def clean_text(text: str) -> str:
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # re-join words hyphenated across lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_pdf_pages(data: bytes, document_id: str, filename: str) -> list[Document]:
    """Extract one cleaned Document per page, with citation metadata (page is 1-based)."""
    fd, path = tempfile.mkstemp(suffix=".pdf")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        try:
            raw_pages = PyPDFLoader(path).load()
        except Exception as exc:
            raise PDFProcessingError("This file could not be read as a PDF.") from exc
    finally:
        os.remove(path)  # never leave uploaded files in temp storage

    pages = []
    for raw in raw_pages:
        text = clean_text(raw.page_content)
        if text:
            pages.append(
                Document(
                    page_content=text,
                    metadata={
                        "document_id": document_id,
                        "filename": filename,
                        "page": int(raw.metadata.get("page", 0)) + 1,
                    },
                )
            )
    if not pages:
        raise PDFProcessingError("No readable text found. The PDF may be scanned or image-only.")
    return pages
