"""Evidence-aware soil intelligence, crop-fit heuristics and action planning.

Scores are transparent screening indicators, not validated yield predictions.
Image observations never become chemical or nutrient measurements.
"""
from services.soil_service import build_recommendations

DISCLAIMER = (
    "Image observations describe visible appearance only. Soil type, pH and moisture "
    "are regional dataset references, not direct measurements of this uploaded sample. "
    "Crop fit scores are indicative screening heuristics, not validated yield forecasts. "
    "Confirm field conditions with an accredited soil laboratory and local agricultural "
    "extension expert before fertilizer, lime or crop decisions."
)

# Broad screening ranges used only to explain indicative fit. They are not
# location-specific recommendations and should be calibrated before production use.
CROP_GUIDES = {
    "rice": (5.0, 7.0, 35, 80, "Generally tolerates acidic soils and benefits from reliable water availability."),
    "wheat": (6.0, 7.5, 15, 35, "Generally prefers near-neutral soil and a well-managed, non-waterlogged root zone."),
    "sugarcane": (6.0, 7.5, 25, 60, "A long-duration crop that needs sustained moisture and suitable drainage."),
    "maize": (5.5, 7.5, 20, 45, "Generally performs best in well-drained soil with adequate moisture."),
    "pulses": (6.0, 7.5, 15, 40, "Many pulses prefer well-drained soil; exact tolerance varies by species."),
    "oilseeds": (5.5, 7.5, 15, 40, "Oilseed requirements vary by crop; avoid assuming one common nutrient or water need."),
    "jute": (5.5, 7.0, 30, 65, "Often grown in warm, humid conditions with dependable moisture."),
    "millets": (5.0, 7.5, 10, 30, "Many millet crops tolerate relatively dry conditions; species and season matter."),
    "groundnut": (5.5, 7.0, 15, 35, "Generally needs loose, well-drained soil; soil texture is not established by this image."),
    "potato": (5.0, 6.5, 20, 40, "Often prefers mildly acidic soil and good drainage."),
    "vegetables": (5.5, 7.0, 20, 45, "Requirements vary substantially by vegetable and cultivar."),
    "tobacco": (5.5, 7.0, 15, 35, "Crop quality and suitability are strongly dependent on local conditions and management."),
    "ragi": (5.0, 7.5, 10, 35, "Often grown under rainfed conditions; local variety and season are important."),
}


def _num(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _clamp(value, low=0, high=100):
    return max(low, min(high, value))


def _crop_key(name):
    n = name.lower()
    for key in CROP_GUIDES:
        if key in n or (key == "pulses" and "pulse" in n) or (key == "oilseeds" and "oilseed" in n):
            return key
    return None


def _crop_rankings(crops, ph, moisture):
    ranked = []
    for crop in crops:
        key = _crop_key(crop)
        if not key:
            ranked.append({
                "name": crop, "score": None, "rating": "Regional reference",
                "reason": "Listed in the selected regional dataset. No crop-specific screening rule is available, so a numeric score is not assigned."
            })
            continue
        pmin, pmax, mmin, mmax, note = CROP_GUIDES[key]
        parts, reasons = [], []
        if ph is not None:
            pcenter = (pmin + pmax) / 2
            phalf = max((pmax - pmin) / 2, 0.1)
            pscore = max(0, 100 - (abs(ph - pcenter) / phalf) * 20)
            parts.append(pscore)
            reasons.append("regional average pH is closer to the broad screening midpoint" if pmin <= ph <= pmax else "regional average pH is outside the broad screening band")
        if moisture is not None:
            mcenter = (mmin + mmax) / 2
            mhalf = max((mmax - mmin) / 2, 1)
            mscore = max(0, 100 - (abs(moisture - mcenter) / mhalf) * 20)
            parts.append(mscore)
            reasons.append("regional average moisture is closer to the broad screening midpoint" if mmin <= moisture <= mmax else "regional average moisture is outside the broad screening band")
        # Regional inclusion is the evidence that this crop is locally recorded.
        score = round(_clamp(sum(parts) / len(parts))) if parts else None
        rating = ("Higher indicative fit" if score >= 80 else "Moderate indicative fit" if score >= 60 else "Review conditions") if score is not None else "Regional reference"
        ranked.append({"name": crop, "score": score, "rating": rating,
                       "reason": f"Listed for this region; {'; '.join(reasons) if reasons else 'no pH/moisture values available'}. {note}"})
    return sorted(ranked, key=lambda x: (x["score"] is None, -(x["score"] or 0), x["name"]))


def _issues(profile, observations):
    issues = []
    ph = _num(profile.get("ph_avg")) if profile else None
    moisture = _num(profile.get("moisture_avg")) if profile else None
    ph_class = str((profile or {}).get("ph_class") or "").lower()
    moisture_class = str((profile or {}).get("moisture_class") or "").lower()
    if ph is not None and (ph < 6.0 or "acid" in ph_class):
        issues.append({"level": "Check", "title": "Regional acidity signal",
                       "evidence": f"Selected dataset profile reports average pH {ph:g} ({(profile or {}).get('ph_class') or 'acidic range'}).",
                       "meaning": "Acidity can affect nutrient availability, but the actual field pH and lime requirement must be laboratory-tested.",
                       "next_step": "Request field-specific pH, buffer pH and lime-requirement testing before applying lime."})
    elif ph is not None and (ph > 7.5 or "alkaline" in ph_class):
        issues.append({"level": "Check", "title": "Regional alkalinity signal",
                       "evidence": f"Selected dataset profile reports average pH {ph:g} ({(profile or {}).get('ph_class') or 'alkaline range'}).",
                       "meaning": "High pH can influence nutrient availability; salinity is not established by pH alone.",
                       "next_step": "Test pH and electrical conductivity; select amendments only from test results."})
    if moisture is not None and (moisture < 20 or "dry" in moisture_class):
        issues.append({"level": "Monitor", "title": "Low regional moisture reference",
                       "evidence": f"Dataset average moisture is {moisture:g}% ({(profile or {}).get('moisture_class') or 'low'}).",
                       "meaning": "The regional reference suggests checking water availability; it is not a current field reading.",
                       "next_step": "Check root-zone moisture and crop stage before adjusting irrigation."})
    elif moisture is not None and (moisture > 65 or "wet" in moisture_class):
        issues.append({"level": "Monitor", "title": "High regional moisture reference",
                       "evidence": f"Dataset average moisture is {moisture:g}% ({(profile or {}).get('moisture_class') or 'high'}).",
                       "meaning": "Excess water may affect aeration in some fields, but local drainage is not measured here.",
                       "next_step": "Inspect field drainage and watch for standing water or waterlogging."})
    obs_text = " ".join(str(x).lower() for x in observations)
    if any(k in obs_text for k in ("stone", "stony", "gravel")):
        issues.append({"level": "Visual cue", "title": "Visible coarse fragments",
                       "evidence": "The image description mentions stones or coarse fragments.",
                       "meaning": "Visible stones may affect seedbed preparation in the photographed area; the image cannot quantify their proportion.",
                       "next_step": "Inspect several points in the field before deciding on tillage or crop establishment."})
    if any(k in obs_text for k in ("clump", "clod", "compact")):
        issues.append({"level": "Visual cue", "title": "Clumpy surface appearance",
                       "evidence": "The image description mentions clumps or clods.",
                       "meaning": "Clods can occur for many reasons, including moisture at sampling or tillage; compaction cannot be diagnosed from this image alone.",
                       "next_step": "Check soil structure and compaction in the field at suitable moisture conditions."})
    if not issues:
        issues.append({"level": "No confirmed issue", "title": "No specific issue established",
                       "evidence": "Available image observations and regional profile do not establish a specific soil problem.",
                       "meaning": "Absence of a detected issue is not proof that the soil is problem-free.",
                       "next_step": "Use a representative soil test and field inspection to identify constraints."})
    return issues


def build_intelligence(scan):
    profile = scan.get("profile") or {}
    visual = scan.get("visual_analysis") or {}
    observations = visual.get("observations") or []
    soil_type = profile.get("soil_type") or scan.get("soil_type") or "Not available"
    ph, moisture = _num(profile.get("ph_avg")), _num(profile.get("moisture_avg"))
    typical = [x.strip() for x in str(profile.get("typical_crops") or "").split(",") if x.strip()]
    crops = _crop_rankings(typical, ph, moisture)

    actions = []
    if ph is not None and ph < 6.0:
        actions.append({"priority": "High", "title": "Verify soil acidity",
                        "detail": "The regional dataset average is acidic. Request a laboratory pH and lime-requirement test before applying lime.",
                        "why": "The selected regional profile reports an acidic average; it is not a measurement of this field."})
    elif ph is not None and ph > 7.5:
        actions.append({"priority": "High", "title": "Check alkaline and salinity risk",
                        "detail": "Test pH and electrical conductivity before choosing amendments.",
                        "why": "The regional dataset average is alkaline; pH alone does not diagnose salinity."})
    else:
        actions.append({"priority": "Medium", "title": "Confirm field pH",
                        "detail": "Collect a representative soil sample and confirm pH before major input decisions.",
                        "why": "Regional pH averages cannot replace a field-specific test."})
    if moisture is not None:
        detail = ("The regional reference is relatively low. Check root-zone moisture and crop stage before irrigation changes." if moisture < 20 else
                  "The regional reference is high. Inspect drainage and standing water in the field." if moisture > 65 else
                  "The regional reference is moderate. Monitor field moisture as weather and crop stage change.")
        actions.append({"priority": "Medium", "title": "Review water management", "detail": detail,
                        "why": f"The selected dataset profile reports average moisture of {moisture:g}%; this is not live sensor data."})
    actions.append({"priority": "High", "title": "Test nutrients before applying fertilizer",
                    "detail": "Obtain available nitrogen, phosphorus, potassium and organic-carbon results from a laboratory.",
                    "why": "The photograph and current regional profile do not contain measured N-P-K or organic-carbon values."})
    actions.append({"priority": "Medium", "title": "Protect soil structure",
                    "detail": "Consider locally suitable organic-matter, residue-retention and erosion-control practices based on field conditions.",
                    "why": "These practices can support soil structure, but the best choice depends on local field inspection."})

    interpretation = ("The image model reported the visible characteristics listed below. They describe surface appearance only; "
                      "they cannot establish soil chemistry, fertility, texture class or moisture percentage.") if observations else \
                     "No detailed visual observations were stored for this scan."

    ph_gauge = {"value": ph, "min": 0, "max": 14, "label": "Regional pH reference"}
    moisture_gauge = {"value": moisture, "min": 0, "max": 100, "label": "Regional moisture reference"}
    return {
        "title": "Soil Intelligence Report", "scan_id": scan.get("id"),
        "location": {"state_ut": scan.get("state_ut"), "city": scan.get("city"), "region": profile.get("region")},
        "confidence_percent": round((_num(scan.get("confidence")) or 0) * 100),
        "visual": {"observations": observations, "interpretation": interpretation},
        "dataset": {
            "soil_type": soil_type, "ph_min": profile.get("ph_min"), "ph_max": profile.get("ph_max"),
            "ph_avg": profile.get("ph_avg"), "ph_class": profile.get("ph_class"),
            "moisture_min": profile.get("moisture_min"), "moisture_max": profile.get("moisture_max"),
            "moisture_avg": profile.get("moisture_avg"), "moisture_class": profile.get("moisture_class"),
            "typical_crops": typical, "source": "AgriVision-AI India Soil Dataset",
            "gauges": {"ph": ph_gauge, "moisture": moisture_gauge}
        },
        "crop_recommendations": crops,
        "crop_score_method": "Indicative screening index: crops listed in the selected regional dataset are assessed against broad, generic pH and moisture screening bands. It is not a validated agronomic model, yield forecast or farm-specific suitability rating.",
        "problem_detection": _issues(profile, observations),
        "actions": actions,
        "general_guidance": build_recommendations(profile).get("items", []) if profile else [],
        "disclaimer": DISCLAIMER
    }
