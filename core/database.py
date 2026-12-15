
import os
import sys
import sqlite3
from pathlib import Path
from datetime import datetime

# ==========================================
# NEX. | MADE BY SAGE TECH
# DATABASE V3.2 — INSTALLER READY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

# Development: keep data inside the project.
# Installed: keep user data inside LocalAppData.

if getattr(sys, "frozen", False):

    DATA_DIR = (
        Path(
            os.environ.get(
                "LOCALAPPDATA",
                Path.home() / "AppData" / "Local"
            )
        )
        / "NEX"
        / "data"
    )

else:

    DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE = DATA_DIR / "nex.db"

BACKUP_DIR = DATA_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

BACKUPS_TO_KEEP = 7


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return sqlite3.connect(DATABASE)


# ==========================================
# BACKUP RETENTION
# ==========================================

def clean_old_backups(backup_type):

    if backup_type == "daily":
        pattern = "nex_daily_*.db"

    elif backup_type == "manual":
        pattern = "nex_manual_*.db"

    else:
        return

    backups = sorted(
        BACKUP_DIR.glob(pattern),
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    for old_backup in backups[BACKUPS_TO_KEEP:]:

        try:
            old_backup.unlink()

        except OSError as error:
            print(f"Could not remove old backup: {error}")


# ==========================================
# CREATE DATABASE BACKUP
# ==========================================

def create_backup(backup_type="manual"):

    if backup_type not in ("daily", "manual"):
        raise ValueError("Invalid backup type.")

    if not DATABASE.exists():
        raise FileNotFoundError(
            "NEX database does not exist."
        )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = f"nex_{backup_type}_{timestamp}.db"

    backup_path = BACKUP_DIR / filename

    temporary_path = backup_path.with_suffix(".tmp")

    source = None
    destination = None

    try:

        source = sqlite3.connect(DATABASE)
        destination = sqlite3.connect(temporary_path)

        source.backup(destination)

        result = destination.execute(
            "PRAGMA quick_check"
        ).fetchone()

        if not result or result[0] != "ok":

            raise sqlite3.DatabaseError(
                "Backup integrity check failed."
            )

        destination.commit()

    except Exception:

        if temporary_path.exists():

            try:
                temporary_path.unlink()

            except OSError:
                pass

        raise

    finally:

        if destination is not None:
            destination.close()

        if source is not None:
            source.close()

    temporary_path.replace(backup_path)

    clean_old_backups(backup_type)

    return backup_path


# ==========================================
# AUTOMATIC DAILY BACKUP
# ==========================================

def run_daily_backup():

    today = datetime.now().strftime("%Y%m%d")

    existing_backup = list(
        BACKUP_DIR.glob(
            f"nex_daily_{today}_*.db"
        )
    )

    if existing_backup:
        return None

    try:

        backup = create_backup("daily")

        print(f"NEX daily backup created: {backup.name}")

        return backup

    except Exception as error:

        print(f"NEX backup warning: {error}")

        return None


# ==========================================
# LIST AVAILABLE BACKUPS
# ==========================================

def get_backups():

    backups = list(
        BACKUP_DIR.glob("nex_*.db")
    )

    backups.sort(
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    return backups


# ==========================================
# GET LAST BACKUP
# ==========================================

def get_last_backup():

    backups = get_backups()

    if not backups:
        return None

    return backups[0]


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                reminder_date TEXT NOT NULL,
                reminder_time TEXT,
                completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(reminders)"
            ).fetchall()
        }

        if "notification_sent" not in columns:

            connection.execute("""
                ALTER TABLE reminders
                ADD COLUMN notification_sent INTEGER DEFAULT 0
            """)

    run_daily_backup()


# ==========================================
# ADD REMINDER
# ==========================================

def add_reminder(title, date, time):

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO reminders (
                title,
                reminder_date,
                reminder_time
            )
            VALUES (?, ?, ?)
        """, (title, date, time))


# ==========================================
# GET REMINDERS
# ==========================================

def get_reminders():

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT
                id,
                title,
                reminder_date,
                reminder_time,
                completed
            FROM reminders
            ORDER BY reminder_date, reminder_time
        """)

        return cursor.fetchall()


# ==========================================
# GET DUE REMINDERS
# ==========================================

def get_due_reminders():

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT
                id,
                title,
                reminder_date,
                reminder_time
            FROM reminders
            WHERE completed = 0
            AND notification_sent = 0
            AND datetime(
                reminder_date || ' ' ||
                COALESCE(NULLIF(reminder_time, ''), '00:00')
            ) <= datetime(?)
            ORDER BY reminder_date, reminder_time
        """, (current_time,))

        return cursor.fetchall()


# ==========================================
# MARK NOTIFICATION AS SENT
# ==========================================

def mark_notification_sent(reminder_id):

    with get_connection() as connection:

        connection.execute("""
            UPDATE reminders
            SET notification_sent = 1
            WHERE id = ?
        """, (reminder_id,))


# ==========================================
# COMPLETE REMINDER
# ==========================================

def complete_reminder(reminder_id):

    with get_connection() as connection:

        connection.execute("""
            UPDATE reminders
            SET completed = 1
            WHERE id = ?
        """, (reminder_id,))


# ==========================================
# DELETE REMINDER
# ==========================================

def delete_reminder(reminder_id):

    with get_connection() as connection:

        connection.execute("""
            DELETE FROM reminders
            WHERE id = ?
        """, (reminder_id,))


# ==========================================
# DASHBOARD STATISTICS
# ==========================================

def get_statistics():

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(completed), 0),
                COALESCE(SUM(
                    CASE
                        WHEN reminder_date >= date('now', 'localtime')
                        AND completed = 0
                        THEN 1
                        ELSE 0
                    END
                ), 0)
            FROM reminders
        """)

        return cursor.fetchone()


# ==========================================
# STARTUP TEST
# ==========================================

if __name__ == "__main__":

    initialize_database()

    print("\nNEX database ready.")
    print("Notification tracking enabled.")
    print("Backup system enabled.")
    print(f"Database location: {DATABASE}")
    print(f"Backup location: {BACKUP_DIR}")

    last_backup = get_last_backup()

    if last_backup:

        print(f"Latest backup: {last_backup.name}")

    else:

        print("No backups available.")
