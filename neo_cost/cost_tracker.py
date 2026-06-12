"""
Token-level cost attribution module.
Tracks API calls with prompt/completion token counts using SQLite,
supports per-project, per-model aggregation and time-series logging.
"""

import sqlite3
import json
import time
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from neo_cost.pricing_db import calculate_call_cost, get_model_info
from neo_cost.config import get_data_dir


class CostTracker:
    """Tracks AI API call costs with SQLite persistence."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path:
            self.db_path = db_path
        else:
            data_dir = get_data_dir()
            self.db_path = str(data_dir / "cost_tracker.db")

        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = self._get_conn()
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS cost_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                model_id TEXT NOT NULL,
                provider TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL,
                completion_tokens INTEGER NOT NULL,
                total_tokens INTEGER NOT NULL,
                input_cost REAL NOT NULL,
                output_cost REAL NOT NULL,
                total_cost REAL NOT NULL,
                project TEXT NOT NULL DEFAULT 'default',
                session_id TEXT,
                metadata TEXT
            );

            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                project TEXT NOT NULL DEFAULT 'default',
                model_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                prompt_tokens_total INTEGER DEFAULT 0,
                completion_tokens_total INTEGER DEFAULT 0,
                cost_total REAL DEFAULT 0.0,
                call_count INTEGER DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_cost_timestamp ON cost_logs(timestamp);
            CREATE INDEX IF NOT EXISTS idx_cost_model ON cost_logs(model_id);
            CREATE INDEX IF NOT EXISTS idx_cost_project ON cost_logs(project);
            CREATE INDEX IF NOT EXISTS idx_cost_session ON cost_logs(session_id);
        """)
        conn.commit()
        conn.close()

    def log_call(
        self,
        model_id: str,
        prompt_tokens: int,
        completion_tokens: int,
        project: str = "default",
        session_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        """Log an API call and return cost breakdown."""
        cost_info = calculate_call_cost(model_id, prompt_tokens, completion_tokens)

        if "error" in cost_info:
            return cost_info

        conn = self._get_conn()
        now = datetime.utcnow().isoformat()

        conn.execute(
            """INSERT INTO cost_logs
               (timestamp, model_id, provider, prompt_tokens, completion_tokens,
                total_tokens, input_cost, output_cost, total_cost, project, session_id, metadata)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                now,
                cost_info["model_id"],
                cost_info["provider"],
                cost_info["prompt_tokens"],
                cost_info["completion_tokens"],
                cost_info["total_tokens"],
                cost_info["input_cost"],
                cost_info["output_cost"],
                cost_info["total_cost"],
                project,
                session_id,
                json.dumps(metadata) if metadata else None,
            ),
        )

        if session_id:
            # Check if session exists first, create if not
            existing = conn.execute(
                "SELECT id FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if not existing:
                now_iso = datetime.utcnow().isoformat()
                conn.execute(
                    """INSERT INTO sessions (id, project, model_id, created_at)
                       VALUES (?, ?, ?, ?)""",
                    (session_id, project, model_id, now_iso),
                )
            conn.execute(
                """UPDATE sessions SET
                   prompt_tokens_total = prompt_tokens_total + ?,
                   completion_tokens_total = completion_tokens_total + ?,
                   cost_total = cost_total + ?,
                   call_count = call_count + 1
                   WHERE id = ?""",
                (prompt_tokens, completion_tokens, cost_info["total_cost"], session_id),
            )

        conn.commit()
        conn.close()

        return cost_info

    def start_session(
        self,
        session_id: str,
        project: str = "default",
        model_id: str = "default",
    ) -> dict:
        """Start a new tracking session."""
        conn = self._get_conn()
        now = datetime.utcnow().isoformat()
        conn.execute(
            """INSERT OR IGNORE INTO sessions
               (id, project, model_id, created_at)
               VALUES (?, ?, ?, ?)""",
            (session_id, project, model_id, now),
        )
        conn.commit()
        conn.close()
        return {"session_id": session_id, "project": project, "created_at": now}

    def summary(self, days: Optional[int] = None) -> dict:
        """Get aggregated cost summary."""
        conn = self._get_conn()

        where = ""
        if days:
            cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
            where = f"WHERE timestamp >= '{cutoff}'"

        # Overall totals
        row = conn.execute(
            f"""SELECT
                   COUNT(*) as total_calls,
                   COALESCE(SUM(prompt_tokens), 0) as total_prompt_tokens,
                   COALESCE(SUM(completion_tokens), 0) as total_completion_tokens,
                   COALESCE(SUM(total_tokens), 0) as total_tokens,
                   COALESCE(SUM(input_cost), 0) as total_input_cost,
                   COALESCE(SUM(output_cost), 0) as total_output_cost,
                   COALESCE(SUM(total_cost), 0) as total_cost
                FROM cost_logs {where}""",
        ).fetchone()

        # Per-model breakdown
        model_rows = conn.execute(
            f"""SELECT model_id, provider,
                       COUNT(*) as calls,
                       SUM(prompt_tokens) as prompt_tokens,
                       SUM(completion_tokens) as completion_tokens,
                       SUM(total_cost) as cost
                FROM cost_logs {where}
                GROUP BY model_id
                ORDER BY cost DESC""",
        ).fetchall()

        # Per-project breakdown
        project_rows = conn.execute(
            f"""SELECT project,
                       COUNT(*) as calls,
                       SUM(total_tokens) as total_tokens,
                       SUM(total_cost) as cost
                FROM cost_logs {where}
                GROUP BY project
                ORDER BY cost DESC""",
        ).fetchall()

        conn.close()

        return {
            "total_calls": row["total_calls"],
            "total_prompt_tokens": row["total_prompt_tokens"],
            "total_completion_tokens": row["total_completion_tokens"],
            "total_tokens": row["total_tokens"],
            "total_input_cost": round(row["total_input_cost"], 6),
            "total_output_cost": round(row["total_output_cost"], 6),
            "total_cost": round(row["total_cost"], 6),
            "by_model": [
                {
                    "model_id": r["model_id"],
                    "provider": r["provider"],
                    "calls": r["calls"],
                    "prompt_tokens": r["prompt_tokens"],
                    "completion_tokens": r["completion_tokens"],
                    "cost": round(r["cost"], 6),
                }
                for r in model_rows
            ],
            "by_project": [
                {
                    "project": r["project"],
                    "calls": r["calls"],
                    "total_tokens": r["total_tokens"],
                    "cost": round(r["cost"], 6),
                }
                for r in project_rows
            ],
        }

    def get_calls(self, limit: int = 20) -> list:
        """Get recent calls."""
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT * FROM cost_logs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_project_stats(self, project: str) -> dict:
        """Get statistics for a specific project."""
        conn = self._get_conn()
        row = conn.execute(
            """SELECT
                   COUNT(*) as calls,
                   SUM(prompt_tokens) as prompt_tokens,
                   SUM(completion_tokens) as completion_tokens,
                   SUM(total_cost) as cost
                FROM cost_logs WHERE project = ?""",
            (project,),
        ).fetchone()

        model_rows = conn.execute(
            """SELECT model_id, COUNT(*) as calls, SUM(total_cost) as cost
                FROM cost_logs WHERE project = ?
                GROUP BY model_id ORDER BY cost DESC""",
            (project,),
        ).fetchall()

        conn.close()
        return {
            "project": project,
            "calls": row["calls"],
            "prompt_tokens": row["prompt_tokens"],
            "completion_tokens": row["completion_tokens"],
            "cost": round(row["cost"], 6),
            "by_model": [
                {"model_id": r["model_id"], "calls": r["calls"], "cost": round(r["cost"], 6)}
                for r in model_rows
            ],
        }

    def time_series(self, days: int = 7) -> list:
        """Get daily cost time series."""
        conn = self._get_conn()
        cutoff = (datetime.utcnow() - timedelta(days=days)).isoformat()
        rows = conn.execute(
            """SELECT DATE(timestamp) as day,
                      COUNT(*) as calls,
                      SUM(total_tokens) as tokens,
                      SUM(total_cost) as cost
               FROM cost_logs
               WHERE timestamp >= ?
               GROUP BY DATE(timestamp)
               ORDER BY day""",
            (cutoff,),
        ).fetchall()
        conn.close()
        return [
            {
                "day": r["day"],
                "calls": r["calls"],
                "tokens": r["tokens"],
                "cost": round(r["cost"], 6),
            }
            for r in rows
        ]

    def clear_all(self) -> dict:
        """Clear all cost logs and sessions."""
        conn = self._get_conn()
        conn.execute("DELETE FROM cost_logs")
        conn.execute("DELETE FROM sessions")
        conn.commit()
        conn.close()
        return {"status": "cleared", "message": "All cost data deleted"}