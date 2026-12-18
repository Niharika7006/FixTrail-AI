
import sqlite3
from pathlib import Path

from backend.hindsight_memory import remember_verified_repair

DB_PATH = Path(__file__).resolve().parent.parent / "fixtrail.db"


def initialize_database():

    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine TEXT NOT NULL,
            machine_type TEXT NOT NULL,
            symptoms TEXT NOT NULL,
            error_code TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT,
            confirmed_cause TEXT,
            repair_action TEXT,
            outcome TEXT,
            memory_saved INTEGER DEFAULT 0
        )
    """)

    # Add the tracking column to existing databases
    # without deleting any existing incident records.

    columns = [
        row[1]
        for row in connection.execute(
            "PRAGMA table_info(incidents)"
        ).fetchall()
    ]

    if "memory_saved" not in columns:

        connection.execute("""
            ALTER TABLE incidents
            ADD COLUMN memory_saved INTEGER DEFAULT 0
        """)

    connection.commit()
    connection.close()


def add_incident(incident):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.execute("""
        INSERT INTO incidents (
            machine,
            machine_type,
            symptoms,
            error_code,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        incident["machine"],
        incident["type"],
        incident["symptoms"],
        incident["error_code"],
        incident["status"],
        incident["created_at"]
    ))

    incident_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return incident_id


def get_all_incidents():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    rows = connection.execute(
        "SELECT * FROM incidents ORDER BY id DESC"
    ).fetchall()

    incidents = [dict(row) for row in rows]

    connection.close()

    return incidents


def save_repair_outcome(
    incident_id,
    confirmed_cause,
    repair_action,
    outcome
):
    """Save repair details and store them in Hindsight once."""

    status = (
        "Resolved"
        if outcome == "Successfully Resolved"
        else "Pending"
    )

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    # Read the previous record before updating it.

    previous = connection.execute(
        "SELECT * FROM incidents WHERE id = ?",
        (incident_id,)
    ).fetchone()

    if not previous:
        connection.close()
        raise ValueError("Incident record was not found.")

    previous = dict(previous)

    # If the repair information changes, allow a new
    # Hindsight submission for the updated information.

    changed = (
        previous.get("confirmed_cause") != confirmed_cause
        or previous.get("repair_action") != repair_action
        or previous.get("outcome") != outcome
    )

    memory_saved = (
        0 if changed
        else previous.get("memory_saved", 0)
    )

    connection.execute("""
        UPDATE incidents
        SET confirmed_cause = ?,
            repair_action = ?,
            outcome = ?,
            status = ?,
            memory_saved = ?
        WHERE id = ?
    """, (
        confirmed_cause,
        repair_action,
        outcome,
        status,
        memory_saved,
        incident_id
    ))

    connection.commit()

    row = connection.execute(
        "SELECT * FROM incidents WHERE id = ?",
        (incident_id,)
    ).fetchone()

    incident = dict(row)

    connection.close()

    # Do not submit the same unchanged record again.

    if incident.get("memory_saved") == 1:
        return "already_saved"

    try:

        saved = remember_verified_repair(incident)

        if saved:

            connection = sqlite3.connect(DB_PATH)

            connection.execute("""
                UPDATE incidents
                SET memory_saved = 1
                WHERE id = ?
            """, (incident_id,))

            connection.commit()
            connection.close()

            return "saved"

        return "not_saved"

    except Exception as error:

        print("Hindsight memory error:", error)

        return "failed"


# Keep this function for compatibility with existing code.

def record_repair_outcome(
    incident,
    confirmed_cause,
    repair_action,
    outcome
):

    incident["confirmed_cause"] = confirmed_cause
    incident["repair_action"] = repair_action
    incident["outcome"] = outcome

    if outcome == "Successfully Resolved":
        incident["status"] = "Resolved"
    else:
        incident["status"] = "Pending"

    return incident
