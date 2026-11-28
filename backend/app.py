import os
import sys
from datetime import timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from flask import Flask, jsonify, redirect, request, send_from_directory, session
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from config import Config
from database import init_db
from models import get_soil_types, soil_stats
from routes.analytics import analytics_bp
from routes.auth import auth_bp
from routes.report import report_bp
from routes.scan import scan_bp
from routes.soil import soil_bp
from routes.user import user_bp
from routes.intelligence import intelligence_bp
from utils import current_user

PROTECTED_PAGES = {"dashboard", "search-scan", "analytics", "history", "recommendations",
                   "yield-projection", "historical-comparison", "export-report", "marketplace", "profile", "crop-reference", "soil-intelligence"}
AUTH_PAGES = {"login", "signup"}
FRONTEND_DIR = Config.FRONTEND_DIR


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(days=7),
        MAX_CONTENT_LENGTH=Config.MAX_CONTENT_LENGTH,
    )
    init_db()
    Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    CORS(app, resources={r"/api/*": {"origins": os.getenv("CORS_ORIGINS", "*").split(",")}},
         supports_credentials=True)

    for bp in (auth_bp, soil_bp, scan_bp, analytics_bp, user_bp, report_bp, intelligence_bp):
        app.register_blueprint(bp)

    @app.get("/api/public/overview")
    def public_overview():
        stats = soil_stats()
        return jsonify({"success": True, "data": {
            "total_records": stats["total_records"],
            "total_states": stats["total_states"],
            "total_cities": stats["total_cities"],
            "total_soil_types": len(get_soil_types()),
            "ai_configured": bool(Config.OPENROUTER_API_KEY),
            "ai_model": Config.OPENROUTER_MODEL,
        }})

    @app.get("/api/health")
    def health():
        return jsonify({"success": True, "data": {"status": "ok"}})

    @app.get("/")
    def home():
        # Do not trust the presence of a session key alone. A stale cookie can
        # contain a user_id that no longer exists in the current database, which
        # otherwise causes / -> /dashboard -> /login -> /dashboard loops.
        user = current_user()
        if user:
            return redirect("/dashboard")
        session.clear()
        return redirect("/login")

    @app.get("/<page>")
    def page(page):
        user = current_user() if (page in PROTECTED_PAGES or page in AUTH_PAGES) else None
        if page in PROTECTED_PAGES and not user:
            session.clear()
            return redirect("/login")            # server-side route protection
        if page in AUTH_PAGES and user:
            return redirect("/dashboard")        # authenticated users skip login
        if page in AUTH_PAGES and not user:
            session.clear()
        if page in PROTECTED_PAGES or page in AUTH_PAGES:
            return send_from_directory(FRONTEND_DIR, f"{page}.html")
        return serve_asset(page)

    @app.get("/<path:filename>")
    def assets(filename):
        return serve_asset(filename)

    def serve_asset(filename):
        target = (FRONTEND_DIR / filename).resolve()
        try:
            target.relative_to(FRONTEND_DIR.resolve())
        except ValueError:
            return jsonify({"success": False, "message": "Not found."}), 404
        if not target.is_file():
            return jsonify({"success": False, "message": "Not found."}), 404
        return send_from_directory(FRONTEND_DIR, filename)

    @app.after_request
    def no_store(resp):
        # Back button must never show a cached protected page after logout.
        if resp.mimetype == "text/html" or request.path.startswith("/api/"):
            resp.headers.setdefault("Cache-Control", "no-store")
        return resp

    @app.errorhandler(413)
    def too_large(_):
        return jsonify({"success": False, "message": "Image is too large. Maximum size is 8 MB."}), 413

    @app.errorhandler(Exception)
    def on_error(error):
        if isinstance(error, HTTPException):
            return jsonify({"success": False, "message": error.description}), error.code
        app.logger.exception("Unhandled server error")
        return jsonify({"success": False, "message": "Something went wrong on the server."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    print("AgriVision-AI backend running  ->  http://127.0.0.1:5000")
    print("Frontend is served by the same server -> open http://127.0.0.1:5000/login")
    app.run(host="127.0.0.1", port=5000, debug=os.getenv("FLASK_DEBUG") == "1")
    