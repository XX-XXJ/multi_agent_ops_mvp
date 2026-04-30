from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class QualityAgent(BaseAgent):
    name = "QualityAgent"
    role = "质检与风控"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        risks = [
            {"level": "中", "item": "文案承诺过度", "fix": "避免绝对化表述，所有权益以实际规则为准。"},
            {"level": "高", "item": "未确认用户授权", "fix": "投放前确认名单来源、退订机制和隐私合规。"},
            {"level": "中", "item": "指标口径不一致", "fix": "上线前冻结 KPI 定义，复盘按同一口径统计。"},
            {"level": "低", "item": "渠道节奏过密", "fix": "同一用户设置频控，避免短期多次打扰。"},
        ]
        final_decision = "建议进入小流量灰度，完成数据回传验证后再全量执行。"
        score = 86
        context.add("risks", risks)
        context.add("quality_score", score)
        context.add("final_decision", final_decision)

        lines = ["# 质检与最终上线建议", "", f"任务：{task.get('title')}", "", f"综合评分：**{score}/100**", "", f"最终建议：{final_decision}", "", "## 风险清单"]
        for risk in risks:
            lines.append(f"- **{risk['level']}风险｜{risk['item']}**：{risk['fix']}")
        lines.extend([
            "",
            "## 发布条件",
            "- 完成文案人工确认。",
            "- 完成用户授权与退订机制检查。",
            "- 完成埋点验证和小流量灰度。",
            "- 明确负责人、回滚方式和复盘时间。",
        ])
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary=f"质检完成，综合评分 {score}/100，建议先灰度再全量。",
            artifact_name="06_质检与上线建议.md",
            artifact_content=content,
            data={"risks": risks, "quality_score": score, "final_decision": final_decision},
        )
