import hashlib
import math
import re

from langchain_core.embeddings import Embeddings

from app.core.errors import ExternalServiceError


class HashingEmbeddings(Embeddings):
    """Offline bag-of-words embeddings. No API key needed.

    Not semantically smart like Gemini, but deterministic and good enough to
    develop and test the whole pipeline (indexing, retrieval, citations).
    """

    def __init__(self, dim: int = 512):
        self.dim = dim

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for token in re.findall(r"[a-z0-9]+", text.lower()):
            vec[int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim] += 1.0
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


class UnconfiguredEmbeddings(Embeddings):
    """Placeholder used when the API key is missing, so the app still starts."""

    def __init__(self, reason: str):
        self.reason = reason

    def embed_documents(self, texts):
        raise ExternalServiceError(self.reason)

    def embed_query(self, text):
        raise ExternalServiceError(self.reason)


def build_embeddings(settings) -> Embeddings:
    if settings.embedding_provider == "hash":
        return HashingEmbeddings()
    if not settings.google_api_key:
        return UnconfiguredEmbeddings("GOOGLE_API_KEY is not configured on the server.")
    from langchain_google_genai import GoogleGenerativeAIEmbeddings

    return GoogleGenerativeAIEmbeddings(
        model=settings.embedding_model, google_api_key=settings.google_api_key
    )
