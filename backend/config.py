
import os
from pathlib import Path

from dotenv import load_dotenv


# =========================================================
# PROJECT DIRECTORIES
# =========================================================

# Backend directory
BACKEND_DIR = Path(__file__).resolve().parent

# Main project directory
BASE_DIR = BACKEND_DIR.parent


# =========================================================
# ENVIRONMENT CONFIGURATION
# =========================================================

# Load backend/.env for local development.
# Vercel environment variables take priority.
load_dotenv(BACKEND_DIR / ".env", override=False)

# Detect Vercel deployment.
IS_VERCEL = (
    os.getenv("VERCEL") == "1"
    or bool(os.getenv("VERCEL_ENV"))
    or bool(os.getenv("VERCEL_URL"))
)


class Config:

    # =====================================================
    # APPLICATION SECURITY
    # =====================================================

    IS_VERCEL = IS_VERCEL

    SECRET_KEY = os.getenv("SECRET_KEY") or (
        None if IS_VERCEL else "dev-secret-change-me"
    )

    # =====================================================
    # DATABASE CONFIGURATION
    # =====================================================

    # DATABASE_URL must be a SQLite file path in this
    # application. PostgreSQL URLs are not supported by
    # the current sqlite3 database implementation.

    DATABASE_OVERRIDE = os.getenv("DATABASE_URL", "").strip()

    if DATABASE_OVERRIDE:
        DB_PATH = DATABASE_OVERRIDE

    elif IS_VERCEL:
        # Vercel serverless functions can write to /tmp.
        DB_PATH = "/tmp/agrivision.db"

    else:
        # Local Windows development database.
        DB_PATH = str(
            BASE_DIR / "database" / "agrivision.db"
        )

    # =====================================================
    # APPLICATION PATHS
    # =====================================================

    DATASET_PATH = (
        BASE_DIR / "data" / "India_Soil_Dataset.xlsx"
    )

    # Temporary uploads on Vercel.
    # Permanent local uploads during development.
    UPLOAD_FOLDER = (
        Path("/tmp/agrivision-uploads")
        if IS_VERCEL
        else BACKEND_DIR / "uploads"
    )

    FRONTEND_DIR = BASE_DIR / "frontend"

    # =====================================================
    # IMAGE UPLOAD SETTINGS
    # =====================================================

    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB

    ALLOWED_EXTENSIONS = {
        "jpg",
        "jpeg",
        "png",
        "webp"
    }

    ALLOWED_MIMES = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    # =====================================================
    # OPENROUTER AI CONFIGURATION
    # =====================================================

    OPENROUTER_API_KEY = os.getenv(
        "OPENROUTER_API_KEY",
        ""
    )

    OPENROUTER_MODEL = os.getenv(
        "OPENROUTER_MODEL",
        "nvidia/nemotron-3.5-super-vl:free"
    )

    OPENROUTER_URL = (
        "https://openrouter.ai/api/v1/chat/completions"
    )

    # =====================================================
    # AI ANALYSIS SETTINGS
    # =====================================================

    MIN_SOIL_CONFIDENCE = float(
        os.getenv("MIN_SOIL_CONFIDENCE", "0.60")
    )

    # =====================================================
    # CORS SETTINGS
    # =====================================================

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "*"
        ).split(",")
        if origin.strip()
    ]

    # =====================================================
    # DEBUG SETTINGS
    # =====================================================

    FLASK_DEBUG = (
        os.getenv("FLASK_DEBUG", "0") == "1"
    )
