"""Application configuration."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Base configuration read from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    _db_url = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'najran_jobs.sqlite3'}")
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads (resumes)
    UPLOAD_FOLDER = str(BASE_DIR / "app" / "static" / "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "doc", "docx"}

    # Domain graduates must use to register (university email verification)
    UNIVERSITY_EMAIL_DOMAIN = os.environ.get("UNIVERSITY_EMAIL_DOMAIN", "nu.edu.sa")

    # Default admin bootstrap credentials (used by the `seed` command)
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@nu.edu.sa")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@12345")


class TestConfig(Config):
    """Configuration used by the test suite."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SECRET_KEY = "test-secret"
