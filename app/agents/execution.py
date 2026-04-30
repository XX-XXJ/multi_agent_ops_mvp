from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class ExecutionAgent(BaseAgent):
    name = "ExecutionAgent"
    role = "执行自动化"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        cadence = context.get("cadence", "3 个工作日内完成首轮闭环")
        automations = [
            {"trigger": "任务创建", "action": "生成受众分层、渠道文案和 KPI 配置", "owner": "系统"},
            {"trigger": "人工确认文案", "action": "进入待投放队列，生成排期", "owner": "运营"},
            {"trigger": "投放后 2 小时", "action": "检查发送成功率和异常退订", "owner": "DataAnalystAgent"},
            {"trigger": "投放后 24 小时", "action": "输出首轮数据复盘和二次触达建议", "owner": "DataAnalystAgent"},
            {"trigger": "转化低于阈值", "action": "触发文案 A/B 版本和目标人群重筛", "owner": "ContentAgent + ResearchAgent"},
        ]
        checklist = [
            "确认活动目标和停止条件",
            "确认受众名单合法来源和去重规则",
            "确认每个渠道的文案、CTA 和落地页一致",
            "确认埋点已上线并能回传数据",
            "小流量灰度测试后再全量发送",
            "保留异常回滚方案和人工负责人",
        ]
        context.add("automations", automations)
        context.add("checklist", checklist)

        lines = ["# 执行 SOP 与自动化动作", "", f"建议执行节奏：{cadence}", "", "## 自动化编排"]
        for item in automations:
            lines.append(f"- **触发器：{item['trigger']}** → 动作：{item['action']}；负责人：{item['owner']}。")
        lines.append("\n## 上线前检查清单")
        lines += [f"- [ ] {item}" for item in checklist]
        lines.extend([
            "",
            "## MVP 当前实现说明",
            "- 当前版本不会真正调用外部短信、邮件或 CRM 平台。",
            "- 可以把本文件作为后续接入企业微信、飞书、邮件平台、HubSpot、Salesforce 或自研后台的执行蓝图。",
        ])
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary="已生成执行 SOP、自动化触发器和上线前检查清单。",
            artifact_name="05_执行SOP与自动化动作.md",
            artifact_content=content,
            data={"automations": automations, "checklist": checklist},
        )
