from __future__ import annotations

from app.db import init_db
from app import crud
from app.schemas import TaskCreate
from app.services.orchestrator import run_workflow


def main() -> None:
    init_db()
    payload = TaskCreate(
        title="新用户 7 日激活运营",
        objective="提升新注册用户 7 日内首次关键行为完成率，并沉淀可复用的私域触达 SOP。",
        target_audience="近 7 天注册但未完成关键行为的新用户",
        channel="企业微信、邮件、站内信",
        priority="high",
    )
    task_id = crud.create_task(payload)
    run_id = crud.create_run(task_id)
    run_workflow(run_id, task_id)
    print(f"Demo created. Open http://127.0.0.1:8000/runs/{run_id}")


if __name__ == "__main__":
    main()
