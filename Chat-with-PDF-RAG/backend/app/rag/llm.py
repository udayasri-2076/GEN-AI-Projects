import logging
from typing import Protocol

from app.core.errors import ExternalServiceError

logger = logging.getLogger(__name__)


class LLM(Protocol):
    def complete(self, messages: list[dict], temperature: float = 0.0) -> str: ...


class GroqLLM:
    def __init__(self, api_key: str, model: str):
        from groq import Groq

        self.client = Groq(api_key=api_key)
        self.model = model

    def complete(self, messages: list[dict], temperature: float = 0.0) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model, messages=messages, temperature=temperature
            )
            return (response.choices[0].message.content or "").strip()
        except Exception as exc:  # network errors, rate limits, bad key...
            logger.exception("Groq request failed")
            raise ExternalServiceError("The language model request failed. Please try again.") from exc


class UnconfiguredLLM:
    def complete(self, messages: list[dict], temperature: float = 0.0) -> str:
        raise ExternalServiceError("GROQ_API_KEY is not configured on the server.")


def build_llm(settings) -> LLM:
    if not settings.groq_api_key:
        return UnconfiguredLLM()
    return GroqLLM(settings.groq_api_key, settings.groq_model)
