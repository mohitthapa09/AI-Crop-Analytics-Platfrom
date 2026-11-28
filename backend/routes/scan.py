
import json
import uuid
import time

from flask import Blueprint, request, send_from_directory
from werkzeug.utils import secure_filename

from config import Config
from models import (
    create_scan,
    get_profile,
    get_scan_detail,
    list_scans,
    save_analysis
)
from services.ai_service import AIServiceError, analyze_soil_image
from services.blur_detection import detect_blur
from services.image_enhancement import enhance_image
from services.soil_service import build_recommendations
from utils import fail, login_required, ok


scan_bp = Blueprint("scan", __name__, url_prefix="/api")


@scan_bp.post("/scan/upload")
@login_required
def upload(user):

    # Start measuring the complete backend scan request
    request_start = time.perf_counter()

    file = request.files.get("image")

    if not file or not file.filename:
        return fail("Please upload a soil image.")

    original = secure_filename(file.filename)
    ext = original.rsplit(".", 1)[-1].lower() if "." in original else ""

    if ext not in Config.ALLOWED_EXTENSIONS:
        return fail("Unsupported file type. Please upload a JPG, JPEG, PNG or WEBP image.")

    mime = (file.mimetype or "").split(";")[0].strip().lower()

    mime_by_extension = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp"
    }

    mime = mime or mime_by_extension.get(ext, "image/jpeg")

    if mime not in Config.ALLOWED_MIMES:
        return fail("The file does not look like a valid image.")

    image_bytes = file.read()

    if not image_bytes:
        return fail("The uploaded file is empty.")

    state_ut = (request.form.get("state_ut") or "").strip()
    city = (request.form.get("city") or "").strip()
    crop = (request.form.get("crop") or "").strip()

    # Image quality checking and enhancement
    try:
        quality = detect_blur(image_bytes)
        enhanced = quality["blur_detected"]

        if enhanced:
            image_bytes = enhance_image(image_bytes, "." + ext)

    except ValueError as exc:
        return fail(str(exc), 400)

    except Exception:
        return fail("Could not assess or enhance the uploaded image.", 422)

    # AI image analysis
    try:
        ai = analyze_soil_image(image_bytes, mime)

    except AIServiceError as exc:
        import traceback

        print("\n========== AI SERVICE ERROR ==========")
        traceback.print_exc()
        print("Message:", str(exc))
        print("======================================")

        return fail(str(exc), 502)

    except Exception as exc:
        import traceback

        print("\n========== UNKNOWN ERROR ==========")
        traceback.print_exc()
        print("Message:", str(exc))
        print("===================================")

        return fail("Internal server error.", 500)

    if not ai["is_soil"]:
        return fail("Invalid soil image. Please upload a clear soil sample image.", 422)

    if ai["confidence"] < Config.MIN_SOIL_CONFIDENCE:
        return fail(
            "Unable to confidently identify soil (%.0f%% confidence). "
            "Please upload a clearer image." % (ai["confidence"] * 100),
            422
        )

    # Soil profile and recommendations
    profile = get_profile(state_ut, city) if state_ut and city else None

    recommendations = (
        build_recommendations(profile) if profile else
        {
            "label": "General dataset-based guidance",
            "items": [
                "Select a state and city with your scan to add "
                "dataset-based recommendations."
            ]
        }
    )

    # Save uploaded image
    Config.UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4().hex}.{ext}"

    (Config.UPLOAD_FOLDER / stored_name).write_bytes(image_bytes)

    # Save scan and analysis in database
    scan_id = create_scan(
        user["id"],
        stored_name,
        state_ut or None,
        city or None,
        crop or None,
        profile["soil_type"] if profile else None
    )

    save_analysis(
        scan_id,
        json.dumps({
            "is_soil": True,
            "observations": ai["observations"]
        }),
        ai["confidence"],
        json.dumps(recommendations)
    )

    # Prepare response data
    response_data = {
        "scan_id": scan_id,
        "created_at": get_scan_detail(scan_id)["created_at"],
        "image_url": f"/api/scan/image/{stored_name}",
        "ai": {
            "is_soil": True,
            "confidence": ai["confidence"],
            "observations": ai["observations"]
        },
        "profile": profile,
        "recommendations": recommendations,
        "crop": crop or None,
        "image_quality": {
            "blur_detected": quality["blur_detected"],
            "enhancement_applied": enhanced,
            "blur_score": quality["blur_score"],
            "threshold": quality["threshold"]
        }
    }

    # Calculate total backend processing time
    total_time = time.perf_counter() - request_start

    print("\n========== SCAN PERFORMANCE ==========")
    print(f"Total scan time: {total_time:.3f} seconds")
    print(f"Total scan time: {total_time * 1000:.2f} milliseconds")
    print("======================================\n")

    return ok(response_data)


@scan_bp.get("/scan/image/<name>")
def serve_image(name):

    if "/" in name or "\\" in name or ".." in name:
        return fail("Invalid image path.", 404)

    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""

    if ext not in Config.ALLOWED_EXTENSIONS:
        return fail("Invalid image path.", 404)

    return send_from_directory(Config.UPLOAD_FOLDER, name)


@scan_bp.get("/scans")
@login_required
def scans(user):

    return ok({
        "scans": list_scans(user["id"])
    })


@scan_bp.get("/scans/<int:scan_id>")
@login_required
def scan_detail(user, scan_id):

    detail = get_scan_detail(scan_id)

    if not detail or detail["user_id"] != user["id"]:
        return fail("Scan not found.", 404)

    return ok({
        "scan": detail
    })
