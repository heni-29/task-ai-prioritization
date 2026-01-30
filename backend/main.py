from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException
from models.task import Task, TaskDependency
from sqlalchemy.orm import aliased
from services.run_prioritization import run_prioritization
from fastapi import Query

import models

from db import get_db
from models.task import Task
from schemas.task import TaskCreate, TaskResponse, TaskUpdate

app = FastAPI()


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.get("/tasks", response_model=list[TaskResponse])
def list_tasks(
    status: str | None = None,
    assigned_to: UUID | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Task)

    if status:
        query = query.filter(Task.status == status)

    if assigned_to:
        query = query.filter(Task.assigned_to == assigned_to)

    return query.all()



@app.post("/tasks", response_model=TaskResponse)
def create_task(
    task_in: TaskCreate,
    db: Session = Depends(get_db),
):
    task = Task(
        team_id=task_in.team_id,
        title=task_in.title,
        description=task_in.description,
        status=task_in.status,
        deadline=task_in.deadline,
        assigned_to=task_in.assigned_to,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    task_in: TaskUpdate,
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    for field, value in task_in.model_dump(exclude_unset=True).items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: UUID,
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

@app.get("/tasks/blocked", response_model=list[TaskResponse])
def get_blocked_tasks(db: Session = Depends(get_db)):
    DepTask = aliased(Task)

    blocked_tasks = (
        db.query(Task)
        .join(TaskDependency, TaskDependency.task_id == Task.id)
        .join(DepTask, TaskDependency.depends_on == DepTask.id)
        .filter(DepTask.status != "done")
        .distinct()
        .all()
    )

    return blocked_tasks

@app.get("/tasks/unblocked", response_model=list[TaskResponse])
def get_unblocked_tasks(db: Session = Depends(get_db)):
    DepTask = aliased(Task)

    blocked_subquery = (
        db.query(TaskDependency.task_id)
        .join(DepTask, TaskDependency.depends_on == DepTask.id)
        .filter(DepTask.status != "done")
        .subquery()
    )

    return (
        db.query(Task)
        .filter(Task.id.notin_(blocked_subquery))
        .filter(Task.status != "done")
        .all()
    )

@app.post("/teams/{team_id}/prioritize")
def prioritize_tasks(team_id: UUID, db: Session = Depends(get_db)):
    prioritization_id = run_prioritization(team_id, db)
    return {
        "prioritization_id": prioritization_id,
        "status": "completed"
    }

@app.get(
    "/teams/{team_id}/tasks/prioritized",
    response_model=list[TaskResponse],
)
def get_prioritized_tasks(
    team_id: UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return (
        db.query(Task)
        .filter(Task.team_id == team_id)
        .filter(Task.status != "done")
        .order_by(Task.priority_score.desc().nullslast())
        .limit(limit)
        .offset(offset)
        .all()
    )

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: UUID, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task

