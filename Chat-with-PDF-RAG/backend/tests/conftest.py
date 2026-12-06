"""Test setup: temp SQLite DB, temp index folder, offline embeddings and a fake LLM.

Environment variables are set BEFORE the app is imported, because settings and the
database engine are created at import time.
"""
import io
import os
import tempfile
import textwrap

_TMP = tempfile.mkdtemp(prefix="chatpdf-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db"
os.environ["DATA_DIR"] = _TMP
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-hs256"
os.environ["EMBEDDING_PROVIDER"] = "hash"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.core.errors import ExternalServiceError  # noqa: E402
from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.rag.embeddings import HashingEmbeddings  # noqa: E402
from app.rag.service import RagService, get_rag_service  # noqa: E402


class FakeLLM:
    """Stands in for Groq. Records calls so tests can inspect prompts."""

    def __init__(self):
        self.calls = []
        self.answer = "Here is the answer from the documents."
        self.fail = False

    def complete(self, messages, temperature=0.0):
        self.calls.append(messages)
        if self.fail:
            raise ExternalServiceError("The language model request failed. Please try again.")
        if "standalone question" in messages[0]["content"]:
            return "REWRITTEN: " + messages[-1]["content"].split("FOLLOW-UP:")[-1].strip()
        return self.answer


def make_pdf(pages: list[str]) -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    for text in pages:
        y = 800
        for line in textwrap.wrap(text, 90):
            c.drawString(50, y, line)
            y -= 16
        c.showPage()
    c.save()
    return buf.getvalue()


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def llm():
    return FakeLLM()


@pytest.fixture
def client(llm):
    rag = RagService(HashingEmbeddings(), llm, get_settings())
    app.dependency_overrides[get_rag_service] = lambda: rag
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def auth(client):
    """Register + log in a user and return the Authorization header."""
    creds = {"email": "udaya@example.com", "password": "password123"}
    client.post("/auth/register", json=creds)
    token = client.post("/auth/login", json=creds).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def upload(client, auth):
    def _upload(pages, name="doc.pdf", headers=None):
        return client.post(
            "/documents",
            files={"file": (name, make_pdf(pages), "application/pdf")},
            headers=headers or auth,
        )

    return _upload
