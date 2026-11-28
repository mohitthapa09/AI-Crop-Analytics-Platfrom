LABEL = "General dataset-based guidance"

_SOIL_NOTES = [
    ("alluvial", "Alluvial soils are generally deep and fertile; they suit most cereals, pulses "
                 "and vegetables listed for this region."),
    ("black", "Black soils retain moisture well; watch for waterlogging after heavy rain and "
              "sow at the right soil moisture level."),
    ("red", "Red soils are usually well drained but low in organic matter; regular composting helps."),
    ("laterite", "Laterite soils are porous and often acidic; organic enrichment and careful "
                 "irrigation help."),
    ("arid", "Arid/desert soils drain very quickly; mulching and efficient irrigation are important."),
    ("desert", "Arid/desert soils drain very quickly; mulching and efficient irrigation are important."),
    ("saline", "Saline/alkaline soils need reclamation guidance from a soil lab before sowing "
               "sensitive crops."),
    ("mountain", "Mountain soils need slope-stability and erosion-control practices."),
    ("forest", "Forest soils are organic-rich; conserve soil cover to prevent erosion."),
    ("peaty", "Peaty/marshy soils are organic and wet; drainage improvement is usually needed."),
]


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def build_recommendations(profile):
    """Dataset-derived guidance ONLY (Soil Type, pH class, Moisture class, Typical Crops).
    No fertilizer quantities, no invented measurements."""
    items = []
    ph_avg = _num(profile.get("ph_avg"))
    ph_class = (profile.get("ph_class") or "").strip().lower()
    acidic = "acid" in ph_class or (ph_avg is not None and ph_avg < 6.0)
    alkaline = not acidic and ("alkaline" in ph_class or "saline" in ph_class
                               or (ph_avg is not None and ph_avg > 7.5))
    if acidic:
        items.append("Dataset pH indicates acidic soil: consider liming/acid-amending practices and "
                     "acid-tolerant varieties (confirm rates with a laboratory test).")
    elif alkaline:
        items.append("Dataset pH indicates alkaline/saline soil: prefer tolerant varieties and "
                     "confirm amendment needs with a laboratory test.")
    else:
        items.append("Dataset pH is in a near-neutral range that suits most crops listed for this region.")

    moisture_avg = _num(profile.get("moisture_avg"))
    m_class = (profile.get("moisture_class") or "").strip().lower()
    if "low" in m_class or "dry" in m_class or (not m_class and moisture_avg is not None and moisture_avg < 25):
        items.append("Dataset moisture is low: plan irrigation scheduling and surface mulching to "
                     "conserve water.")
    elif "high" in m_class or "wet" in m_class or (not m_class and moisture_avg is not None and moisture_avg > 70):
        items.append("Dataset moisture is high: ensure drainage (raised beds/field channels) to "
                     "avoid root damage.")
    else:
        items.append("Dataset moisture is in a moderate range: maintain current water management and "
                     "monitor during dry spells.")

    soil_type = (profile.get("soil_type") or "").lower()
    for key, note in _SOIL_NOTES:
        if key in soil_type:
            items.append(note)
            break

    crops = (profile.get("typical_crops") or "").strip()
    if crops:
        items.append(f"Typical crops for this area (dataset): {crops}. Align variety choice and "
                     f"sowing windows with these records.")

    items.append("Confirm with a laboratory soil test before major input decisions.")
    return {"label": LABEL, "items": items[:8]}