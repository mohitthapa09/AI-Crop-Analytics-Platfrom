import os
from pathlib import Path

from dotenv import load_dotenv


# =========================================================
# PROJECT PATHS
# =========================================================

BACKEND_DIR = Path(__file__).resolve().parent
BASE_DIR = BACKEND_DIR.parent


# =========================================================
# ENVIRONMENT VARIABLES
# =========================================================

# Load local environment files.
# Vercel environment variables take priority.
load_dotenv(BASE_DIR / ".env.local", override=False)
load_dotenv(BASE_DIR / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)


def _is_vercel() -> bool:
    return (
        os.getenv("VERCEL") == "1"
        or bool(os.getenv("VERCEL_ENV"))
        or bool(os.getenv("VERCEL_URL"))
    )


def _clean_env_value(value: str) -> str:
    """
    Remove whitespace and accidental surrounding quotation marks
    from environment variable values.
    """
    value = (value or "").strip()

    while value and value[0] in ('"', "'"):
        value = value[1:].lstrip()

    while value and value[-1] in ('"', "'"):
        value = value[:-1].rstrip()

    return value


IS_VERCEL = _is_vercel()

DATABASE_URL = _clean_env_value(
    os.getenv("DATABASE_URL", "")
)

USE_POSTGRES = DATABASE_URL.lower().startswith(
    ("postgres://", "postgresql://")
)


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

# This application uses Neon PostgreSQL on Vercel.
# SQLite is retained for local development.

if IS_VERCEL and not USE_POSTGRES:
    raise RuntimeError(
        "DATABASE_URL is missing or invalid. "
        "Configure a valid Neon PostgreSQL connection URL "
        "in Vercel Environment Variables."
    )


class Config:

    # -----------------------------------------------------
    # Security
    # -----------------------------------------------------

    IS_VERCEL = IS_VERCEL

    USE_POSTGRES = USE_POSTGRES

    DATABASE_URL = DATABASE_URL

    SECRET_KEY = _clean_env_value(
        os.getenv("SECRET_KEY", "")
    ) or (
        None if IS_VERCEL else "dev-secret-change-me"
    )

    # -----------------------------------------------------
    # SQLite configuration
    # -----------------------------------------------------

    if USE_POSTGRES:
        DB_PATH = None

    elif os.getenv("DATABASE_URL", "").strip():
        # Backwards compatibility with local SQLite paths.
        DB_PATH = _clean_env_value(
            os.getenv("DATABASE_URL", "")
        )

    else:
        DB_PATH = str(
            BASE_DIR / "database" / "agrivision.db"
        )

    # -----------------------------------------------------
    # Application paths
    # -----------------------------------------------------

    DATASET_PATH = (
        BASE_DIR / "data" / "India_Soil_Dataset.xlsx"
    )

    UPLOAD_FOLDER = (
        Path("/tmp/agrivision-uploads")
        if IS_VERCEL
        else BACKEND_DIR / "uploads"
    )

    FRONTEND_DIR = BASE_DIR / "frontend"

    # -----------------------------------------------------
    # Upload settings
    # -----------------------------------------------------

    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB

    ALLOWED_EXTENSIONS = {
        "jpg",
        "jpeg",
        "png",
        "webp",
    }

    ALLOWED_MIMES = {
        "image/jpeg",
        "image/png",
        "image/webp",
    }

    # -----------------------------------------------------
    # OpenRouter configuration
    # -----------------------------------------------------

    OPENROUTER_API_KEY = _clean_env_value(
        os.getenv("OPENROUTER_API_KEY", "")
    )

    OPENROUTER_MODEL = os.getenv(
        "OPENROUTER_MODEL",
        "nvidia/nemotron-3.5-super-vl:free",
    )

    OPENROUTER_URL = (
        "https://openrouter.ai/api/v1/chat/completions"
    )

    # -----------------------------------------------------
    # AI settings
    # -----------------------------------------------------

    MIN_SOIL_CONFIDENCE = float(
        os.getenv("MIN_SOIL_CONFIDENCE", "0.60")
    )

    # -----------------------------------------------------
    # CORS settings
    # -----------------------------------------------------

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "*"
        ).split(",")
        if origin.strip()
    ]

    # -----------------------------------------------------
    # Debug settings
    # -----------------------------------------------------

    FLASK_DEBUG = (
        os.getenv("FLASK_DEBUG", "0") == "1"
    )