
import sys

from datetime import timedelta
from pathlib import Path


# =========================================================
# PROJECT PATH
# =========================================================

BACKEND_DIR = Path(__file__).resolve().parent

# Add backend directory to Python import path.
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


# =========================================================
# FLASK IMPORTS
# =========================================================

from flask import (
    Flask,
    jsonify,
    redirect,
    request,
    send_from_directory,
    session
)

from flask_cors import CORS
from werkzeug.exceptions import HTTPException


# =========================================================
# PROJECT IMPORTS
# =========================================================

from config import Config
from database import init_db

from models import soil_stats

from routes.analytics import analytics_bp
from routes.auth import auth_bp
from routes.report import report_bp
from routes.scan import scan_bp
from routes.soil import soil_bp
from routes.user import user_bp
from routes.intelligence import intelligence_bp

from utils import current_user


# =========================================================
# PAGE CONFIGURATION
# =========================================================

PROTECTED_PAGES = {
    "dashboard",
    "search-scan",
    "analytics",
    "history",
    "recommendations",
    "yield-projection",
    "historical-comparison",
    "export-report",
    "marketplace",
    "profile",
    "crop-reference",
    "soil-intelligence"
}

AUTH_PAGES = {
    "login",
    "signup"
}

FRONTEND_DIR = Config.FRONTEND_DIR


# =========================================================
# CREATE FLASK APPLICATION
# =========================================================

def create_app():

    app = Flask(
        __name__,
        static_folder=None
    )

    # -----------------------------------------------------
    # SECURITY CHECK
    # -----------------------------------------------------

    if Config.IS_VERCEL and not Config.SECRET_KEY:

        raise RuntimeError(
            "SECRET_KEY environment variable is missing. "
            "Configure it in Vercel Project Settings."
        )

    if not Config.SECRET_KEY:

        raise RuntimeError(
            "Flask SECRET_KEY is not configured."
        )

    # -----------------------------------------------------
    # FLASK CONFIGURATION
    # -----------------------------------------------------

    app.config.from_object(Config)

    app.config.update(

        SECRET_KEY=Config.SECRET_KEY,

        SESSION_COOKIE_HTTPONLY=True,

        SESSION_COOKIE_SECURE=Config.IS_VERCEL,

        SESSION_COOKIE_SAMESITE="Lax",

        PERMANENT_SESSION_LIFETIME=timedelta(
            days=7
        ),

        MAX_CONTENT_LENGTH=Config.MAX_CONTENT_LENGTH

    )

    # -----------------------------------------------------
    # DATABASE INITIALIZATION
    # -----------------------------------------------------

    if Config.IS_VERCEL:

        # Production uses the already-created Neon schema.
        # Do not run CREATE TABLE / CREATE INDEX statements
        # every time a Vercel serverless instance starts.

        app.logger.info(
            "Using existing Neon PostgreSQL production schema."
        )

    else:

        # Keep automatic initialization for local development.
        init_db()

        app.logger.info(
            "Local database initialized successfully."
        )

    # -----------------------------------------------------
    # CREATE UPLOAD DIRECTORY
    # -----------------------------------------------------

    try:

        Config.UPLOAD_FOLDER.mkdir(
            parents=True,
            exist_ok=True
        )

    except OSError:

        app.logger.exception(
            "Unable to create image upload directory."
        )

        raise

    # -----------------------------------------------------
    # CORS CONFIGURATION
    # -----------------------------------------------------

    allowed_origins = Config.CORS_ORIGINS or ["*"]

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": allowed_origins
            }
        },
        supports_credentials=True
    )

    # -----------------------------------------------------
    # REGISTER BLUEPRINTS
    # -----------------------------------------------------

    blueprints = (

        auth_bp,
        soil_bp,
        scan_bp,
        analytics_bp,
        user_bp,
        report_bp,
        intelligence_bp

    )

    for blueprint in blueprints:

        app.register_blueprint(
            blueprint
        )

    # =====================================================
    # PUBLIC DASHBOARD OVERVIEW
    # =====================================================

    @app.get("/api/public/overview")
    def public_overview():

        # One database query retrieves all dashboard statistics.
        stats = soil_stats()

        response = jsonify({

            "success": True,

            "data": {

                "total_records": stats["total_records"],

                "total_states": stats["total_states"],

                "total_cities": stats["total_cities"],

                "total_soil_types": stats["total_soil_types"],

                "ai_configured": bool(
                    Config.OPENROUTER_API_KEY
                ),

                "ai_model": Config.OPENROUTER_MODEL

            }

        })

        # This endpoint contains public dataset statistics only.
        # Cache at Vercel's CDN for five minutes.
        # Allow stale data while Vercel refreshes the response.

        response.headers["Cache-Control"] = (
            "public, max-age=60, "
            "s-maxage=300, "
            "stale-while-revalidate=600"
        )

        return response

    # =====================================================
    # HEALTH CHECK
    # =====================================================

    @app.get("/api/health")
    def health():

        return jsonify({

            "success": True,

            "data": {

                "status": "ok",

                "environment": (
                    "vercel"
                    if Config.IS_VERCEL
                    else "local"
                )

            }

        })

    # =====================================================
    # HOME PAGE
    # =====================================================

    @app.get("/")
    def home():

        user = current_user()

        if user:

            return redirect("/dashboard")

        session.clear()

        return redirect("/login")

    # =====================================================
    # FRONTEND PAGE ROUTING
    # =====================================================

    @app.get("/<page>")
    def page(page):

        user = (
            current_user()
            if page in PROTECTED_PAGES or page in AUTH_PAGES
            else None
        )

        # Protected page authentication.
        if page in PROTECTED_PAGES and not user:

            session.clear()

            return redirect("/login")

        # Authenticated users do not need login pages.
        if page in AUTH_PAGES and user:

            return redirect("/dashboard")

        if page in AUTH_PAGES and not user:

            session.clear()

        # Serve application pages.
        if page in PROTECTED_PAGES or page in AUTH_PAGES:

            return send_from_directory(
                FRONTEND_DIR,
                f"{page}.html"
            )

        return serve_asset(page)

    # =====================================================
    # FRONTEND ASSET ROUTING
    # =====================================================

    @app.get("/<path:filename>")
    def assets(filename):

        return serve_asset(filename)

    def serve_asset(filename):

        target = (
            FRONTEND_DIR / filename
        ).resolve()

        # Prevent access outside the frontend directory.
        try:

            target.relative_to(
                FRONTEND_DIR.resolve()
            )

        except ValueError:

            return jsonify({

                "success": False,

                "message": "Not found."

            }), 404

        if not target.is_file():

            return jsonify({

                "success": False,

                "message": "Not found."

            }), 404

        return send_from_directory(
            FRONTEND_DIR,
            filename
        )

    # =====================================================
    # RESPONSE CACHE CONTROL
    # =====================================================

    @app.after_request
    def response_cache_control(resp):

        # Public dashboard overview is safe to cache.
        if (
            request.path == "/api/public/overview"
            and request.method == "GET"
        ):

            resp.headers["Cache-Control"] = (
                "public, max-age=60, "
                "s-maxage=300, "
                "stale-while-revalidate=600"
            )

        # Do not cache personal information, authenticated
        # API responses, or protected HTML pages.
        elif (
            resp.mimetype == "text/html"
            or request.path.startswith("/api/")
        ):

            resp.headers.setdefault(
                "Cache-Control",
                "no-store"
            )

        return resp

    # =====================================================
    # IMAGE UPLOAD ERROR
    # =====================================================

    @app.errorhandler(413)
    def too_large(_):

        return jsonify({

            "success": False,

            "message": (
                "Image is too large. "
                "Maximum size is 8 MB."
            )

        }), 413

    # =====================================================
    # GENERAL ERROR HANDLER
    # =====================================================

    @app.errorhandler(Exception)
    def on_error(error):

        if isinstance(error, HTTPException):

            return jsonify({

                "success": False,

                "message": error.description

            }), error.code

        app.logger.exception(
            "Unhandled server error"
        )

        return jsonify({

            "success": False,

            "message": (
                "Something went wrong on the server."
            )

        }), 500

    return app


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

app = create_app()


# =========================================================
# LOCAL DEVELOPMENT
# =========================================================

if __name__ == "__main__":

    print(
        "AgriVision AI backend running -> "
        "http://127.0.0.1:5000"
    )

    print(
        "Frontend -> "
        "http://127.0.0.1:5000/login"
    )

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=Config.FLASK_DEBUG

    )
