import json
import sqlite3

from pathlib import Path
from typing import Optional

from src.models.audit import AuditResult
from contextlib import contextmanager


class SQLiteAuditStore:
    """Persistent storage for VoiceGuard audit results."""

    def __init__(self, database_path: str = "data/voiceguard.db"):
        self.database_path = str(database_path)

        Path(self.database_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.initialize()

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(
            self.database_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def initialize(self):
        with self._connect() as connection:
            connection.execute("PRAGMA journal_mode=WAL")

            connection.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    audit_id TEXT PRIMARY KEY,
                    call_id TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    requires_human_review INTEGER NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_audits_call_id
                ON audits(call_id, created_at)
            """)

    def save(self, result: AuditResult) -> None:
        data = result.model_dump(mode="json")

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO audits (
                    audit_id,
                    call_id,
                    risk_score,
                    requires_human_review,
                    result_json,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    str(result.audit_id),
                    result.call_id,
                    result.risk_score,
                    int(result.requires_human_review),
                    json.dumps(data),
                    result.audited_at.isoformat(),
                ),
            )

    def get_latest(self, call_id: str) -> Optional[AuditResult]:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT result_json
                FROM audits
                WHERE call_id = ?
                ORDER BY created_at DESC, rowid DESC
                LIMIT 1
                """,
                (call_id,),
            ).fetchone()

        if row is None:
            return None

        return AuditResult.model_validate_json(row["result_json"])

    def get_stats(self) -> dict:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    COUNT(*) AS total_audits,
                    COALESCE(AVG(risk_score), 0) AS average_risk_score,
                    COALESCE(
                        SUM(requires_human_review), 0
                    ) AS flagged_audits
                FROM audits
                """
            ).fetchone()

        return {
            "total_audits": row["total_audits"],
            "average_risk_score": round(
                row["average_risk_score"], 2
            ),
            "flagged_audits": row["flagged_audits"],
        }