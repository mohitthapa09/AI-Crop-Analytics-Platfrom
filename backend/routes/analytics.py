from flask import Blueprint, request

from models import count_user_scans, crop_counts, filtered_analytics, group_counts, soil_stats, get_soil_types
from utils import login_required, ok

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


def _filters():
    state = (request.args.get("state") or "").strip() or None
    city = (request.args.get("city") or "").strip() or None
    soil_type = (request.args.get("soil_type") or "").strip() or None
    crop = (request.args.get("crop") or "").strip() or None
    if soil_type and soil_type.lower() == "all":
        soil_type = None
    return state, city, soil_type, crop


@analytics_bp.get("")
@login_required
def analytics(user):
    state, city, soil_type, crop = _filters()
    if any((state, city, soil_type, crop)):
        data = filtered_analytics(state=state, city=city, soil_type=soil_type, crop=crop)
        return ok({
            "dataset": data["dataset"],
            "user": {"total_scans": count_user_scans(user["id"])},
            "soil_types": [x["label"] for x in data["soil_types"]],
            "charts": data["charts"],
            "profile_summary": data["profile_summary"],
            "filters": {"state": state or "", "city": city or "", "soil_type": soil_type or "", "crop": crop or ""},
        })

    return ok({
        "dataset": soil_stats(),
        "user": {"total_scans": count_user_scans(user["id"])},
        "soil_types": get_soil_types(),
        "charts": {
            "soil_type": group_counts("soil_type"),
            "ph_class": group_counts("ph_class"),
            "moisture_class": group_counts("moisture_class"),
            "states": group_counts("state_ut")[:10],
            "crops": crop_counts()[:12],
        },
        "filters": {"state": "", "city": "", "soil_type": "", "crop": ""},
    })
