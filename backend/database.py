"""Persistent SQLite Case Management and Investigation Repository for PowerGuard AI.

Maintains persistent investigation statuses, officer audit notes, and priority queues
that survive application restarts.
"""

from pathlib import Path
import sqlite3
from typing import Optional, Dict, Any
import pandas as pd


def get_db_path(path: str | Path = "powerguard.db") -> Path:
    """Resolve database path relative to project root."""
    p = Path(path)
    if not p.is_absolute():
        p = Path(__file__).parent.parent / path
    return p


def initialize_database(path: str | Path = "powerguard.db") -> None:
    """Create persistent SQLite tables and indexes if they do not exist."""
    db_path = get_db_path(path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Core Investigation Cases table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS investigation_cases (
            case_id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id TEXT UNIQUE NOT NULL,
            city TEXT NOT NULL,
            company TEXT NOT NULL,
            month INTEGER NOT NULL,
            monthly_hours REAL NOT NULL,
            expected_hours REAL,
            deviation_pct REAL,
            electricity_bill REAL NOT NULL,
            tariff_rate REAL NOT NULL,
            risk_score REAL NOT NULL,
            risk_level TEXT NOT NULL,
            anomaly_category TEXT,
            priority TEXT DEFAULT 'P2 - HIGH',
            status TEXT DEFAULT 'PENDING REVIEW',
            assigned_officer TEXT DEFAULT 'Unassigned',
            officer_notes TEXT DEFAULT '',
            flagged_reason TEXT,
            recommended_action TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Processing log table for backward compatibility
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS processing_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            record_count INTEGER NOT NULL
        )
        """
    )

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_case_status ON investigation_cases(status);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_case_risk ON investigation_cases(risk_score);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_case_record ON investigation_cases(record_id);")

    conn.commit()
    conn.close()


def log_processing(record_count: int, path: str | Path = "powerguard.db") -> None:
    """Record batch processing execution timestamp."""
    db_path = get_db_path(path)
    conn = sqlite3.connect(db_path)
    conn.execute(
        "INSERT INTO processing_log (record_count) VALUES (?)",
        (record_count,),
    )
    conn.commit()
    conn.close()


def sync_cases_from_anomalies(
    df: pd.DataFrame,
    path: str | Path = "powerguard.db",
    top_limit: int = 300,
) -> int:
    """Synchronize top suspicious records into the persistent investigation queue.
    
    Inserts new suspicious records without overwriting existing case statuses or officer notes.
    """
    db_path = get_db_path(path)
    initialize_database(db_path)

    # Filter to high/moderate risk records
    if "Risk Score" in df.columns:
        candidates = df[df["Risk Level"].isin(["HIGH", "MODERATE"])].sort_values(
            "Risk Score", ascending=False
        ).head(top_limit)
    else:
        candidates = df.head(top_limit)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    inserted_count = 0
    for _, row in candidates.iterrows():
        record_id = str(row["Record ID"])
        cursor.execute("SELECT 1 FROM investigation_cases WHERE record_id = ?", (record_id,))
        if cursor.fetchone() is None:
            cursor.execute(
                """
                INSERT INTO investigation_cases (
                    record_id, city, company, month, monthly_hours, expected_hours,
                    deviation_pct, electricity_bill, tariff_rate, risk_score, risk_level,
                    anomaly_category, priority, status, assigned_officer, officer_notes,
                    flagged_reason, recommended_action
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record_id,
                    str(row["City"]),
                    str(row["Company"]),
                    int(row["Month"]),
                    float(row["MonthlyHours"]),
                    float(row.get("ExpectedHours", row["MonthlyHours"])),
                    float(row.get("DeviationPct", 0.0)),
                    float(row["ElectricityBill"]),
                    float(row["TariffRate"]),
                    float(row.get("Risk Score", 0.0)),
                    str(row.get("Risk Level", "MODERATE")),
                    str(row.get("anomaly_category", "Unusual Consumption")),
                    str(row.get("Priority", "P2 - HIGH")),
                    "PENDING REVIEW",
                    "Unassigned",
                    "Auto-flagged by PowerGuard AI anomaly detection engine.",
                    str(row.get("anomaly_reason", "High deviation from baseline.")),
                    str(row.get("recommended_action", "Conduct field inspection.")),
                ),
            )
            inserted_count += 1

    conn.commit()
    conn.close()
    return inserted_count


def get_investigation_cases(
    path: str | Path = "powerguard.db",
    status: Optional[str] = None,
    priority: Optional[str] = None,
    city: Optional[str] = None,
) -> pd.DataFrame:
    """Retrieve persistent cases with optional multi-attribute filters."""
    db_path = get_db_path(path)
    initialize_database(db_path)

    query = "SELECT * FROM investigation_cases WHERE 1=1"
    params = []

    if status and status != "ALL":
        query += " AND status = ?"
        params.append(status)

    if priority and priority != "ALL":
        query += " AND priority = ?"
        params.append(priority)

    if city and city != "ALL":
        query += " AND city = ?"
        params.append(city)

    query += " ORDER BY risk_score DESC"

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def update_case(
    record_id: str,
    status: str,
    assigned_officer: str,
    officer_notes: str,
    priority: str,
    path: str | Path = "powerguard.db",
) -> bool:
    """Update case status, assigned officer, priority, and notes in persistent storage."""
    db_path = get_db_path(path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE investigation_cases
        SET status = ?,
            assigned_officer = ?,
            officer_notes = ?,
            priority = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE record_id = ?
        """,
        (status, assigned_officer, officer_notes, priority, record_id),
    )
    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def get_case_by_record_id(
    record_id: str, path: str | Path = "powerguard.db"
) -> Optional[Dict[str, Any]]:
    """Retrieve a single investigation case by its unique record ID."""
    db_path = get_db_path(path)
    initialize_database(db_path)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM investigation_cases WHERE record_id = ?", (record_id,))
    row = cursor.fetchone()
    conn.close()

    return dict(row) if row is not None else None


def get_case_statistics(path: str | Path = "powerguard.db") -> Dict[str, Any]:
    """Return summary KPI statistics from persistent case repository."""
    db_path = get_db_path(path)
    initialize_database(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM investigation_cases")
    total_cases = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM investigation_cases WHERE status = 'PENDING REVIEW'")
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM investigation_cases WHERE status = 'FIELD INSPECTION SCHEDULED'")
    scheduled = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM investigation_cases WHERE status = 'UNDER INVESTIGATION'")
    active = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM investigation_cases WHERE status = 'TAMPERING CONFIRMED'")
    theft_confirmed = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM investigation_cases WHERE status = 'CLEARED NORMAL'")
    cleared = cursor.fetchone()[0]

    conn.close()

    return {
        "total_cases": total_cases,
        "pending": pending,
        "scheduled": scheduled,
        "active": active,
        "theft_confirmed": theft_confirmed,
        "cleared": cleared,
    }
