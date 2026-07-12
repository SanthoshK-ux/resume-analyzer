"""
app.py — Flask application entry point
Serves BOTH the frontend (static) and backend API on http://localhost:5000
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

from flask import Flask, send_from_directory, send_file
from flask_cors import CORS

from config import Config
from extensions import db, jwt

# ── Frontend folder path (one level up from backend/) ──────────────────────
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')


def create_app():
    app = Flask(
        __name__,
        static_folder=FRONTEND_DIR,   # serve frontend as static
        static_url_path=''            # at root URL
    )
    app.config.from_object(Config)

    # ── Init extensions ───────────────────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)   # allow all origins (same server now)

    # ── Ensure upload / report directories exist ──────────────────────────
    os.makedirs(app.config['UPLOAD_FOLDER'],  exist_ok=True)
    os.makedirs(app.config['REPORTS_FOLDER'], exist_ok=True)

    # ── Register API Blueprints ───────────────────────────────────────────
    from routes.auth     import auth_bp
    from routes.upload   import upload_bp
    from routes.analyzer import analyzer_bp
    from routes.report   import report_bp

    app.register_blueprint(auth_bp,     url_prefix='/api/auth')
    app.register_blueprint(upload_bp,   url_prefix='/api/upload')
    app.register_blueprint(analyzer_bp, url_prefix='/api/analyzer')
    app.register_blueprint(report_bp,   url_prefix='/api/report')

    # ── Frontend Routes ───────────────────────────────────────────────────

    @app.route('/')
    def index():
        return send_from_directory(FRONTEND_DIR, 'index.html')

    @app.route('/login')
    def login_page():
        return send_from_directory(FRONTEND_DIR, 'login.html')

    @app.route('/dashboard')
    def dashboard_page():
        return send_from_directory(FRONTEND_DIR, 'dashboard.html')

    # Serve any other static file (css, js, assets, etc.)
    @app.route('/<path:filename>')
    def static_files(filename):
        # Don't intercept /api/* routes
        if filename.startswith('api/'):
            from flask import abort
            abort(404)
        return send_from_directory(FRONTEND_DIR, filename)

    # ── Create DB tables ──────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        print("✅ Database tables ready.")

    return app


if __name__ == '__main__':
    application = create_app()
    print("\n" + "="*50)
    print("🚀  AI Resume Analyzer — Full Stack Server")
    print("="*50)
    print("🌐  Open in browser: http://localhost:5000")
    print("📄  Login page:      http://localhost:5000/login")
    print("📊  Dashboard:       http://localhost:5000/dashboard")
    print("🔌  API base:        http://localhost:5000/api")
    print("="*50 + "\n")
    application.run(host='0.0.0.0', port=5000, debug=True)
