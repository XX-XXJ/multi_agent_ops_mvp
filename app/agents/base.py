from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentResult:
    agent_name: str
    summary: str
    artifact_name: str
    artifact_content: str
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentContext:
    task: dict[str, Any]
    memory: dict[str, Any] = field(default_factory=dict)

    def add(self, key: str, value: Any) -> None:
        self.memory[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self.memory.get(key, default)


class BaseAgent:
    name = "BaseAgent"
    role = "base"

    def run(self, context: AgentContext) -> AgentResult:
        raise NotImplementedError

    @staticmethod
    def _task_brief(task: dict[str, Any]) -> str:
        audience = task.get("target_audience") or "未指定"
        channel = task.get("channel") or "全渠道"
        return (
            f"任务：{task.get('title')}\n"
            f"目标：{task.get('objective')}\n"
            f"目标人群：{audience}\n"
            f"渠道：{channel}\n"
            f"优先级：{task.get('priority')}"
        )
