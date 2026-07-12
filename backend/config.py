import os
from datetime import timedelta

class Config:
    # ── Flask ──────────────────────────────────────────────
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    DEBUG      = os.getenv('FLASK_DEBUG', 'True') == 'True'

    # ── JWT ───────────────────────────────────────────────
    JWT_SECRET_KEY           = os.getenv('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # ── MySQL / XAMPP ─────────────────────────────────────
    MYSQL_HOST     = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT     = int(os.getenv('MYSQL_PORT', 3306))
    MYSQL_USER     = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_DB       = os.getenv('MYSQL_DB', 'resume')          # ← your DB name

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── File Upload ───────────────────────────────────────
    UPLOAD_FOLDER      = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    REPORTS_FOLDER     = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024   # 5 MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}

    # ── AI / NLP ──────────────────────────────────────────
    GEMINI_API_KEY  = os.getenv('GEMINI_API_KEY', '')
    OPENAI_API_KEY  = os.getenv('OPENAI_API_KEY', '')
    AI_PROVIDER     = os.getenv('AI_PROVIDER', 'gemini')   # 'gemini' | 'openai'

    # SentenceTransformer model name (auto-downloaded)
    SENTENCE_MODEL  = os.getenv('SENTENCE_MODEL', 'all-MiniLM-L6-v2')

    # ── CORS ──────────────────────────────────────────────
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5500,http://127.0.0.1:5500')

    # ── Email (Gmail SMTP) ─────────────────────────────────
    GMAIL_USER         = os.getenv('GMAIL_USER', '')
    GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD', '')
