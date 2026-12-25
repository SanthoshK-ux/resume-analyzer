import os
import secrets
from datetime import timedelta

# Base directory of the project (one level above backend/)
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

class Config:
    APP_ENV = os.getenv('APP_ENV', 'development').strip().lower()
    IS_PRODUCTION = APP_ENV == 'production'

    # ── Flask ──────────────────────────────────────────────
    _secret_key = os.getenv('SECRET_KEY')
    _jwt_secret_key = os.getenv('JWT_SECRET_KEY')
    if IS_PRODUCTION and (not _secret_key or not _jwt_secret_key):
        raise RuntimeError('SECRET_KEY and JWT_SECRET_KEY must be configured in production.')
    SECRET_KEY = _secret_key or secrets.token_hex(32)
    DEBUG = not IS_PRODUCTION and os.getenv('FLASK_DEBUG', 'True').strip().lower() == 'true'

    # ── JWT ───────────────────────────────────────────────
    JWT_SECRET_KEY = _jwt_secret_key or secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_TOKEN_LOCATION = ['cookies', 'headers']
    JWT_COOKIE_SECURE = IS_PRODUCTION
    JWT_COOKIE_HTTPONLY = True
    JWT_COOKIE_SAMESITE = 'Lax'
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_CSRF_CHECK_FORM = False

    # ── Request limits ────────────────────────────────────
    RATELIMIT_STORAGE_URI = os.getenv('RATELIMIT_STORAGE_URI', 'memory://')
    if IS_PRODUCTION and not RATELIMIT_STORAGE_URI.startswith(('redis://', 'rediss://')):
        raise RuntimeError('Configure RATELIMIT_STORAGE_URI with shared Redis for production.')

    # ── Database — SQLite (no setup needed) or MySQL if DATABASE_URL is set ──
    _db_url = os.getenv('DATABASE_URL', '')

    if _db_url:
        # Production: use provided DATABASE_URL (MySQL / PostgreSQL)
        # Fix Heroku/Railway postgres:// → postgresql://
        if _db_url.startswith('postgres://'):
            _db_url = _db_url.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = _db_url
    elif os.getenv('MYSQL_HOST'):
        # MySQL/XAMPP — only if MYSQL_HOST is explicitly set in env
        MYSQL_HOST     = os.getenv('MYSQL_HOST', 'localhost')
        MYSQL_PORT     = int(os.getenv('MYSQL_PORT', 3306))
        MYSQL_USER     = os.getenv('MYSQL_USER', 'root')
        MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
        MYSQL_DB       = os.getenv('MYSQL_DB', 'resume')
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
            f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
        )
    else:
        # Default: SQLite — works with zero setup, no XAMPP needed
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'resume_analyzer.db')

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── File Upload ───────────────────────────────────────
    UPLOAD_FOLDER      = os.path.join(BASE_DIR, 'uploads')
    REPORTS_FOLDER     = os.path.join(BASE_DIR, 'reports')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024   # 5 MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}

    # ── AI / NLP ──────────────────────────────────────────
    GEMINI_API_KEY  = os.getenv('GEMINI_API_KEY', '')
    OPENAI_API_KEY  = os.getenv('OPENAI_API_KEY', '')
    AI_PROVIDER     = os.getenv('AI_PROVIDER', 'gemini')   # 'gemini' | 'openai'

    # SentenceTransformer model name (auto-downloaded)
    SENTENCE_MODEL  = os.getenv('SENTENCE_MODEL', 'all-MiniLM-L6-v2')

    # ── CORS ──────────────────────────────────────────────
    CORS_ORIGINS = tuple(
        origin.strip() for origin in os.getenv('CORS_ORIGINS', '').split(',')
        if origin.strip()
    )
    if '*' in CORS_ORIGINS:
        raise RuntimeError('CORS_ORIGINS must list trusted origins; wildcard CORS is disabled.')
