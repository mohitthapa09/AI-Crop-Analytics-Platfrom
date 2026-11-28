from flask import Blueprint, request

from models import create_search_history, get_cities, get_crops, get_profile, get_soil_types, get_states, search_soil
from services.soil_service import build_recommendations
from utils import fail, login_required, ok

soil_bp = Blueprint("soil", __name__, url_prefix="/api/soil")


@soil_bp.get("/states")
@login_required
def states(user):
    return ok({"states": get_states()})


@soil_bp.get("/cities")
@login_required
def cities(user):
    state = (request.args.get("state") or "").strip()
    if not state:
        return ok({"cities": []})
    return ok({"cities": get_cities(state)})


@soil_bp.get("/types")
@login_required
def soil_types(user):
    return ok({"soil_types": get_soil_types()})


@soil_bp.get("/crops")
@login_required
def crops(user):
    return ok({"crops": get_crops()})


@soil_bp.get("/search")
@login_required
def search(user):
    state = (request.args.get("state") or "").strip() or None
    city = (request.args.get("city") or "").strip() or None
    soil_type = (request.args.get("soil_type") or "").strip() or None
    crop = (request.args.get("crop") or "").strip() or None
    if soil_type and soil_type.lower() == "all":
        soil_type = None
    if not state:
        return fail("Please select a state / UT.")
    rows = search_soil(state=state, city=city, soil_type=soil_type, crop=crop)
    create_search_history(user["id"], state, city, crop, soil_type, len(rows))
    if not rows:
        return fail("No soil profile found for this selection.", 404)
    return ok({"profile": rows[0], "matches": len(rows)})


@soil_bp.get("/recommendations")
@login_required
def recommendations(user):
    state = (request.args.get("state") or "").strip()
    city = (request.args.get("city") or "").strip()
    if not state or not city:
        return fail("Please select both a state and city.")
    profile = get_profile(state, city)
    if not profile:
        return fail("No soil profile found for this location.", 404)
    return ok({"profile": profile, "recommendations": build_recommendations(profile)})


@soil_bp.get("/history")
@login_required
def history(user):
    from models import list_search_history
    return ok({"searches": list_search_history(user["id"])})
