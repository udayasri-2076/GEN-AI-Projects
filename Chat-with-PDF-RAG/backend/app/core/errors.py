class PDFProcessingError(Exception):
    """The uploaded file could not be read or has no extractable text."""


class ExternalServiceError(Exception):
    """An upstream service (Gemini / Groq) failed or is not configured."""
