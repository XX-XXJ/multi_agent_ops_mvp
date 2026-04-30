from __future__ import annotations

from typing import Any

from .db import get_conn
from .schemas import TaskCreate


def row_to_dict(row: Any) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def list_agent_profiles() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM agent_profiles ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def create_task(payload: TaskCreate) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO tasks(title, objective, target_audience, channel, priority)
            VALUES (?, ?, ?, ?, ?)
            """,
            (payload.title, payload.objective, payload.target_audience, payload.channel, payload.priority),
        )
        return int(cur.lastrowid)


def list_tasks(limit: int = 50) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_task(task_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return row_to_dict(row)


def update_task_status(task_id: int, status: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, task_id),
        )


def create_run(task_id: int) -> int:
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO runs(task_id, status) VALUES (?, 'queued')", (task_id,))
        return int(cur.lastrowid)


def get_run(run_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
    return row_to_dict(row)


def get_latest_run_for_task(task_id: int) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM runs WHERE task_id = ? ORDER BY id DESC LIMIT 1",
            (task_id,),
        ).fetchone()
    return row_to_dict(row)


def list_runs(limit: int = 30) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT runs.*, tasks.title AS task_title
            FROM runs
            JOIN tasks ON tasks.id = runs.task_id
            ORDER BY runs.id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def update_run(run_id: int, **fields: Any) -> None:
    if not fields:
        return
    columns = ", ".join(f"{key} = ?" for key in fields)
    values = list(fields.values()) + [run_id]
    with get_conn() as conn:
        conn.execute(f"UPDATE runs SET {columns} WHERE id = ?", values)


def create_log(run_id: int, agent_name: str, status: str, input_text: str = "") -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO agent_logs(run_id, agent_name, status, input)
            VALUES (?, ?, ?, ?)
            """,
            (run_id, agent_name, status, input_text),
        )
        return int(cur.lastrowid)


def finish_log(log_id: int, status: str, output: str, duration_ms: int) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE agent_logs
            SET status = ?, output = ?, duration_ms = ?, finished_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, output, duration_ms, log_id),
        )


def list_logs(run_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM agent_logs WHERE run_id = ? ORDER BY id ASC",
            (run_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def create_artifact(run_id: int, name: str, content: str, artifact_type: str = "markdown") -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO artifacts(run_id, name, type, content)
            VALUES (?, ?, ?, ?)
            """,
            (run_id, name, artifact_type, content),
        )
        return int(cur.lastrowid)


def list_artifacts(run_id: int) -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM artifacts WHERE run_id = ? ORDER BY id ASC",
            (run_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def delete_run_artifacts(run_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM agent_logs WHERE run_id = ?", (run_id,))
        conn.execute("DELETE FROM artifacts WHERE run_id = ?", (run_id,))
