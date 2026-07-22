import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Database (MySQL locally via XAMPP, or TiDB Cloud in production)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "job_portal")
    DB_SSL_CA = os.getenv("DB_SSL_CA")  # optional path to a CA cert file, if needed
    DB_SSL = os.getenv("DB_SSL", "false").lower() == "true"  # set true for TiDB Cloud

    # Sessions (used for employer_id / seeker_id, per the doc's auth design)
    SESSION_SECRET = os.getenv("SESSION_SECRET", "change-this-secret-key")

    # Resume storage. Deliberately NOT under static/, so files can't be
    # downloaded by guessing a URL — only the protected download route can serve them.
    UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads/resumes")


settings = Settings()