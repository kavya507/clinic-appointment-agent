import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "clinic.db"

def get_connection():
    # Open the existing database. A wrong path will raise an error.
    conn = sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=rw", uri=True)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def update_database():
    conn = get_connection()

    try:
        # Keep the check and the update together.
        conn.execute("BEGIN IMMEDIATE")

        row_count = conn.execute(
            "SELECT COUNT(*) FROM appointments"
        ).fetchone()[0]

        if row_count > 0:
            raise ValueError(
                "Appointments already exist. Stopping to protect your data."
            )

        # Rebuild the empty table with patient_id declared as TEXT.
        conn.execute("DROP TABLE appointments")

        conn.execute("""
            CREATE TABLE appointments (
                id               INTEGER PRIMARY KEY,
                patient_id       TEXT NOT NULL REFERENCES patients(id),
                slot_id          INTEGER NOT NULL REFERENCES slots(id),
                reason           TEXT,
                status           TEXT NOT NULL DEFAULT 'booked'
                                 CHECK (status IN ('booked', 'cancelled')),
                rescheduled_from INTEGER REFERENCES appointments(id),
                cancel_reason    TEXT,
                created_at       TEXT NOT NULL DEFAULT (datetime('now')),
                cancelled_at     TEXT
            )
        """)

        # Two booked appointments cannot use the same slot.
        conn.execute("""
            CREATE UNIQUE INDEX one_active_booking_per_slot
            ON appointments(slot_id)
            WHERE status = 'booked'
        """)

        conn.commit()
        print("Done. Appointments updated. Double-booking protection is active.")

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    update_database()