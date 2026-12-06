import logging
import shutil
import threading
from functools import lru_cache
from pathlib import Path

from langchain_community.vectorstores import FAISS

from app.core.config import Settings, get_settings
from app.core.errors import ExternalServiceError
from app.rag.chunker import split_pages
from app.rag.embeddings import build_embeddings
from app.rag.llm import LLM, build_llm
from app.rag.loader import load_pdf_pages
from app.rag.prompts import ANSWER_SYSTEM_PROMPT, CONDENSE_SYSTEM_PROMPT, NOT_FOUND

logger = logging.getLogger(__name__)


class RagService:
    """The whole RAG pipeline: extract -> chunk -> embed -> FAISS -> retrieve -> answer."""

    def __init__(self, embeddings, llm: LLM, settings: Settings):
        self.embeddings = embeddings
        self.llm = llm
        self.settings = settings
        self.index_dir = Path(settings.data_dir) / "indexes"
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self._cache: dict[str, FAISS] = {}
        self._lock = threading.Lock()

    # ---------- indexing ----------
    def index_pdf(self, data: bytes, document_id: str, filename: str) -> tuple[int, int]:
        """Build and persist a FAISS index for one PDF. Returns (pages, chunks)."""
        pages = load_pdf_pages(data, document_id, filename)
        chunks = split_pages(pages, self.settings.chunk_size, self.settings.chunk_overlap)
        try:
            store = FAISS.from_documents(chunks, self.embeddings)
        except ExternalServiceError:
            raise
        except Exception as exc:
            logger.exception("Embedding failed for %s", filename)
            raise ExternalServiceError("The embedding service failed. Please try again.") from exc
        store.save_local(str(self.index_dir / document_id))
        with self._lock:
            self._cache[document_id] = store
        logger.info("Indexed %s: %d pages, %d chunks", filename, len(pages), len(chunks))
        return len(pages), len(chunks)

    def delete_index(self, document_id: str) -> None:
        with self._lock:
            self._cache.pop(document_id, None)
        shutil.rmtree(self.index_dir / document_id, ignore_errors=True)

    def _load(self, document_id: str) -> FAISS | None:
        with self._lock:
            if document_id in self._cache:
                return self._cache[document_id]
        path = self.index_dir / document_id
        if not path.exists():
            logger.warning("Missing index for document %s", document_id)
            return None
        # allow_dangerous_deserialization is safe here: we only load files this app wrote itself.
        store = FAISS.load_local(str(path), self.embeddings, allow_dangerous_deserialization=True)
        with self._lock:
            self._cache[document_id] = store
        return store

    # ---------- retrieval ----------
    def retrieve(self, question: str, document_ids: list[str]) -> list[dict]:
        """Search every selected PDF and return the best chunks overall (multi-PDF)."""
        try:
            query_vec = self.embeddings.embed_query(question)
        except ExternalServiceError:
            raise
        except Exception as exc:
            logger.exception("Query embedding failed")
            raise ExternalServiceError("The embedding service failed. Please try again.") from exc

        hits = []
        for doc_id in document_ids:
            store = self._load(doc_id)
            if store is None:
                continue
            for doc, score in store.similarity_search_with_score_by_vector(
                query_vec, k=self.settings.top_k
            ):
                hits.append((float(score), doc))

        hits.sort(key=lambda h: h[0])  # smaller L2 distance = more similar
        if self.settings.max_distance is not None:
            hits = [h for h in hits if h[0] <= self.settings.max_distance]

        return [
            {
                "document_id": doc.metadata["document_id"],
                "filename": doc.metadata["filename"],
                "page": doc.metadata["page"],
                "snippet": doc.page_content[:300],
                "text": doc.page_content,
                "score": round(score, 4),
            }
            for score, doc in hits[: self.settings.top_k]
        ]

    # ---------- conversation memory ----------
    def condense_question(self, question: str, history: list[tuple[str, str]]) -> str:
        """Turn a follow-up ("what about its salary?") into a standalone question."""
        if not history:
            return question
        transcript = "\n".join(f"{role.capitalize()}: {content}" for role, content in history)
        try:
            rewritten = self.llm.complete(
                [
                    {"role": "system", "content": CONDENSE_SYSTEM_PROMPT},
                    {"role": "user", "content": f"CHAT HISTORY:\n{transcript}\n\nFOLLOW-UP: {question}"},
                ]
            )
            return rewritten.strip() or question
        except ExternalServiceError:
            logger.warning("Question rewrite failed; using the original question")
            return question

    # ---------- answer generation ----------
    def answer(self, question: str, document_ids: list[str]) -> tuple[str, list[dict]]:
        chunks = self.retrieve(question, document_ids)
        if not chunks:
            return NOT_FOUND, []

        context = "\n\n".join(f"[{c['filename']} | page {c['page']}]\n{c['text']}" for c in chunks)
        reply = self.llm.complete(
            [
                {"role": "system", "content": ANSWER_SYSTEM_PROMPT},
                {"role": "user", "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}"},
            ],
            temperature=0.0,
        )
        if NOT_FOUND in reply:
            return reply, []  # nothing was used, so show no sources
        sources = [{k: v for k, v in c.items() if k != "text"} for c in chunks]
        return reply, sources


@lru_cache
def get_rag_service() -> RagService:
    settings = get_settings()
    return RagService(build_embeddings(settings), build_llm(settings), settings)
