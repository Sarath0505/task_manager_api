
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db

# Create DB tables
Base.metadata.create_all(bind=engine)

# THIS is the FastAPI app object uvicorn looks for
app = FastAPI(
    title="Task Manager API",
    description="A simple Task Manager REST API built with FastAPI and SQLite.",
    version="1.0.0",
)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "message": "Task Manager API is running"}


@app.post(
    "/tasks",
    response_model=schemas.Task,
    status_code=status.HTTP_201_CREATED,
    tags=["tasks"],
)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    db_task = models.Task(
        title=task.title,
        description=task.description,
        status=task.status,
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@app.get("/tasks", response_model=List[schemas.Task], tags=["tasks"])
def list_tasks(
        status_filter: Optional[str] = None,
        db: Session = Depends(get_db),
):
    query = db.query(models.Task)
    if status_filter:
        query = query.filter(models.Task.status == status_filter)
    return query.order_by(models.Task.created_at.desc()).all()


@app.get("/tasks/{task_id}", response_model=schemas.Task, tags=["tasks"])
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    return task


@app.put("/tasks/{task_id}", response_model=schemas.Task, tags=["tasks"])
def update_task(
        task_id: int,
        task_update: schemas.TaskUpdate,
        db: Session = Depends(get_db),
):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.status is not None:
        task.status = task_update.status

    db.commit()
    db.refresh(task)
    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["tasks"],
)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )

    db.delete(task)
    db.commit()
    return None
