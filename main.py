from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(
    title="Task Manager API",
    description="A simple Task Manager REST API built with FastAPI, deployed on Render.",
    version="1.0.0"
)

# In-memory storage
tasks = {}


# ── Models ───────────────────────────────────────────────────────────────────
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    is_completed: bool = False


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None


class Task(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    is_completed: bool
    created_at: str
    updated_at: str


# ── Routes ───────────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to the Task Manager API 🚀",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.get("/tasks", response_model=List[Task], tags=["Tasks"])
def get_tasks():
    """List all tasks."""
    return list(tasks.values())


@app.post("/tasks", response_model=Task, status_code=201, tags=["Tasks"])
def create_task(payload: TaskCreate):
    """Create a new task."""
    task_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    task = Task(
        id=task_id,
        title=payload.title,
        description=payload.description,
        is_completed=payload.is_completed,
        created_at=now,
        updated_at=now,
    )
    tasks[task_id] = task
    return task


@app.get("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def get_task(task_id: str):
    """Get a specific task."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


@app.put("/tasks/{task_id}", response_model=Task, tags=["Tasks"])
def update_task(task_id: str, payload: TaskUpdate):
    """Update a task."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    task = tasks[task_id].dict()
    updates = {k: v for k, v in payload.dict().items() if v is not None}
    task.update(updates)
    task["updated_at"] = datetime.utcnow().isoformat()
    tasks[task_id] = Task(**task)
    return tasks[task_id]


@app.delete("/tasks/{task_id}", tags=["Tasks"])
def delete_task(task_id: str):
    """Delete a task."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
    return {"message": f"Task {task_id} deleted successfully"}
