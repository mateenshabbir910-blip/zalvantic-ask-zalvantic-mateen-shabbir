"""SQLite storage for anonymised question analytics.

The analytics database is deliberately separate from the RAG knowledge base.
Every query uses parameters; no user input is interpolated into SQL.
"""

import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

ANSWERED_STATUS = "answered"

UNANSWERED_STATUSES = {
    "policy_refusal",
    "prompt_injection_refusal",
    "insufficient_evidence",
    "generation_error",
}

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS question_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    anonymised_question TEXT NOT NULL,
    created_at TEXT NOT NULL,
    was_answered INTEGER NOT NULL CHECK (was_answered IN (0, 1)),
    answer_status TEXT NOT NULL,
    language TEXT NOT NULL
)
"""

CREATE_INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_question_logs_unanswered
ON question_logs (was_answered, created_at DESC)
"""


@dataclass(frozen=True)
class QuestionLog:
    id: int
    anonymised_question: str
    created_at: str
    was_answered: bool
    answer_status: str
    language: str


class DatabaseError(RuntimeError):
    """Raised when the analytics database cannot be read or written."""


def _utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class QuestionLogStore:
    """Small SQLite repository with one connection per operation."""

    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with self._connect() as connection:
                connection.execute(CREATE_TABLE_SQL)
                connection.execute(CREATE_INDEX_SQL)
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not initialise database: {exc}") from exc

    def _connect(self):
        return sqlite3.connect(self.path, timeout=5.0)

    def ping(self):
        try:
            with self._connect() as connection:
                connection.execute("SELECT 1").fetchone()
            return True
        except sqlite3.Error:
            return False

    def log_question(
        self,
        anonymised_question,
        answer_status,
        language,
        was_answered=None,
    ):
        if not isinstance(anonymised_question, str) or not anonymised_question:
            raise ValueError("anonymised_question must be a non-empty string")

        if was_answered is None:
            was_answered = answer_status == ANSWERED_STATUS

        created_at = _utc_now()

        try:
            with self._lock, self._connect() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO question_logs (
                        anonymised_question,
                        created_at,
                        was_answered,
                        answer_status,
                        language
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        anonymised_question,
                        created_at,
                        int(bool(was_answered)),
                        answer_status,
                        language,
                    ),
                )
                return cursor.lastrowid
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not log question: {exc}") from exc

    def unanswered(self, limit=200):
        if limit <= 0:
            return []

        try:
            with self._connect() as connection:
                rows = connection.execute(
                    """
                    SELECT id, anonymised_question, created_at,
                           was_answered, answer_status, language
                    FROM question_logs
                    WHERE was_answered = 0
                    ORDER BY created_at DESC, id DESC
                    LIMIT ?
                    """,
                    (int(limit),),
                ).fetchall()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not read unanswered questions: {exc}") from exc

        return [
            QuestionLog(
                id=row[0],
                anonymised_question=row[1],
                created_at=row[2],
                was_answered=bool(row[3]),
                answer_status=row[4],
                language=row[5],
            )
            for row in rows
        ]

    def count_unanswered(self):
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT COUNT(*) FROM question_logs WHERE was_answered = 0"
                ).fetchone()
        except sqlite3.Error as exc:
            raise DatabaseError(
                f"Could not count unanswered questions: {exc}"
            ) from exc

        return int(row[0])

    def count_all(self):
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT COUNT(*) FROM question_logs"
                ).fetchone()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not count questions: {exc}") from exc

        return int(row[0])

    def purge_older_than(self, days):
        """Explicit retention helper; never called automatically.

        Operators must choose a documented retention policy before invoking
        this method. The default application behaviour is to retain rows.
        """
        if not isinstance(days, int) or days <= 0:
            raise ValueError("days must be a positive integer")

        cutoff = (
            datetime.now(timezone.utc) - timedelta(days=days)
        ).replace(microsecond=0).isoformat()

        try:
            with self._lock, self._connect() as connection:
                cursor = connection.execute(
                    "DELETE FROM question_logs WHERE created_at < ?",
                    (cutoff,),
                )
                return cursor.rowcount
        except sqlite3.Error as exc:
            raise DatabaseError(f"Could not purge old rows: {exc}") from exc
