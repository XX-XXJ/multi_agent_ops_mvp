from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class DataAnalystAgent(BaseAgent):
    name = "DataAnalystAgent"
    role = "指标与数据分析"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        kpis = [
            {"metric": "触达人数", "definition": "成功发送或成功曝光的用户数", "target": "按渠道拆分统计"},
            {"metric": "打开率/点击率", "definition": "打开或点击用户数 / 触达人数", "target": "识别文案吸引力"},
            {"metric": "转化率", "definition": "完成目标动作用户数 / 点击用户数", "target": "衡量落地页和 CTA 有效性"},
            {"metric": "转化成本", "definition": "投入成本 / 完成目标动作用户数", "target": "衡量投入产出"},
            {"metric": "次日/7日留存", "definition": "完成动作后继续活跃用户占比", "target": "避免短期转化虚高"},
        ]
        events = [
            "ops_task_sent",
            "ops_task_opened",
            "ops_task_clicked",
            "landing_page_viewed",
            "cta_submitted",
            "conversion_completed",
        ]
        dashboard_fields = ["date", "channel", "segment", "sent", "opened", "clicked", "converted", "cost", "revenue"]
        sql = """
SELECT
  date,
  channel,
  segment,
  SUM(sent) AS sent,
  SUM(opened) AS opened,
  ROUND(SUM(opened) * 1.0 / NULLIF(SUM(sent), 0), 4) AS open_rate,
  SUM(clicked) AS clicked,
  ROUND(SUM(clicked) * 1.0 / NULLIF(SUM(opened), 0), 4) AS click_rate,
  SUM(converted) AS converted,
  ROUND(SUM(converted) * 1.0 / NULLIF(SUM(clicked), 0), 4) AS conversion_rate
FROM ops_campaign_daily
WHERE task_id = :task_id
GROUP BY date, channel, segment
ORDER BY date DESC;
""".strip()
        context.add("kpis", kpis)
        context.add("events", events)
        context.add("dashboard_fields", dashboard_fields)

        lines = ["# 指标、埋点与复盘方案", "", f"任务：{task.get('title')}", "", "## 核心 KPI"]
        for item in kpis:
            lines.append(f"- **{item['metric']}**：{item['definition']}；用途：{item['target']}。")
        lines.append("\n## 建议埋点事件")
        lines += [f"- `{event}`" for event in events]
        lines.append("\n## 看板字段")
        lines.append(", ".join(f"`{field}`" for field in dashboard_fields))
        lines.append("\n## 示例 SQL")
        lines.append(f"```sql\n{sql}\n```")
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary="已定义 KPI、埋点事件、看板字段和示例 SQL。",
            artifact_name="04_指标与埋点方案.md",
            artifact_content=content,
            data={"kpis": kpis, "events": events, "dashboard_fields": dashboard_fields},
        )
