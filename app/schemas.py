from __future__ import annotations

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=120)
    objective: str = Field(..., min_length=5, max_length=3000)
    target_audience: str = Field("", max_length=500)
    channel: str = Field("", max_length=200)
    priority: str = Field("medium", pattern="^(low|medium|high)$")


class TaskOut(TaskCreate):
    id: int
    status: str
    created_at: str
    updated_at: str


class RunOut(BaseModel):
    id: int
    task_id: int
    status: str
    current_step: str
    summary: str
    created_at: str
    started_at: str | None = None
    finished_at: str | None = None
