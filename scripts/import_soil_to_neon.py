"""Safely import the AgriVision Soil Data worksheet into Neon PostgreSQL.

Place this file at: <project-root>/scripts/import_soil_to_neon.py
Default workbook:   <project-root>/data/India_Soil_Dataset.xlsx
Environment file:  <project-root>/.env.local

This script does not create, truncate, delete, or update database tables/rows.
Existing (state_ut, city) rows are left unchanged.
"""

from __future__ import annotations

import argparse
import os
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openpyxl import load_workbook


# This script is intended to live in the project's scripts/ directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXCEL_FILE = PROJECT_ROOT / "data" / "India_Soil_Dataset.xlsx"
ENV_FILE = PROJECT_ROOT / ".env.local"
SHEET_NAME = "Soil Data"

# Exact column map based on the inspected workbook.
# The Excel ID is deliberately not inserted; PostgreSQL generates soil_data.id.
EXCEL_TO_DB = {
    "state / ut": "state_ut",
    "city": "city",
    "region": "region",
    "dominant soil type": "soil_type",
    "ph min": "ph_min",
    "ph max": "ph_max",
    "ph avg": "ph_avg",
    "ph class": "ph_class",
    "moisture min (%)": "moisture_min",
    "moisture max (%)": "moisture_max",
    "moisture avg (%)": "moisture_avg",
    "moisture class": "moisture_class",
    "typical crops": "typical_crops",
}

TEXT_COLUMNS = {
    "state_ut",
    "city",
    "region",
    "soil_type",
    "ph_class",
    "moisture_class",
    "typical_crops",
}
NUMERIC_COLUMNS = {
    "ph_min",
    "ph_max",
    "ph_avg",
    "moisture_min",
    "moisture_max",
    "moisture_avg",
}
INSERT_COLUMNS = [
    "state_ut",
    "city",
    "region",
    "soil_type",
    "ph_min",
    "ph_max",
    "ph_avg",
    "ph_class",
    "moisture_min",
    "moisture_max",
    "moisture_avg",
    "moisture_class",
    "typical_crops",
]

INSERT_SQL = """
INSERT INTO soil_data (
    state_ut, city, region, soil_type,
    ph_min, ph_max, ph_avg, ph_class,
    moisture_min, moisture_max, moisture_avg, moisture_class,
    typical_crops
)
VALUES (
    %(state_ut)s, %(city)s, %(region)s, %(soil_type)s,
    %(ph_min)s, %(ph_max)s, %(ph_avg)s, %(ph_class)s,
    %(moisture_min)s, %(moisture_max)s, %(moisture_avg)s,
    %(moisture_class)s, %(typical_crops)s
)
ON CONFLICT (state_ut, city) DO NOTHING
RETURNING id
"""


def normalize_header(value: Any) -> str:
    return " ".join(str(value or "").strip().lower().split())


def normalized_key(state: str, city: str) -> tuple[str, str]:
    # Match PostgreSQL UNIQUE (state_ut, city) text-key behavior exactly.
    return state.strip(), city.strip()


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    result = str(value).strip()
    return result if result else None


def clean_number(value: Any, column: str, excel_row: int) -> float | None:
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if isinstance(value, bool):
        raise ValueError(f"{column} is a Boolean, not a number")
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(
            f"Excel row {excel_row}: {column} must be numeric; got {value!r}"
        ) from exc
    return float(number)


def excel_average(value_a: float | None, value_b: float | None, places: int) -> float | None:
    if value_a is None or value_b is None:
        return None
    quantum = Decimal("1").scaleb(-places)
    average = (Decimal(str(value_a)) + Decimal(str(value_b))) / Decimal("2")
    return float(average.quantize(quantum, rounding=ROUND_HALF_UP))


def classify_ph(value: float | None) -> str | None:
    if value is None:
        return None
    # These boundaries follow the workbook's nested IF formula.
    if value < 4.5:
        return "Extremely acidic"
    if value < 5.5:
        return "Strongly acidic"
    if value < 6.5:
        return "Moderately acidic"
    if value <= 7.5:
        return "Neutral"
    if value <= 8.5:
        return "Moderately alkaline"
    return "Strongly alkaline"


def classify_moisture(value: float | None) -> str | None:
    if value is None:
        return None
    # These boundaries follow the workbook's nested IF formula.
    if value < 10:
        return "Very dry"
    if value < 20:
        return "Dry"
    if value < 30:
        return "Moderate"
    if value < 40:
        return "Moist"
    return "Very moist"


def make_crop_lookup(workbook) -> dict[str, str]:
    """Build the workbook's Dominant Soil Type -> Typical Crops lookup."""
    if "Soil Types" not in workbook.sheetnames:
        return {}

    ws = workbook["Soil Types"]
    rows = ws.iter_rows(values_only=True)
    header_row = next(rows, None)
    if not header_row:
        return {}

    headers = {normalize_header(v): i for i, v in enumerate(header_row) if v is not None}
    soil_col = headers.get("soil type")
    crops_col = headers.get("typical crops")
    if soil_col is None or crops_col is None:
        return {}

    lookup: dict[str, str] = {}
    for row in rows:
        if not row or max(soil_col, crops_col) >= len(row):
            continue
        soil_type = clean_text(row[soil_col])
        crops = clean_text(row[crops_col])
        if soil_type and crops:
            lookup[soil_type.casefold()] = crops
    return lookup


def read_dataset(excel_path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if not excel_path.is_file():
        raise FileNotFoundError(
            f"Excel file not found: {excel_path}\n"
            "Put the workbook in the project's data folder or pass its full path."
        )

    # data_only=True reads saved formula results when present. Derived-value
    # fallbacks below cover formula cells whose cached result is empty.
    workbook = load_workbook(excel_path, read_only=True, data_only=True)
    try:
        if SHEET_NAME not in workbook.sheetnames:
            raise ValueError(
                f"Required worksheet '{SHEET_NAME}' was not found. "
                f"Workbook sheets: {workbook.sheetnames}"
            )

        worksheet = workbook[SHEET_NAME]
        iterator = worksheet.iter_rows(values_only=True)
        header_row = next(iterator, None)
        if not header_row:
            raise ValueError(f"Worksheet '{SHEET_NAME}' is empty.")

        headers = [normalize_header(value) for value in header_row]
        if len(headers) != len(set(headers)):
            raise ValueError("The Soil Data worksheet contains duplicate column headings.")

        missing_headers = sorted(set(EXCEL_TO_DB) - set(headers))
        if missing_headers:
            raise ValueError(
                "The Soil Data worksheet is missing required columns: "
                + ", ".join(missing_headers)
            )

        header_index = {name: index for index, name in enumerate(headers)}
        crop_lookup = make_crop_lookup(workbook)

        records: list[dict[str, Any]] = []
        skipped_rows = 0
        failed_rows = 0
        row_errors: list[str] = []
        seen_keys: set[tuple[str, str]] = set()
        duplicate_source_rows = 0
        blank_key_rows = 0
        empty_rows = 0

        # Count source blanks after formula fallbacks, not before them.
        missing_by_excel_column: Counter[str] = Counter()

        for excel_row_number, raw_row in enumerate(iterator, start=2):
            if not raw_row or all(value is None for value in raw_row):
                empty_rows += 1
                continue

            raw: dict[str, Any] = {}
            for excel_name, db_name in EXCEL_TO_DB.items():
                raw[db_name] = raw_row[header_index[excel_name]]

            try:
                record: dict[str, Any] = {}
                for column in TEXT_COLUMNS:
                    record[column] = clean_text(raw.get(column))
                for column in NUMERIC_COLUMNS:
                    record[column] = clean_number(raw.get(column), column, excel_row_number)

                # Recreate formula results only if the workbook did not save a
                # cached value for a formula cell.
                if record["ph_avg"] is None:
                    record["ph_avg"] = excel_average(record["ph_min"], record["ph_max"], 2)
                if record["ph_class"] is None:
                    record["ph_class"] = classify_ph(record["ph_avg"])
                if record["moisture_avg"] is None:
                    record["moisture_avg"] = excel_average(
                        record["moisture_min"], record["moisture_max"], 1
                    )
                if record["moisture_class"] is None:
                    record["moisture_class"] = classify_moisture(record["moisture_avg"])
                if record["typical_crops"] is None and record["soil_type"]:
                    record["typical_crops"] = crop_lookup.get(record["soil_type"].casefold())

                state = record.get("state_ut")
                city = record.get("city")
                if not state or not city:
                    blank_key_rows += 1
                    skipped_rows += 1
                    continue

                key = normalized_key(state, city)
                if key in seen_keys:
                    duplicate_source_rows += 1
                    skipped_rows += 1
                    continue
                seen_keys.add(key)

                # All 13 database fields exist in this prepared record.
                for excel_name, db_name in EXCEL_TO_DB.items():
                    if record.get(db_name) is None:
                        missing_by_excel_column[excel_name] += 1

                records.append(record)

            except Exception as exc:
                failed_rows += 1
                row_errors.append(f"Excel row {excel_row_number}: {type(exc).__name__}: {exc}")

        stats = {
            "sheet_names": list(workbook.sheetnames),
            "sheet_name": SHEET_NAME,
            "records_prepared": len(records),
            "empty_rows": empty_rows,
            "skipped_rows": skipped_rows,
            "blank_key_rows": blank_key_rows,
            "duplicate_source_rows": duplicate_source_rows,
            "failed_rows": failed_rows,
            "missing_by_excel_column": dict(missing_by_excel_column),
            "row_errors": row_errors,
            "source_unique_keys": {normalized_key(r["state_ut"], r["city"]) for r in records},
        }
        return records, stats
    finally:
        workbook.close()


def print_dataset_report(stats: dict[str, Any]) -> None:
    print("\n========== WORKBOOK CHECK ==========")
    print("Worksheets:", ", ".join(stats["sheet_names"]))
    print("Data worksheet:", stats["sheet_name"])
    print("Valid unique rows prepared:", stats["records_prepared"])
    print("Completely empty rows:", stats["empty_rows"])
    print("Rows skipped before database:", stats["skipped_rows"])
    print("Rows with blank state/city:", stats["blank_key_rows"])
    print("Duplicate state/city rows in Excel:", stats["duplicate_source_rows"])
    print("Rows that failed validation:", stats["failed_rows"])

    missing = stats["missing_by_excel_column"]
    if missing:
        print("Missing values after formula fallbacks:")
        for column, count in sorted(missing.items()):
            print(f"  {column}: {count}")
    else:
        print("Missing values in mapped columns after formula fallbacks: 0")

    if stats["row_errors"]:
        print("Validation errors (first 10):")
        for error in stats["row_errors"][:10]:
            print("  -", error)


def verify_table_schema(conn) -> None:
    required_db_columns = set(INSERT_COLUMNS) | {"id"}
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = current_schema()
              AND table_name = 'soil_data'
            """
        )
        existing_columns = {row[0] for row in cursor.fetchall()}

    if not existing_columns:
        raise RuntimeError(
            "Table 'soil_data' was not found in the current PostgreSQL schema. "
            "The script will not create or modify tables."
        )

    missing = sorted(required_db_columns - existing_columns)
    if missing:
        raise RuntimeError(
            "The existing soil_data table is missing required column(s): "
            + ", ".join(missing)
        )


def run_import(
    records: list[dict[str, Any]],
    source_keys: set[tuple[str, str]],
    skipped_before_database: int,
) -> int:
    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError(
            'Psycopg 3 is not installed. Run: python -m pip install "psycopg[binary]"'
        ) from exc

    # Load the root .env.local file; already-set Windows environment variables
    # take priority. The connection string is never printed.
    load_dotenv(dotenv_path=ENV_FILE, override=False)
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError(
            f"DATABASE_URL was not found. Create {ENV_FILE} and add your Neon URL, "
            "or set DATABASE_URL in your PowerShell environment."
        )
    if not database_url.startswith(("postgresql://", "postgres://")):
        raise RuntimeError(
            "DATABASE_URL must be a PostgreSQL/Neon connection URL. "
            "The supplied value was not printed for security."
        )

    print("\nConnecting to Neon PostgreSQL (connection details hidden)...")
    inserted = 0
    conflict_skipped = 0
    insert_failed = 0
    insert_errors: list[str] = []

    with psycopg.connect(database_url, connect_timeout=20, autocommit=True) as conn:
        verify_table_schema(conn)

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM soil_data")
            before_count = cursor.fetchone()[0]

        print("Existing soil_data records before import:", before_count)
        print("Starting import. Existing (state_ut, city) rows will NOT be updated.")

        # The outer transaction makes the successful inserts atomic as a batch.
        # A nested transaction for each row creates a savepoint, allowing a bad
        # row to be reported while processing can continue for later rows.
        with conn.transaction():
            for index, record in enumerate(records, start=1):
                try:
                    with conn.transaction():
                        with conn.cursor() as cursor:
                            cursor.execute(INSERT_SQL, record)
                            inserted_row = cursor.fetchone()
                    if inserted_row:
                        inserted += 1
                    else:
                        conflict_skipped += 1
                except Exception as exc:
                    insert_failed += 1
                    insert_errors.append(
                        f"Source record {index} ({record.get('state_ut')}, "
                        f"{record.get('city')}): {type(exc).__name__}: {exc}"
                    )

        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM soil_data")
            after_count = cursor.fetchone()[0]
            cursor.execute("SELECT state_ut, city FROM soil_data")
            database_keys = {
                normalized_key(str(row[0]).strip(), str(row[1]).strip())
                for row in cursor.fetchall()
                if row[0] is not None and row[1] is not None
            }

    missing_after_import = source_keys - database_keys
    verified_source_keys = len(source_keys) - len(missing_after_import)

    print("\n========== IMPORT RESULTS ==========")
    print("Inserted:", inserted)
    print("Skipped because the state/city already existed:", conflict_skipped)
    print(
        "Skipped before database (blank keys / duplicate Excel keys):",
        skipped_before_database,
    )
    print("Total skipped:", conflict_skipped + skipped_before_database)
    print("Failed during database insert:", insert_failed)
    print("Total rows in soil_data before:", before_count)
    print("Total rows in soil_data after:", after_count)
    print(f"Excel source keys verified in Neon: {verified_source_keys}/{len(source_keys)}")

    if insert_errors:
        print("Database errors (first 10):")
        for error in insert_errors[:10]:
            print("  -", error)

    if missing_after_import:
        print("Excel keys still missing after import (first 20):")
        for state, city in sorted(missing_after_import)[:20]:
            print(f"  - {state} | {city}")

    print("====================================")

    return 1 if insert_failed or missing_after_import else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Safely import the AgriVision Soil Data worksheet into Neon PostgreSQL."
    )
    parser.add_argument(
        "excel_file",
        nargs="?",
        default=str(DEFAULT_EXCEL_FILE),
        help=f"Path to workbook (default: {DEFAULT_EXCEL_FILE})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect and validate the Excel file without connecting to Neon.",
    )
    args = parser.parse_args()

    try:
        excel_path = Path(args.excel_file).expanduser().resolve()
        print("AgriVision soil dataset import")
        print("Excel file:", excel_path)
        print("Environment file:", ENV_FILE)

        records, stats = read_dataset(excel_path)
        print_dataset_report(stats)

        if stats["failed_rows"]:
            print("\nSome Excel rows failed validation. Correct them before importing.")
            return 1
        if not records:
            print("\nNo valid rows were found. Nothing was imported.")
            return 1

        if args.dry_run:
            print("\nDRY RUN ONLY: no Neon connection was opened and no data was changed.")
            return 0

        return run_import(
            records, stats["source_unique_keys"], stats["skipped_rows"]
        )

    except Exception as exc:
        # Do not include or print DATABASE_URL in error output.
        print(f"\nERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
