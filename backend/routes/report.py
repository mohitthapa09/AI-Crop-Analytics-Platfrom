from flask import Blueprint

from models import get_scan_detail
from utils import fail, login_required, ok

report_bp = Blueprint("report", __name__, url_prefix="/api")
DISCLAIMER = ("Dataset information is based on the AgriVision-AI India Soil Dataset. "
              "AI visual analysis is not a substitute for laboratory soil testing.")


@report_bp.get("/export/<int:scan_id>")
@login_required
def export(user, scan_id):
    detail = get_scan_detail(scan_id)
    if not detail or detail["user_id"] != user["id"]:
        return fail("Scan not found.", 404)
    return ok({"report": {
        "brand": {"logo": "AV-AI", "name": "AgriVision-AI"},
        "user": {"name": user["name"], "email": user["email"]},
        "scan": {"id": detail["id"], "created_at": detail["created_at"], "crop": detail["crop"],
                 "state_ut": detail["state_ut"], "city": detail["city"], "status": detail["status"]},
        "profile": detail["profile"],
        "ai": {"visual_analysis": detail.get("visual_analysis") or {}, "confidence": detail.get("confidence")},
        "recommendations": detail.get("recommendations"),
        "disclaimer": DISCLAIMER,
    }})