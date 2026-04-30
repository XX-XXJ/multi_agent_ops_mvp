from __future__ import annotations

from .base import AgentContext, AgentResult, BaseAgent


class ContentAgent(BaseAgent):
    name = "ContentAgent"
    role = "内容与话术生成"

    def run(self, context: AgentContext) -> AgentResult:
        task = context.task
        title = task.get("title") or "运营活动"
        objective = task.get("objective") or "提升用户转化"
        audience = task.get("target_audience") or "目标用户"
        channel = task.get("channel") or "私域、邮件、站内消息"

        core_message = f"围绕“{title}”，向{audience}清晰传达价值，并引导完成关键动作。"
        copies = {
            "私域短消息": f"你好，我们为你准备了「{title}」专项方案：{objective[:80]}。现在参与可优先获得完整指引，点击查看详情。",
            "邮件标题": f"{title}：一套可以立即执行的运营方案",
            "邮件正文": (
                f"你好，\n\n本次我们围绕「{title}」整理了专属方案。核心目标是：{objective}\n\n"
                "你可以先完成 1 个关键动作：查看方案详情并确认是否参与。\n\n"
                "建议今天完成确认，以便我们为你保留后续服务与资源。"
            ),
            "社媒文案": f"{title} 已启动。我们把目标、路径、执行清单和复盘指标整理成一套闭环方案，适合希望快速推进的团队。",
            "站内 Banner": f"{title}｜查看你的专属运营行动清单",
        }
        ctas = ["查看详情", "领取方案", "立即参与", "预约沟通", "完成确认"]
        context.add("core_message", core_message)
        context.add("copies", copies)
        context.add("ctas", ctas)

        lines = ["# 内容与触达话术", "", f"适用渠道：{channel}", "", f"核心信息：{core_message}", "", "## 渠道文案"]
        for name, copy in copies.items():
            lines.append(f"### {name}\n{copy}\n")
        lines.append("## CTA 备选")
        lines += [f"- {cta}" for cta in ctas]
        lines.extend([
            "",
            "## 文案使用建议",
            "- 首轮触达使用最短版本，二次触达补充价值解释。",
            "- 每个渠道只保留一个主 CTA，避免用户行动分散。",
            "- 对高意向用户强调稀缺与效率，对沉默用户强调变化与低门槛。",
        ])
        content = "\n".join(lines)
        return AgentResult(
            agent_name=self.name,
            summary="已生成多渠道文案、CTA 与使用建议。",
            artifact_name="03_渠道文案与话术.md",
            artifact_content=content,
            data={"copies": copies, "ctas": ctas},
        )
