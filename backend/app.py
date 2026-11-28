
import os
import sys
import runpy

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

from models import (
    get_soil_types,
    soil_stats
)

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
# VERCEL DATASET IMPORT
# =========================================================

def ensure_vercel_dataset(app):
    """
    Import the included India Soil Dataset into a fresh
    temporary SQLite database on Vercel.

    This runs only when:
    1. The application is running on Vercel.
    2. The database contains no soil records.
    3. The Excel dataset and importer are available.

    Local development continues using its existing database.
    """

    if not Config.IS_VERCEL:
        return

    try:

        # -------------------------------------------------
        # CHECK EXISTING DATA
        # -------------------------------------------------

        stats = soil_stats()

        if stats.get("total_records", 0) > 0:

            app.logger.info(
                "Vercel SQLite database already contains "
                "%s soil records.",
                stats["total_records"]
            )

            return

        # -------------------------------------------------
        # LOCATE DATASET AND IMPORTER
        # -------------------------------------------------

        dataset_path = Path(Config.DATASET_PATH)

        importer_path = (
            BACKEND_DIR.parent
            / "scripts"
            / "import_dataset.py"
        )

        if not dataset_path.is_file():

            app.logger.warning(
                "India Soil Dataset not found: %s",
                dataset_path
            )

            return

        if not importer_path.is_file():

            app.logger.warning(
                "Dataset importer not found: %s",
                importer_path
            )

            return

        # -------------------------------------------------
        # RUN EXISTING DATASET IMPORTER
        # -------------------------------------------------

        app.logger.info(
            "Importing India Soil Dataset into "
            "the temporary Vercel database."
        )

        original_argv = sys.argv[:]

        try:

            # Ensure the importer uses Config.DATASET_PATH
            # instead of an unrelated runtime argument.
            sys.argv = [str(importer_path)]

            runpy.run_path(
                str(importer_path),
                run_name="__main__"
            )

        finally:

            # Restore original process arguments.
            sys.argv = original_argv

        # -------------------------------------------------
        # VERIFY IMPORT
        # -------------------------------------------------

        updated_stats = soil_stats()

        app.logger.info(
            "Dataset import completed. Total soil records: %s",
            updated_stats.get("total_records", 0)
        )

    except Exception:

        # Do not prevent the health endpoint or login page
        # from starting if dataset import fails.
        app.logger.exception(
            "Automatic Vercel soil dataset import failed."
        )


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

    try:

        init_db()

        app.logger.info(
            "Database initialized successfully: %s",
            Config.DB_PATH
        )

    except Exception:

        app.logger.exception(
            "Database initialization failed."
        )

        raise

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
    # AUTOMATIC SOIL DATASET IMPORT ON VERCEL
    # -----------------------------------------------------

    ensure_vercel_dataset(app)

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

        stats = soil_stats()

        return jsonify({

            "success": True,

            "data": {

                "total_records": stats["total_records"],

                "total_states": stats["total_states"],

                "total_cities": stats["total_cities"],

                "total_soil_types": len(
                    get_soil_types()
                ),

                "ai_configured": bool(
                    Config.OPENROUTER_API_KEY
                ),

                "ai_model": Config.OPENROUTER_MODEL

            }

        })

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

        # Check actual user authentication.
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
    def no_store(resp):

        # Avoid cached protected pages after logout.
        if (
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
