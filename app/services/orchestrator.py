from __future__ import annotations

import json
import time
from datetime import datetime
from typing import Any

from app import crud
from app.agents.base import AgentContext, BaseAgent
from app.agents.content import ContentAgent
from app.agents.data_analyst import DataAnalystAgent
from app.agents.execution import ExecutionAgent
from app.agents.planner import PlannerAgent
from app.agents.quality import QualityAgent
from app.agents.research import ResearchAgent

AGENT_PIPELINE: list[BaseAgent] = [
    PlannerAgent(),
    ResearchAgent(),
    ContentAgent(),
    DataAnalystAgent(),
    ExecutionAgent(),
    QualityAgent(),
]


def _now() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def _compact_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_final_report(task: dict[str, Any], artifacts: list[dict[str, Any]], memory: dict[str, Any]) -> str:
    title = task.get("title", "运营自动化任务")
    score = memory.get("quality_score", "N/A")
    decision = memory.get("final_decision", "暂无")
    lines = [
        f"# {title}｜多 Agent 协同运营自动化报告",
        "",
        "## 任务概览",
        f"- 目标：{task.get('objective')}",
        f"- 目标人群：{task.get('target_audience') or '未指定'}",
        f"- 渠道：{task.get('channel') or '未指定'}",
        f"- 优先级：{task.get('priority')}",
        "",
        "## 最终结论",
        f"- 质检评分：{score}/100" if isinstance(score, int) else f"- 质检评分：{score}",
        f"- 上线建议：{decision}",
        "",
        "## 关键交付物索引",
    ]
    for item in artifacts:
        lines.append(f"- {item['name']}")
    lines.append("\n---\n")
    for item in artifacts:
        lines.append(item["content"])
        lines.append("\n---\n")
    return "\n".join(lines)


def run_workflow(run_id: int, task_id: int) -> None:
    task = crud.get_task(task_id)
    if not task:
        crud.update_run(run_id, status="failed", current_step="task_not_found", summary="任务不存在", finished_at=_now())
        return

    context = AgentContext(task=task)
    crud.delete_run_artifacts(run_id)
    crud.update_task_status(task_id, "running")
    crud.update_run(run_id, status="running", current_step="初始化", started_at=_now(), summary="多 Agent 工作流已启动")

    try:
        for agent in AGENT_PIPELINE:
            crud.update_run(run_id, current_step=agent.name, summary=f"正在执行：{agent.role}")
            log_id = crud.create_log(
                run_id=run_id,
                agent_name=agent.name,
                status="running",
                input_text=_compact_json({"task": task, "memory_keys": list(context.memory.keys())}),
            )
            start = time.perf_counter()
            result = agent.run(context)
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            context.add(agent.name, result.data)
            crud.create_artifact(run_id, result.artifact_name, result.artifact_content)
            crud.finish_log(
                log_id=log_id,
                status="success",
                output=_compact_json({"summary": result.summary, "data": result.data}),
                duration_ms=elapsed_ms,
            )

        artifacts = crud.list_artifacts(run_id)
        final_report = build_final_report(task, artifacts, context.memory)
        crud.create_artifact(run_id, "00_最终运营自动化报告.md", final_report)
        crud.update_run(
            run_id,
            status="success",
            current_step="完成",
            summary="多 Agent 协同工作流执行完成，已生成最终报告。",
            finished_at=_now(),
        )
        crud.update_task_status(task_id, "completed")
    except Exception as exc:  # noqa: BLE001 - MVP requires robust failure capture.
        crud.update_run(
            run_id,
            status="failed",
            current_step="异常终止",
            summary=f"工作流失败：{exc}",
            finished_at=_now(),
        )
        crud.update_task_status(task_id, "failed")
