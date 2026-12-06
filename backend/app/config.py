import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings:
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    PROJECT_NAME = "ASTU Study Companion API"
    PROJECT_VERSION = "1.0.0"
    PROJECT_DESCRIPTION = "AI-powered university study assistant using RAG"

    API_PREFIX = "/api"

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "development-only-change-this-secret-key"
    )

    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60

    UPLOAD_DIR = PROJECT_ROOT / "uploads"

    CHROMA_DIR = PROJECT_ROOT / "storage" / "course_chroma"
    CHROMA_COLLECTION = "astu_course_materials"

    OLLAMA_BASE_URL = "http://localhost:11434"
    OLLAMA_LLM_MODEL = "llama3.2"
    OLLAMA_EMBED_MODEL = "nomic-embed-text"


settings = Settings()

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_DIR.mkdir(parents=True, exist_ok=True)