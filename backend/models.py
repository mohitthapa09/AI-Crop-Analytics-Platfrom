import json

from werkzeug.security import check_password_hash, generate_password_hash

from database import execute, query


# ---------------- users ----------------

def create_user(name, email, password):
    new_id, _ = execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    return get_user_by_id(new_id)


def get_user_by_id(user_id):
    return query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)


def get_user_by_email(email):
    return query("SELECT * FROM users WHERE email = ?", (email,), one=True)


def verify_login(email, password):
    user = get_user_by_email(email)
    if user and check_password_hash(user["password_hash"], password):
        return user
    return None


def update_user_name(user_id, name):
    execute("UPDATE users SET name = ?, updated_at = datetime('now') WHERE id = ?", (name, user_id))
    return get_user_by_id(user_id)


def update_user_password(user_id, new_password):
    execute("UPDATE users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?",
            (generate_password_hash(new_password), user_id))


def public_user(user):
    return {"id": user["id"], "name": user["name"], "email": user["email"], "created_at": user["created_at"]}


# ---------------- soil_data ----------------

def get_states():
    return [r["state_ut"] for r in query(
        "SELECT DISTINCT state_ut FROM soil_data WHERE state_ut IS NOT NULL ORDER BY state_ut")]


def get_cities(state):
    return [r["city"] for r in query(
        "SELECT DISTINCT city FROM soil_data WHERE state_ut = ? ORDER BY city", (state,))]


def get_soil_types():
    return [r["soil_type"] for r in query(
        "SELECT DISTINCT soil_type FROM soil_data WHERE soil_type IS NOT NULL AND soil_type != '' ORDER BY soil_type")]


def get_crops():
    crops = set()
    for row in query("SELECT typical_crops FROM soil_data WHERE typical_crops IS NOT NULL"):
        for crop in str(row["typical_crops"]).split(","):
            crop = crop.strip()
            if crop:
                crops.add(crop)
    return sorted(crops)


def search_soil(state=None, city=None, soil_type=None, crop=None):
    sql, params = "SELECT * FROM soil_data WHERE 1=1", []
    if state:
        sql += " AND state_ut = ?"; params.append(state)
    if city:
        sql += " AND city = ?"; params.append(city)
    if soil_type:
        sql += " AND soil_type = ?"; params.append(soil_type)
    rows = query(sql, params)
    if crop:
        wanted = crop.strip().lower()
        rows = [r for r in rows
                if wanted in [c.strip().lower() for c in str(r.get("typical_crops") or "").split(",")]]
    return rows


def get_profile(state_ut, city):
    if not state_ut or not city:
        return None
    return query("SELECT * FROM soil_data WHERE state_ut = ? AND city = ?", (state_ut, city), one=True)


# ---------------- search history ----------------

def create_search_history(user_id, state_ut, city, crop, soil_type, matches):
    search_id, _ = execute(
        "INSERT INTO search_history (user_id, state_ut, city, crop, soil_type, matches) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, state_ut or None, city or None, crop or None, soil_type or None, int(matches or 0)),
    )
    return search_id


def list_search_history(user_id):
    return query(
        "SELECT id, state_ut, city, crop, soil_type, matches, created_at FROM search_history "
        "WHERE user_id = ? ORDER BY id DESC", (user_id,)
    )


# ---------------- scans ----------------

def create_scan(user_id, image_path, state_ut, city, crop, soil_type):
    scan_id, _ = execute(
        "INSERT INTO soil_scans (user_id, image_path, state_ut, city, crop, soil_type, status) "
        "VALUES (?, ?, ?, ?, ?, ?, 'completed')",
        (user_id, image_path, state_ut, city, crop, soil_type),
    )
    return scan_id


def save_analysis(scan_id, visual_analysis, confidence, recommendations):
    execute(
        "INSERT INTO analysis_results (scan_id, visual_analysis, confidence, recommendations) "
        "VALUES (?, ?, ?, ?)",
        (scan_id, visual_analysis, confidence, recommendations),
    )


_SCAN_SELECT = """
SELECT s.id, s.user_id, s.image_path, s.state_ut, s.city, s.crop, s.soil_type,
       s.created_at, s.status, a.confidence,
       d.ph_avg AS profile_ph_avg, d.ph_class AS profile_ph_class,
       d.moisture_avg AS profile_moisture_avg, d.moisture_class AS profile_moisture_class,
       d.soil_type AS profile_soil_type, d.region AS region, d.typical_crops AS typical_crops
FROM soil_scans s
LEFT JOIN analysis_results a ON a.id = (SELECT MAX(id) FROM analysis_results WHERE scan_id = s.id)
LEFT JOIN soil_data d ON d.state_ut = s.state_ut AND d.city = s.city
"""


def list_scans(user_id):
    return query(_SCAN_SELECT + "WHERE s.user_id = ? ORDER BY s.id DESC", (user_id,))


def get_scan_row(scan_id):
    return query(_SCAN_SELECT + "WHERE s.id = ?", (scan_id,), one=True)


def get_scan_detail(scan_id):
    row = get_scan_row(scan_id)
    if not row:
        return None
    detail = dict(row)
    result = query("SELECT * FROM analysis_results WHERE scan_id = ? ORDER BY id DESC LIMIT 1",
                   (scan_id,), one=True)
    if result:
        detail["confidence"] = result["confidence"]
        try:
            detail["visual_analysis"] = json.loads(result["visual_analysis"] or "{}")
        except json.JSONDecodeError:
            detail["visual_analysis"] = {}
        try:
            detail["recommendations"] = json.loads(result["recommendations"] or "null")
        except json.JSONDecodeError:
            detail["recommendations"] = None
    detail["profile"] = get_profile(detail["state_ut"], detail["city"])
    return detail


def count_user_scans(user_id):
    return query("SELECT COUNT(*) AS n FROM soil_scans WHERE user_id = ?", (user_id,), one=True)["n"]


# ---------------- analytics ----------------

def soil_stats():
    row = query(
        "SELECT COUNT(*) AS total_records, COUNT(DISTINCT state_ut) AS total_states, "
        "COUNT(DISTINCT city) AS total_cities, AVG(ph_avg) AS avg_ph, AVG(moisture_avg) AS avg_moisture "
        "FROM soil_data", one=True)
    row["avg_ph"] = round(row["avg_ph"], 2) if row["avg_ph"] is not None else None
    row["avg_moisture"] = round(row["avg_moisture"], 2) if row["avg_moisture"] is not None else None
    return row


def group_counts(column):
    if column not in ("soil_type", "ph_class", "moisture_class", "state_ut"):
        raise ValueError("Unsupported column")
    return query(
        f"SELECT {column} AS label, COUNT(*) AS count FROM soil_data "
        f"WHERE {column} IS NOT NULL AND {column} != '' "
        f"GROUP BY {column} ORDER BY count DESC, label ASC")


def filtered_analytics(state=None, city=None, soil_type=None, crop=None):
    """Return chart/summary data for the exact Search & Scan filters."""
    rows = search_soil(state=state, city=city, soil_type=soil_type, crop=crop)
    total = len(rows)
    states = len({r.get("state_ut") for r in rows if r.get("state_ut")})
    cities = len({r.get("city") for r in rows if r.get("city")})
    ph_values = [float(r["ph_avg"]) for r in rows if r.get("ph_avg") is not None]
    moisture_values = [float(r["moisture_avg"]) for r in rows if r.get("moisture_avg") is not None]

    def grouped(key):
        counts = {}
        for r in rows:
            value = r.get(key)
            if value not in (None, ""):
                counts[str(value)] = counts.get(str(value), 0) + 1
        return [{"label": k, "count": v} for k, v in sorted(counts.items(), key=lambda x: (-x[1], x[0]))]

    crop_counts_local = {}
    for r in rows:
        for value in str(r.get("typical_crops") or "").split(","):
            value = value.strip()
            if value:
                crop_counts_local[value] = crop_counts_local.get(value, 0) + 1

    soil_rows = grouped("soil_type")
    ph_rows = grouped("ph_class")
    moisture_rows = grouped("moisture_class")
    typical = []
    for r in rows:
        for value in str(r.get("typical_crops") or "").split(","):
            value = value.strip()
            if value and value not in typical:
                typical.append(value)
    profile_summary = None
    if rows:
        profile_summary = {
            "state_ut": state or (rows[0].get("state_ut") or ""),
            "city": city or (f"All {cities} matching locations" if cities else ""),
            "region": state or "Matched search area",
            "soil_type": soil_rows[0]["label"] if soil_rows else rows[0].get("soil_type"),
            "ph_min": min([float(r["ph_min"]) for r in rows if r.get("ph_min") is not None], default=None),
            "ph_max": max([float(r["ph_max"]) for r in rows if r.get("ph_max") is not None], default=None),
            "ph_avg": round(sum(ph_values) / len(ph_values), 2) if ph_values else None,
            "ph_class": ph_rows[0]["label"] if ph_rows else None,
            "moisture_min": min([float(r["moisture_min"]) for r in rows if r.get("moisture_min") is not None], default=None),
            "moisture_max": max([float(r["moisture_max"]) for r in rows if r.get("moisture_max") is not None], default=None),
            "moisture_avg": round(sum(moisture_values) / len(moisture_values), 2) if moisture_values else None,
            "moisture_class": moisture_rows[0]["label"] if moisture_rows else None,
            "typical_crops": ", ".join(typical[:12]),
        }

    return {
        "dataset": {
            "total_records": total,
            "total_states": states,
            "total_cities": cities,
            "avg_ph": round(sum(ph_values) / len(ph_values), 2) if ph_values else None,
            "avg_moisture": round(sum(moisture_values) / len(moisture_values), 2) if moisture_values else None,
        },
        "soil_types": soil_rows,
        "profile_summary": profile_summary,
        "charts": {
            "soil_type": grouped("soil_type"),
            "ph_class": grouped("ph_class"),
            "moisture_class": grouped("moisture_class"),
            "states": grouped("state_ut")[:10],
            "crops": [{"label": k, "count": v} for k, v in sorted(crop_counts_local.items(), key=lambda x: (-x[1], x[0]))[:12]],
        },
        "rows": rows,
    }


def crop_counts():
    counts = {}
    for row in query("SELECT typical_crops FROM soil_data WHERE typical_crops IS NOT NULL"):
        for crop in str(row["typical_crops"]).split(","):
            crop = crop.strip()
            if crop:
                counts[crop] = counts.get(crop, 0) + 1
    return [{"label": k, "count": v} for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]