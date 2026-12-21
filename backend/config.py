
import os
from pathlib import Path
from dotenv import load_dotenv

# Find the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the root .env file
load_dotenv(BASE_DIR / ".env")


class Config:
    # Application security
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "change-this-secret-key"
    )

    # MongoDB configuration
    MONGO_URI = os.getenv(
        "MONGO_URI",
        "mongodb://localhost:27017/securevault"
    )

    # File upload configuration
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024

    UPLOAD_FOLDER = str(
        BASE_DIR / "uploads" / "encrypted"
    )

    # Allowed file extensions
    ALLOWED_EXTENSIONS = {
        "pdf", "doc", "docx",
        "txt", "png", "jpg", "jpeg"
    }

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
