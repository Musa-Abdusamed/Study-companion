
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings:
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    PROJECT_NAME = "ASTU Study Companion API"
    PROJECT_VERSION = "1.0.0"
    PROJECT_DESCRIPTION = "AI-powered university study assistant using RAG"

    API_PREFIX = "/api"

    # Local development fallback only.
    # Always configure a strong SECRET_KEY in production.
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "local-development-only-change-before-deployment"
    )

    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60

    UPLOAD_DIR = Path(
        os.getenv("UPLOAD_DIR", str(PROJECT_ROOT / "uploads"))
    )

    CHROMA_DIR = Path(
        os.getenv("CHROMA_DIR", str(PROJECT_ROOT / "storage" / "course_chroma"))
    )
    CHROMA_COLLECTION = os.getenv(
        "CHROMA_COLLECTION",
        "astu_course_materials"
    )

    OLLAMA_BASE_URL = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434"
    )
    OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "llama3.2")
    OLLAMA_EMBED_MODEL = os.getenv(
        "OLLAMA_EMBED_MODEL",
        "nomic-embed-text"
    )


settings = Settings()

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_DIR.mkdir(parents=True, exist_ok=True)
