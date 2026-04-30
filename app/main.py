from __future__ import annotations

import os
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import crud
from .db import init_db
from .schemas import TaskCreate
from .services.orchestrator import run_workflow

BASE_DIR = Path(__file__).resolve().parent
APP_NAME = os.getenv("OPS_APP_NAME", "Multi-Agent Ops Automation MVP")

app = FastAPI(title=APP_NAME, version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": APP_NAME}


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    init_db()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "app_name": APP_NAME,
            "tasks": crud.list_tasks(limit=20),
            "runs": crud.list_runs(limit=20),
            "agents": crud.list_agent_profiles(),
        },
    )


@app.post("/tasks")
def create_task_from_form(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    objective: str = Form(...),
    target_audience: str = Form(""),
    channel: str = Form(""),
    priority: str = Form("medium"),
) -> RedirectResponse:
    payload = TaskCreate(
        title=title,
        objective=objective,
        target_audience=target_audience,
        channel=channel,
        priority=priority,
    )
    task_id = crud.create_task(payload)
    run_id = crud.create_run(task_id)
    background_tasks.add_task(run_workflow, run_id, task_id)
    return RedirectResponse(url=f"/runs/{run_id}", status_code=303)


@app.post("/api/tasks")
def create_task_from_api(payload: TaskCreate, background_tasks: BackgroundTasks) -> JSONResponse:
    task_id = crud.create_task(payload)
    run_id = crud.create_run(task_id)
    background_tasks.add_task(run_workflow, run_id, task_id)
    return JSONResponse({"task_id": task_id, "run_id": run_id, "status": "queued"}, status_code=201)


@app.get("/api/tasks")
def api_tasks() -> dict[str, object]:
    return {"items": crud.list_tasks(limit=100)}


@app.get("/runs/{run_id}", response_class=HTMLResponse)
def run_detail(request: Request, run_id: int) -> HTMLResponse:
    run = crud.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    task = crud.get_task(run["task_id"])
    return templates.TemplateResponse(
        "run.html",
        {
            "request": request,
            "app_name": APP_NAME,
            "run": run,
            "task": task,
            "logs": crud.list_logs(run_id),
            "artifacts": crud.list_artifacts(run_id),
        },
    )


@app.get("/api/runs/{run_id}")
def api_run_detail(run_id: int) -> dict[str, object]:
    run = crud.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    return {
        "run": run,
        "task": crud.get_task(run["task_id"]),
        "logs": crud.list_logs(run_id),
        "artifacts": crud.list_artifacts(run_id),
    }


@app.post("/runs/{run_id}/rerun")
def rerun(run_id: int, background_tasks: BackgroundTasks) -> RedirectResponse:
    run = crud.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    new_run_id = crud.create_run(run["task_id"])
    background_tasks.add_task(run_workflow, new_run_id, run["task_id"])
    return RedirectResponse(url=f"/runs/{new_run_id}", status_code=303)


@app.get("/exports/{run_id}/markdown")
def export_markdown(run_id: int) -> Response:
    run = crud.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="run not found")
    artifacts = crud.list_artifacts(run_id)
    final_report = next((item for item in artifacts if item["name"].startswith("00_")), None)
    content = final_report["content"] if final_report else "\n\n".join(item["content"] for item in artifacts)
    filename = f"run_{run_id}_multi_agent_ops_report.md"
    headers = {"Content-Disposition": f"attachment; filename={filename}"}
    return Response(content=content, media_type="text/markdown; charset=utf-8", headers=headers)


@app.get("/favicon.ico")
def favicon() -> FileResponse:
    raise HTTPException(status_code=404, detail="No favicon")
