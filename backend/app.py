"""
app.py — Flask application entry point
Serves BOTH the frontend (static) and backend API on http://localhost:5000
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from config import Config
from extensions import db, jwt, limiter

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
    limiter.init_app(app)
    if Config.CORS_ORIGINS:
        CORS(app, origins=list(Config.CORS_ORIGINS), supports_credentials=True)

    # ── Ensure upload / report directories exist ──────────────────────────
    os.makedirs(app.config['UPLOAD_FOLDER'],  exist_ok=True)
    os.makedirs(app.config['REPORTS_FOLDER'], exist_ok=True)

    # ── Register API Blueprints ───────────────────────────────────────────
    from routes.auth     import auth_bp
    from routes.upload   import upload_bp
    from routes.analyzer import analyzer_bp
    from routes.report   import report_bp
    from routes.jobs     import jobs_bp

    app.register_blueprint(auth_bp,     url_prefix='/api/auth')
    app.register_blueprint(upload_bp,   url_prefix='/api/upload')
    app.register_blueprint(analyzer_bp, url_prefix='/api/analyzer')
    app.register_blueprint(report_bp,   url_prefix='/api/report')
    app.register_blueprint(jobs_bp,     url_prefix='/api/jobs')

    from models.revoked_token import RevokedToken

    @jwt.token_in_blocklist_loader
    def is_token_revoked(jwt_header, jwt_payload):
        return db.session.get(RevokedToken, jwt_payload['jti']) is not None

    # ── Frontend Routes ───────────────────────────────────────────────────

    @app.route('/')
    def index():
        return send_from_directory(FRONTEND_DIR, 'index.html')

    @app.route('/login')
    def login_page():
        return send_from_directory(FRONTEND_DIR, 'login.html')

    @app.route('/dashboard')
    def dashboard_page():
        response = send_from_directory(FRONTEND_DIR, 'dashboard.html')
        response.headers['Cache-Control'] = 'no-store'
        return response

    # Serve any other static file (css, js, assets, etc.)
    @app.route('/<path:filename>')
    def static_files(filename):
        # Don't intercept /api/* routes
        if filename.startswith('api/'):
            from flask import abort
            abort(404)
        return send_from_directory(FRONTEND_DIR, filename)

    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('X-Frame-Options', 'DENY')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        if request.path.startswith('/api/'):
            response.headers['Cache-Control'] = 'no-store'
        if Config.IS_PRODUCTION:
            response.headers.setdefault('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
        return response

    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({'message': 'Too many requests. Please wait and try again.'}), 429

    # ── Create DB tables ──────────────────────────────────────────────────
    with app.app_context():
        from models.job_application import JobApplication
        from models.onboarding_state import OnboardingState
        db.create_all()
        print("Database tables ready.")

    return app


application = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("\n" + "="*50)
    print("Resume ATS Checker - Full Stack Server")
    print("="*50)
    print(f"Open in browser: http://localhost:{port}")
    print(f"Login page:      http://localhost:{port}/login")
    print(f"Dashboard:       http://localhost:{port}/dashboard")
    print(f"API base:        http://localhost:{port}/api")
    print("="*50 + "\n")
    application.run(host=os.environ.get('HOST', '127.0.0.1'), port=port, debug=Config.DEBUG)
