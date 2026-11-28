import os
from pathlib import Path

from dotenv import load_dotenv

# backend directory
BACKEND_DIR = Path(__file__).resolve().parent

# Project root
BASE_DIR = BACKEND_DIR.parent

# Load backend/.env
load_dotenv(BACKEND_DIR / ".env")


class Config:
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

    # Database
    DB_PATH = os.getenv("DATABASE_URL") or str(BASE_DIR / "database" / "agrivision.db")

    # Paths
    DATASET_PATH = BASE_DIR / "data" / "India_Soil_Dataset.xlsx"
    UPLOAD_FOLDER = BACKEND_DIR / "uploads"
    FRONTEND_DIR = BASE_DIR / "frontend"

    # Upload Settings
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    ALLOWED_MIMES = {"image/jpeg", "image/png", "image/webp"}

    # OpenRouter
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL = os.getenv(
        "OPENROUTER_MODEL",
        "google/gemma-4-31b-it:free"
    )
    OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

    # AI Settings
    MIN_SOIL_CONFIDENCE = float(
        os.getenv("MIN_SOIL_CONFIDENCE", "0.60")
    )

    # Debug
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"


# Debug (remove after testing)
print("====================================")
print("Loaded .env from:", BACKEND_DIR / ".env")
print("OPENROUTER_API_KEY:",
      "FOUND" if Config.OPENROUTER_API_KEY else "NOT FOUND")
print("OPENROUTER_MODEL:", Config.OPENROUTER_MODEL)
print("====================================")