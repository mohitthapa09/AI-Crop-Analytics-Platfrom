
import json

from werkzeug.security import check_password_hash, generate_password_hash

from database import execute, query


# =========================================================
# USERS AND AUTHENTICATION
# =========================================================

def create_user(name, email, password):
    new_id, _ = execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, generate_password_hash(password)),
    )
    return get_user_by_id(new_id)


def get_user_by_id(user_id):
    return query(
        "SELECT * FROM users WHERE id = ?",
        (user_id,),
        one=True
    )


def get_user_by_email(email):
    return query(
        "SELECT * FROM users WHERE email = ?",
        (email,),
        one=True
    )


def verify_login(email, password):
    user = get_user_by_email(email)

    if user and check_password_hash(user["password_hash"], password):
        return user

    return None


def update_user_name(user_id, name):
    execute(
        "UPDATE users SET name = ?, updated_at = datetime('now') WHERE id = ?",
        (name, user_id)
    )
    return get_user_by_id(user_id)


def update_user_password(user_id, new_password):
    execute(
        "UPDATE users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?",
        (generate_password_hash(new_password), user_id)
    )


def public_user(user):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "created_at": user["created_at"]
    }


# =========================================================
# SOIL DATA
# =========================================================

def get_states():
    return [
        row["state_ut"]
        for row in query(
            "SELECT DISTINCT state_ut "
            "FROM soil_data "
            "WHERE state_ut IS NOT NULL "
            "ORDER BY state_ut"
        )
    ]


def get_cities(state):
    return [
        row["city"]
        for row in query(
            "SELECT DISTINCT city "
            "FROM soil_data "
            "WHERE state_ut = ? "
            "ORDER BY city",
            (state,)
        )
    ]


def get_soil_types():
    return [
        row["soil_type"]
        for row in query(
            "SELECT DISTINCT soil_type "
            "FROM soil_data "
            "WHERE soil_type IS NOT NULL "
            "AND soil_type != '' "
            "ORDER BY soil_type"
        )
    ]


def get_crops():
    crops = set()

    rows = query(
        "SELECT typical_crops "
        "FROM soil_data "
        "WHERE typical_crops IS NOT NULL"
    )

    for row in rows:
        for crop in str(row["typical_crops"]).split(","):
            crop = crop.strip()

            if crop:
                crops.add(crop)

    return sorted(crops)


def search_soil(state=None, city=None, soil_type=None, crop=None):
    sql = "SELECT * FROM soil_data WHERE 1=1"
    params = []

    if state:
        sql += " AND state_ut = ?"
        params.append(state)

    if city:
        sql += " AND city = ?"
        params.append(city)

    if soil_type:
        sql += " AND soil_type = ?"
        params.append(soil_type)

    rows = query(sql, params)

    if crop:
        wanted = crop.strip().lower()

        rows = [
            row for row in rows
            if wanted in [
                item.strip().lower()
                for item in str(row.get("typical_crops") or "").split(",")
            ]
        ]

    return rows


def get_profile(state_ut, city):
    if not state_ut or not city:
        return None

    return query(
        "SELECT * FROM soil_data "
        "WHERE state_ut = ? AND city = ?",
        (state_ut, city),
        one=True
    )


# =========================================================
# SEARCH HISTORY
# =========================================================

def create_search_history(user_id, state_ut, city, crop, soil_type, matches):
    search_id, _ = execute(
        "INSERT INTO search_history "
        "(user_id, state_ut, city, crop, soil_type, matches) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            user_id,
            state_ut or None,
            city or None,
            crop or None,
            soil_type or None,
            int(matches or 0)
        ),
    )

    return search_id


def list_search_history(user_id):
    return query(
        "SELECT id, state_ut, city, crop, soil_type, matches, created_at "
        "FROM search_history "
        "WHERE user_id = ? "
        "ORDER BY id DESC",
        (user_id,)
    )


# =========================================================
# SOIL SCANS
# =========================================================

def create_scan(user_id, image_path, state_ut, city, crop, soil_type):
    scan_id, _ = execute(
        "INSERT INTO soil_scans "
        "(user_id, image_path, state_ut, city, crop, soil_type, status) "
        "VALUES (?, ?, ?, ?, ?, ?, 'completed')",
        (user_id, image_path, state_ut, city, crop, soil_type),
    )

    return scan_id


def save_analysis(scan_id, visual_analysis, confidence, recommendations):
    execute(
        "INSERT INTO analysis_results "
        "(scan_id, visual_analysis, confidence, recommendations) "
        "VALUES (?, ?, ?, ?)",
        (scan_id, visual_analysis, confidence, recommendations),
    )


_SCAN_SELECT = """
SELECT
    s.id,
    s.user_id,
    s.image_path,
    s.state_ut,
    s.city,
    s.crop,
    s.soil_type,
    s.created_at,
    s.status,
    a.confidence,
    d.ph_avg AS profile_ph_avg,
    d.ph_class AS profile_ph_class,
    d.moisture_avg AS profile_moisture_avg,
    d.moisture_class AS profile_moisture_class,
    d.soil_type AS profile_soil_type,
    d.region AS region,
    d.typical_crops AS typical_crops
FROM soil_scans s
LEFT JOIN analysis_results a
    ON a.id = (
        SELECT MAX(id)
        FROM analysis_results
        WHERE scan_id = s.id
    )
LEFT JOIN soil_data d
    ON d.state_ut = s.state_ut
    AND d.city = s.city
"""


def list_scans(user_id):
    return query(
        _SCAN_SELECT + " WHERE s.user_id = ? ORDER BY s.id DESC",
        (user_id,)
    )


def get_scan_row(scan_id):
    return query(
        _SCAN_SELECT + " WHERE s.id = ?",
        (scan_id,),
        one=True
    )


def get_scan_detail(scan_id):
    row = get_scan_row(scan_id)

    if not row:
        return None

    detail = dict(row)

    result = query(
        "SELECT * FROM analysis_results "
        "WHERE scan_id = ? "
        "ORDER BY id DESC LIMIT 1",
        (scan_id,),
        one=True
    )

    if result:
        detail["confidence"] = result["confidence"]

        try:
            detail["visual_analysis"] = json.loads(
                result["visual_analysis"] or "{}"
            )
        except (json.JSONDecodeError, TypeError):
            detail["visual_analysis"] = {}

        try:
            detail["recommendations"] = json.loads(
                result["recommendations"] or "null"
            )
        except (json.JSONDecodeError, TypeError):
            detail["recommendations"] = None

    detail["profile"] = get_profile(
        detail["state_ut"],
        detail["city"]
    )

    return detail


def count_user_scans(user_id):
    result = query(
        "SELECT COUNT(*) AS n "
        "FROM soil_scans "
        "WHERE user_id = ?",
        (user_id,),
        one=True
    )

    return result["n"]


# =========================================================
# SOIL STATISTICS — OPTIMIZED
# =========================================================

def soil_stats():
    """
    Retrieve dashboard soil statistics using one database query.

    Includes:
        - Total soil records
        - Total states
        - Total cities
        - Total distinct soil types
        - Average pH
        - Average moisture

    Compatible with SQLite and PostgreSQL.
    """

    row = query(
        """
        SELECT
            COUNT(*) AS total_records,

            COUNT(DISTINCT state_ut) AS total_states,

            COUNT(DISTINCT city) AS total_cities,

            COUNT(
                DISTINCT CASE
                    WHEN soil_type IS NOT NULL
                    AND soil_type != ''
                    THEN soil_type
                END
            ) AS total_soil_types,

            AVG(ph_avg) AS avg_ph,

            AVG(moisture_avg) AS avg_moisture

        FROM soil_data
        """,
        one=True
    )

    if row is None:
        return {
            "total_records": 0,
            "total_states": 0,
            "total_cities": 0,
            "total_soil_types": 0,
            "avg_ph": None,
            "avg_moisture": None
        }

    row["avg_ph"] = (
        round(float(row["avg_ph"]), 2)
        if row["avg_ph"] is not None
        else None
    )

    row["avg_moisture"] = (
        round(float(row["avg_moisture"]), 2)
        if row["avg_moisture"] is not None
        else None
    )

    return row


# =========================================================
# ANALYTICS GROUP COUNTS
# =========================================================

def group_counts(column):
    allowed_columns = (
        "soil_type",
        "ph_class",
        "moisture_class",
        "state_ut"
    )

    if column not in allowed_columns:
        raise ValueError("Unsupported column")

    return query(
        f"SELECT {column} AS label, COUNT(*) AS count "
        f"FROM soil_data "
        f"WHERE {column} IS NOT NULL AND {column} != '' "
        f"GROUP BY {column} "
        f"ORDER BY count DESC, label ASC"
    )


# =========================================================
# FILTERED ANALYTICS
# =========================================================

def filtered_analytics(state=None, city=None, soil_type=None, crop=None):
    """
    Return chart and summary data for the selected filters.
    """

    rows = search_soil(
        state=state,
        city=city,
        soil_type=soil_type,
        crop=crop
    )

    total = len(rows)

    states = len({
        row.get("state_ut")
        for row in rows
        if row.get("state_ut")
    })

    cities = len({
        row.get("city")
        for row in rows
        if row.get("city")
    })

    ph_values = [
        float(row["ph_avg"])
        for row in rows
        if row.get("ph_avg") is not None
    ]

    moisture_values = [
        float(row["moisture_avg"])
        for row in rows
        if row.get("moisture_avg") is not None
    ]

    def grouped(key):
        counts = {}

        for row in rows:
            value = row.get(key)

            if value not in (None, ""):
                counts[str(value)] = counts.get(str(value), 0) + 1

        return [
            {"label": key, "count": value}
            for key, value in sorted(
                counts.items(),
                key=lambda item: (-item[1], item[0])
            )
        ]

    # Count crop occurrences.
    crop_counts_local = {}

    for row in rows:
        for value in str(row.get("typical_crops") or "").split(","):
            value = value.strip()

            if value:
                crop_counts_local[value] = (
                    crop_counts_local.get(value, 0) + 1
                )

    soil_rows = grouped("soil_type")
    ph_rows = grouped("ph_class")
    moisture_rows = grouped("moisture_class")

    typical = []

    for row in rows:
        for value in str(row.get("typical_crops") or "").split(","):
            value = value.strip()

            if value and value not in typical:
                typical.append(value)

    profile_summary = None

    if rows:
        profile_summary = {
            "state_ut": state or (rows[0].get("state_ut") or ""),

            "city": city or (
                f"All {cities} matching locations"
                if cities else ""
            ),

            "region": state or "Matched search area",

            "soil_type": (
                soil_rows[0]["label"]
                if soil_rows
                else rows[0].get("soil_type")
            ),

            "ph_min": min(
                [
                    float(row["ph_min"])
                    for row in rows
                    if row.get("ph_min") is not None
                ],
                default=None
            ),

            "ph_max": max(
                [
                    float(row["ph_max"])
                    for row in rows
                    if row.get("ph_max") is not None
                ],
                default=None
            ),

            "ph_avg": (
                round(sum(ph_values) / len(ph_values), 2)
                if ph_values else None
            ),

            "ph_class": (
                ph_rows[0]["label"]
                if ph_rows else None
            ),

            "moisture_min": min(
                [
                    float(row["moisture_min"])
                    for row in rows
                    if row.get("moisture_min") is not None
                ],
                default=None
            ),

            "moisture_max": max(
                [
                    float(row["moisture_max"])
                    for row in rows
                    if row.get("moisture_max") is not None
                ],
                default=None
            ),

            "moisture_avg": (
                round(sum(moisture_values) / len(moisture_values), 2)
                if moisture_values else None
            ),

            "moisture_class": (
                moisture_rows[0]["label"]
                if moisture_rows else None
            ),

            "typical_crops": ", ".join(typical[:12]),
        }

    return {
        "dataset": {
            "total_records": total,
            "total_states": states,
            "total_cities": cities,

            "avg_ph": (
                round(sum(ph_values) / len(ph_values), 2)
                if ph_values else None
            ),

            "avg_moisture": (
                round(sum(moisture_values) / len(moisture_values), 2)
                if moisture_values else None
            ),
        },

        "soil_types": soil_rows,

        "profile_summary": profile_summary,

        "charts": {
            "soil_type": grouped("soil_type"),
            "ph_class": grouped("ph_class"),
            "moisture_class": grouped("moisture_class"),
            "states": grouped("state_ut")[:10],

            "crops": [
                {"label": key, "count": value}
                for key, value in sorted(
                    crop_counts_local.items(),
                    key=lambda item: (-item[1], item[0])
                )[:12]
            ],
        },

        "rows": rows,
    }


# =========================================================
# CROP STATISTICS
# =========================================================

def crop_counts():
    counts = {}

    rows = query(
        "SELECT typical_crops "
        "FROM soil_data "
        "WHERE typical_crops IS NOT NULL"
    )

    for row in rows:
        for crop in str(row["typical_crops"]).split(","):
            crop = crop.strip()

            if crop:
                counts[crop] = counts.get(crop, 0) + 1

    return [
        {"label": key, "count": value}
        for key, value in sorted(
            counts.items(),
            key=lambda item: (-item[1], item[0])
        )
    ]
