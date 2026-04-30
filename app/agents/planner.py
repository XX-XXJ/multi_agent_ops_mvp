from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class PlannerAgent(BaseAgent):
    name = "PlannerAgent"
    role = "运营方案规划"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        channel = task.get("channel") or "私域、邮件、社媒、站内消息"
        priority = task.get("priority") or "medium"
        cadence = "24 小时内完成首轮投放" if priority == "high" else "3 个工作日内完成首轮闭环"

        plan = [
            {"step": 1, "name": "目标确认", "owner": "运营负责人", "output": "目标、受众、渠道、成功指标"},
            {"step": 2, "name": "用户与场景拆解", "owner": "ResearchAgent", "output": "用户痛点、动机、触达时机"},
            {"step": 3, "name": "内容生产", "owner": "ContentAgent", "output": "主文案、渠道版本、CTA"},
            {"step": 4, "name": "数据方案", "owner": "DataAnalystAgent", "output": "KPI、埋点、看板、复盘口径"},
            {"step": 5, "name": "执行编排", "owner": "ExecutionAgent", "output": "SOP、自动化动作、排期"},
            {"step": 6, "name": "质检发布", "owner": "QualityAgent", "output": "风险清单、上线建议"},
        ]
        context.add("plan", plan)
        context.add("channel_mix", channel)
        context.add("cadence", cadence)

        lines = ["# 运营任务拆解方案", "", self._task_brief(task), "", f"建议节奏：{cadence}", f"建议渠道：{channel}", "", "## Agent 协作流程"]
        for item in plan:
            lines.append(f"{item['step']}. **{item['name']}**｜负责人：{item['owner']}｜交付物：{item['output']}")
        lines.extend([
            "",
            "## 协作原则",
            "- 每个 Agent 只负责自己的专业产出，最终由 QualityAgent 统一质检。",
            "- 产出默认进入待确认状态，人工确认后再执行对外动作。",
            "- 关键指标必须可追踪，避免只输出文案而无法复盘。",
        ])
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary=f"已完成任务拆解，形成 {len(plan)} 个协作步骤。",
            artifact_name="01_运营任务拆解.md",
            artifact_content=content,
            data={"plan": plan, "cadence": cadence, "channel_mix": channel},
        )
