
"""Automatic SQLite and Excel snapshots after committed database mutations."""

from pathlib import Path
from datetime import datetime
import sqlite3
import threading

import pandas as pd

from config import Config


# =========================================================
# BACKUP CONFIGURATION
# =========================================================

_BACKUP_LOCK = threading.RLock()

BACKUP_TABLES = {
    "users": "users_backup.xlsx",
    "soil_data": "soil_dataset_backup.xlsx",
    "soil_scans": "scan_history_backup.xlsx",
    "analysis_results": "prediction_results_backup.xlsx",
    "search_history": "search_history_backup.xlsx",
}


# =========================================================
# CREATE DATABASE BACKUP
# =========================================================

def create_backup():
    """
    Create SQLite snapshots and Excel exports.

    Local development:
        Creates database and Excel backups.

    Vercel:
        Skips local backups because the deployment
        filesystem is not persistent.
    """

    # -----------------------------------------------------
    # SKIP BACKUPS ON VERCEL
    # -----------------------------------------------------

    if Config.IS_VERCEL:
        return None

    # -----------------------------------------------------
    # CHECK DATABASE
    # -----------------------------------------------------

    db_path = Path(Config.DB_PATH)

    if not db_path.exists():
        return None

    # -----------------------------------------------------
    # BACKUP DIRECTORY
    # -----------------------------------------------------

    folder = (
        Path(__file__).resolve().parents[1]
        / "backup"
    )

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # -----------------------------------------------------
    # SQLITE SNAPSHOT
    # -----------------------------------------------------

    backup_date = datetime.now().strftime(
        "%Y_%m_%d"
    )

    db_backup = folder / (
        f"database_backup_{backup_date}.db"
    )

    # -----------------------------------------------------
    # CREATE BACKUP
    # -----------------------------------------------------

    with _BACKUP_LOCK:

        source = sqlite3.connect(
            str(db_path),
            timeout=30
        )

        destination = sqlite3.connect(
            str(db_backup),
            timeout=30
        )

        try:
            source.backup(destination)

        finally:
            destination.close()
            source.close()

        # -------------------------------------------------
        # EXPORT DATABASE TABLES TO EXCEL
        # -------------------------------------------------

        conn = sqlite3.connect(
            str(db_path),
            timeout=30
        )

        try:

            existing = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table'"
                )
            }

            for table, filename in BACKUP_TABLES.items():

                if table not in existing:
                    continue

                frame = pd.read_sql_query(
                    f'SELECT * FROM "{table}"',
                    conn
                )

                frame.to_excel(
                    folder / filename,
                    index=False,
                    engine="openpyxl"
                )

        finally:
            conn.close()

    return str(folder)
