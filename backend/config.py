import os
from pathlib import Path

from dotenv import load_dotenv


# Project paths
BACKEND_DIR = Path(__file__).resolve().parent
BASE_DIR = BACKEND_DIR.parent

# Neon CLI writes local connection variables to .env.local by default.
# Load the root-level files first, then backend/.env as a local fallback.
load_dotenv(BASE_DIR / ".env.local", override=False)
load_dotenv(BASE_DIR / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)


def _is_vercel() -> bool:
    return (
        os.getenv("VERCEL") == "1"
        or bool(os.getenv("VERCEL_ENV"))
        or bool(os.getenv("VERCEL_URL"))
    )


IS_VERCEL = _is_vercel()
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_POSTGRES = DATABASE_URL.startswith(("postgres://", "postgresql://"))


class Config:
    # Security
    IS_VERCEL = IS_VERCEL
    USE_POSTGRES = USE_POSTGRES
    DATABASE_URL = DATABASE_URL
    SECRET_KEY = os.getenv("SECRET_KEY") or (
        None if IS_VERCEL else "dev-secret-change-me"
    )

    # Local SQLite path. When DATABASE_URL is a PostgreSQL URL,
    # DB_PATH is unused by the PostgreSQL adapter.
    if USE_POSTGRES:
        DB_PATH = None
    elif os.getenv("DATABASE_URL", "").strip():
        # Backwards compatibility for a local SQLite file path.
        DB_PATH = os.getenv("DATABASE_URL").strip()
    elif IS_VERCEL:
        DB_PATH = "/tmp/agrivision.db"
    else:
        DB_PATH = str(BASE_DIR / "database" / "agrivision.db")

    # Application paths
    DATASET_PATH = BASE_DIR / "data" / "India_Soil_Dataset.xlsx"
    UPLOAD_FOLDER = (
        Path("/tmp/agrivision-uploads")
        if IS_VERCEL
        else BACKEND_DIR / "uploads"
    )
    FRONTEND_DIR = BASE_DIR / "frontend"

    # Upload settings
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}

    # OpenRouter
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL = os.getenv(
        "OPENROUTER_MODEL",
        "nvidia/nemotron-3.5-super-vl:free",
    )
    OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

    # AI settings
    MIN_SOIL_CONFIDENCE = float(
        os.getenv("MIN_SOIL_CONFIDENCE", "0.60")
    )

    # CORS
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "*").split(",")
        if origin.strip()
    ]

    # Debug
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
