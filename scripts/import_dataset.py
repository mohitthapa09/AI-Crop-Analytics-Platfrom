"""Import the India Soil Dataset (Excel) into SQLite or Neon PostgreSQL.

Usage from the project root:
    python scripts/import_dataset.py

Expected file:
    data/India_Soil_Dataset.xlsx (sheet: "Soil Data")
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from config import Config
from database import execute_many, init_db, query

COLUMN_MAP = {
    "id": "dataset_id",
    "state / ut": "state_ut",
    "state/ut": "state_ut",
    "state": "state_ut",
    "city": "city",
    "district": "city",
    "region": "region",
    "dominant soil type": "soil_type",
    "soil type": "soil_type",
    "ph min": "ph_min",
    "ph max": "ph_max",
    "ph avg": "ph_avg",
    "ph class": "ph_class",
    "moisture min (%)": "moisture_min",
    "moisture max (%)": "moisture_max",
    "moisture avg (%)": "moisture_avg",
    "moisture min": "moisture_min",
    "moisture max": "moisture_max",
    "moisture avg": "moisture_avg",
    "moisture class": "moisture_class",
    "typical crops": "typical_crops",
    "crops": "typical_crops",
}

NUMERIC_COLS = [
    "ph_min", "ph_max", "ph_avg",
    "moisture_min", "moisture_max", "moisture_avg",
]

INSERT_COLS = [
    "state_ut", "city", "region", "soil_type",
    "ph_min", "ph_max", "ph_avg", "ph_class",
    "moisture_min", "moisture_max", "moisture_avg",
    "moisture_class", "typical_crops",
]


def norm(column):
    return " ".join(str(column).strip().lower().split())


def clean_cell(value, numeric=False):
    if pd.isna(value):
        return None
    if numeric:
        return float(value)
    return str(value).strip() or None


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(Config.DATASET_PATH)
    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {path}. Place India_Soil_Dataset.xlsx in data/."
        )

    workbook = pd.ExcelFile(path)
    sheet = "Soil Data" if "Soil Data" in workbook.sheet_names else workbook.sheet_names[0]
    if sheet != "Soil Data":
        print(f"WARNING: sheet 'Soil Data' not found. Using first sheet: '{sheet}'.")

    dataframe = workbook.parse(sheet)
    dataframe.columns = [
        COLUMN_MAP.get(norm(column), norm(column).replace(" ", "_"))
        for column in dataframe.columns
    ]

    missing = {"state_ut", "city"} - set(dataframe.columns)
    if missing:
        raise ValueError(
            f"Required column(s) {sorted(missing)} missing. "
            f"Columns found: {list(dataframe.columns)}"
        )

    for column in NUMERIC_COLS:
        if column in dataframe.columns:
            dataframe[column] = pd.to_numeric(
                dataframe[column], errors="coerce"
            ).round(2)

    init_db()

    placeholders = ", ".join("?" for _ in INSERT_COLS)
    updates = ", ".join(
        f"{column} = excluded.{column}"
        for column in INSERT_COLS
        if column not in ("state_ut", "city")
    )
    sql = (
        f"INSERT INTO soil_data ({', '.join(INSERT_COLS)}) "
        f"VALUES ({placeholders}) "
        f"ON CONFLICT(state_ut, city) DO UPDATE SET {updates}"
    )

    batch = []
    skipped = 0
    seen = set()
    duplicates = 0

    for _, row in dataframe.iterrows():
        state = clean_cell(row.get("state_ut"))
        city = clean_cell(row.get("city"))
        if not state or not city:
            skipped += 1
            continue

        key = (state, city)
        if key in seen:
            duplicates += 1
        seen.add(key)

        values = []
        for column in INSERT_COLS:
            values.append(
                clean_cell(
                    row.get(column),
                    numeric=column in NUMERIC_COLS,
                )
            )
        values[0] = state
        values[1] = city
        batch.append(values)

    execute_many(sql, batch)

    total_row = query(
        "SELECT COUNT(*) AS total FROM soil_data",
        one=True,
    )
    sample = query(
        "SELECT state_ut, city, soil_type, ph_avg, moisture_avg, typical_crops "
        "FROM soil_data ORDER BY id LIMIT 1",
        one=True,
    )

    total = total_row["total"] if total_row else 0

    print(
        f"Sheet '{sheet}': {len(batch)} rows processed "
        f"({skipped} skipped, {duplicates} duplicate State+City rows upserted)."
    )
    print(f"soil_data now contains {total} records.")
    if sample:
        print("Sample record:", sample)
    print("Database engine:", "Neon PostgreSQL" if Config.USE_POSTGRES else "SQLite")


if __name__ == "__main__":
    main()
