from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class ResearchAgent(BaseAgent):
    name = "ResearchAgent"
    role = "市场与用户分析"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        audience = task.get("target_audience") or "潜在用户、历史用户、活跃用户"
        objective = task.get("objective") or "提升转化"
        insights = [
            "用户需要明确知道本次活动能解决什么问题，而不是只看到促销或通知。",
            "首屏信息应包含利益点、行动成本和可信背书，降低用户决策阻力。",
            "不同渠道应保持同一核心卖点，但语气和长度要适配渠道。",
            "建议将高意向用户与普通用户分层触达，避免统一文案导致转化浪费。",
        ]
        segments = [
            {"name": "高意向用户", "signal": "近期访问、咨询、加购、点击过相似内容", "strategy": "强调稀缺性和直接 CTA"},
            {"name": "沉默用户", "signal": "历史注册或购买但近期无行为", "strategy": "强调新变化、补偿性权益和低门槛参与"},
            {"name": "新用户", "signal": "首次访问、首次关注、来源广告流量", "strategy": "强调信任建立、案例和简单路径"},
        ]
        hypotheses = [
            f"如果围绕“{objective[:60]}”建立一个明确利益点，点击率会高于泛化通知。",
            "如果在首条触达后 24 小时内进行二次提醒，整体转化率会提升。",
            "如果落地页 CTA 与触达文案保持一致，流失率会降低。",
        ]
        context.add("insights", insights)
        context.add("segments", segments)
        context.add("hypotheses", hypotheses)

        lines = ["# 用户与场景分析", "", f"目标受众：{audience}", "", "## 关键洞察"]
        lines += [f"- {item}" for item in insights]
        lines.append("\n## 用户分层建议")
        for seg in segments:
            lines.append(f"- **{seg['name']}**：识别信号：{seg['signal']}；触达策略：{seg['strategy']}。")
        lines.append("\n## 待验证假设")
        lines += [f"- {item}" for item in hypotheses]
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary="已补充用户分层、触达场景和验证假设。",
            artifact_name="02_用户与场景分析.md",
            artifact_content=content,
            data={"segments": segments, "hypotheses": hypotheses},
        )
