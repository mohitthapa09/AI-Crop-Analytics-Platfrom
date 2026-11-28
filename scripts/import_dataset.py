"""Import the REAL India Soil Dataset (Excel) into SQLite.

Usage:  python scripts/import_dataset.py
Expects the file at  data/India_Soil_Dataset.xlsx  (sheet: "Soil Data").
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

from config import Config  # noqa: E402
from database import get_db, init_db  # noqa: E402

COLUMN_MAP = {
    "id": "dataset_id",
    "state / ut": "state_ut", "state/ut": "state_ut", "state": "state_ut",
    "city": "city", "district": "city",
    "region": "region",
    "dominant soil type": "soil_type", "soil type": "soil_type",
    "ph min": "ph_min", "ph max": "ph_max", "ph avg": "ph_avg", "ph class": "ph_class",
    "moisture min (%)": "moisture_min", "moisture max (%)": "moisture_max",
    "moisture avg (%)": "moisture_avg", "moisture min": "moisture_min",
    "moisture max": "moisture_max", "moisture avg": "moisture_avg",
    "moisture class": "moisture_class",
    "typical crops": "typical_crops", "crops": "typical_crops",
}

NUMERIC_COLS = ["ph_min", "ph_max", "ph_avg", "moisture_min", "moisture_max", "moisture_avg"]
TEXT_COLS = ["state_ut", "city", "region", "soil_type", "ph_class", "moisture_class", "typical_crops"]
INSERT_COLS = ["state_ut", "city", "region", "soil_type", "ph_min", "ph_max", "ph_avg", "ph_class",
               "moisture_min", "moisture_max", "moisture_avg", "moisture_class", "typical_crops"]


def norm(col):
    return " ".join(str(col).strip().lower().split())


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Config.DATASET_PATH
    if not path.exists():
        sys.exit(f"Dataset not found: {path}\n"
                 f"Place India_Soil_Dataset.xlsx inside the data/ folder and re-run.")

    xl = pd.ExcelFile(path)
    sheet = "Soil Data" if "Soil Data" in xl.sheet_names else xl.sheet_names[0]
    if sheet != "Soil Data":
        print(f"WARNING: sheet 'Soil Data' not found. Using first sheet: '{sheet}'.")
    df = xl.parse(sheet)

    df.columns = [COLUMN_MAP.get(norm(c), norm(c).replace(" ", "_")) for c in df.columns]
    missing = {"state_ut", "city"} - set(df.columns)
    if missing:
        sys.exit(f"Required column(s) {sorted(missing)} missing after mapping. "
                 f"Columns found: {list(df.columns)}")

    for col in NUMERIC_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").round(2)
    for col in TEXT_COLS:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()
            df[col] = df[col].where(df[col].notna(), None)
            df[col] = df[col].replace({"nan": None, "NaN": None, "": None, "None": None})

    init_db()
    conn = get_db()
    placeholders = ", ".join("?" for _ in INSERT_COLS)
    updates = ", ".join(f"{c} = excluded.{c}" for c in INSERT_COLS if c not in ("state_ut", "city"))
    sql = (f"INSERT INTO soil_data ({', '.join(INSERT_COLS)}) VALUES ({placeholders}) "
           f"ON CONFLICT(state_ut, city) DO UPDATE SET {updates}")

    processed = skipped = duplicates = 0
    seen = set()
    for _, row in df.iterrows():
        state, city = row.get("state_ut"), row.get("city")
        if pd.isna(state) or pd.isna(city) or not str(state).strip() or not str(city).strip():
            skipped += 1
            continue
        state, city = str(state).strip(), str(city).strip()
        key = (state, city)
        if key in seen:
            duplicates += 1
        seen.add(key)
        conn.execute(sql, [row.get(c) for c in INSERT_COLS])
        processed += 1

    conn.commit()
    # Dataset upserts are important database mutations too: snapshot them.
    conn.close()
    try:
        from services.backup_service import create_backup
        create_backup()
    except Exception as backup_error:
        print("Backup warning:", backup_error)
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM soil_data").fetchone()[0]
    sample = conn.execute("SELECT state_ut, city, soil_type, ph_avg, moisture_avg, typical_crops "
                          "FROM soil_data LIMIT 1").fetchone()
    conn.close()

    print(f"Sheet '{sheet}': {processed} rows imported ({skipped} skipped, {duplicates} duplicate "
          f"State+City rows upserted — last one wins).")
    print(f"soil_data now contains {total} REAL dataset records.")
    if sample:
        print("Sample record:", dict(sample))


if __name__ == "__main__":
    main()