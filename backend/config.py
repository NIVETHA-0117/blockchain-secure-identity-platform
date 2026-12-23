
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from the project root
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:

    # Application security
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "securevault-development-key"
    )

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///securevault.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload configuration
    MAX_CONTENT_LENGTH = int(
        os.getenv("MAX_CONTENT_LENGTH", 16777216)
    )

    UPLOAD_FOLDER = str(BASE_DIR / "storage" / "uploads")

    ALLOWED_EXTENSIONS = {
        "pdf",
        "doc",
        "docx",
        "txt",
        "png",
        "jpg",
        "jpeg",
        "csv",
        "xlsx",
        "zip"
    }

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Enable HTTPS in production

    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = False

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    # Application settings
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
