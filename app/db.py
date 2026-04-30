from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "ops.db"
DB_PATH = Path(os.getenv("OPS_DB_PATH", str(DEFAULT_DB_PATH)))


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                objective TEXT NOT NULL,
                target_audience TEXT DEFAULT '',
                channel TEXT DEFAULT '',
                priority TEXT DEFAULT 'medium',
                status TEXT DEFAULT 'created',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                status TEXT DEFAULT 'queued',
                current_step TEXT DEFAULT '',
                summary TEXT DEFAULT '',
                started_at TEXT,
                finished_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(task_id) REFERENCES tasks(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                agent_name TEXT NOT NULL,
                status TEXT NOT NULL,
                input TEXT DEFAULT '',
                output TEXT DEFAULT '',
                started_at TEXT DEFAULT CURRENT_TIMESTAMP,
                finished_at TEXT,
                duration_ms INTEGER DEFAULT 0,
                FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS artifacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                type TEXT DEFAULT 'markdown',
                content TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(run_id) REFERENCES runs(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS agent_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                role TEXT NOT NULL,
                enabled INTEGER DEFAULT 1,
                description TEXT DEFAULT ''
            );
            """
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO agent_profiles(name, role, description)
            VALUES (?, ?, ?)
            """,
            [
                ("PlannerAgent", "运营方案规划", "拆解目标，生成可执行任务流和责任边界。"),
                ("ResearchAgent", "市场与用户分析", "补充场景假设、用户痛点、触达策略和增长机会。"),
                ("ContentAgent", "内容与话术生成", "生成活动文案、私域触达话术、邮件与社媒内容。"),
                ("DataAnalystAgent", "指标与数据分析", "定义 KPI、埋点、看板字段和复盘口径。"),
                ("ExecutionAgent", "执行自动化", "输出可落地的 SOP、自动化动作和检查清单。"),
                ("QualityAgent", "质检与风控", "进行合规、品牌一致性、风险和可执行性检查。"),
            ],
        )
