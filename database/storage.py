"""SQLite storage for prompt history."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List


def get_db_path() -> Path:
    return Path(os.getenv("PROMPTFORGE_DB_PATH", "database/promptforge.db"))


def ensure_db() -> None:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path = Path("database/schema.sql")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))


def save_result(payload: Dict[str, Any]) -> None:
    ensure_db()
    with sqlite3.connect(get_db_path()) as conn:
        conn.execute(
            """
            INSERT INTO prompt_history
            (created_at, target_ai, mode, tone, original_prompt, optimized_prompt, key_improvements, techniques_used, analysis_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["created_at"],
                payload["target_ai"],
                payload["mode"],
                payload["tone"],
                payload["original_prompt"],
                payload["optimized_prompt"],
                json.dumps(payload["key_improvements"]),
                json.dumps(payload["techniques_used"]),
                json.dumps(payload["analysis"]),
            ),
        )


def load_history(limit: int = 20) -> List[Dict[str, Any]]:
    ensure_db()
    with sqlite3.connect(get_db_path()) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM prompt_history ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def save_template(payload: Dict[str, Any]) -> None:
    ensure_db()
    with sqlite3.connect(get_db_path()) as conn:
        conn.execute(
            """
            INSERT INTO prompt_templates (name, target_ai, mode, tone, template_prompt, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                target_ai=excluded.target_ai,
                mode=excluded.mode,
                tone=excluded.tone,
                template_prompt=excluded.template_prompt,
                created_at=excluded.created_at
            """,
            (
                payload["name"],
                payload["target_ai"],
                payload["mode"],
                payload["tone"],
                payload["template_prompt"],
                payload["created_at"],
            ),
        )


def load_templates() -> List[Dict[str, Any]]:
    ensure_db()
    with sqlite3.connect(get_db_path()) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM prompt_templates ORDER BY name ASC",
        ).fetchall()
    return [dict(row) for row in rows]
