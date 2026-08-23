from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def _get_task_or_404(db: Session, task_id: int) -> models.Task:
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def _ensure_can_modify(task: models.Task, current_user: models.User) -> None:
    """
    Admins can modify any task.
    Regular users can only modify tasks they own or tasks assigned to them.
    """
    is_admin = current_user.role == models.UserRole.admin
    is_owner = task.owner_id == current_user.id
    is_assignee = task.assigned_to_id == current_user.id
    if not (is_admin or is_owner or is_assignee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to modify this task",
        )


@router.post("/", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    task_in: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if task_in.assigned_to_id is not None:
        assignee = db.query(models.User).filter(models.User.id == task_in.assigned_to_id).first()
        if not assignee:
            raise HTTPException(status_code=400, detail="assigned_to_id does not match any user")

    new_task = models.Task(**task_in.model_dump(), owner_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@router.get("/", response_model=List[schemas.TaskOut])
def list_tasks(
    status_filter: Optional[models.TaskStatus] = None,
    priority_filter: Optional[models.TaskPriority] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Admins see every task.
    Regular users see only tasks they created or tasks assigned to them.
    """
    query = db.query(models.Task)

    if current_user.role != models.UserRole.admin:
        query = query.filter(
            (models.Task.owner_id == current_user.id)
            | (models.Task.assigned_to_id == current_user.id)
        )

    if status_filter:
        query = query.filter(models.Task.status == status_filter)
    if priority_filter:
        query = query.filter(models.Task.priority == priority_filter)

    return query.order_by(models.Task.created_at.desc()).all()


@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id)
    _ensure_can_modify(task, current_user)
    return task


@router.put("/{task_id}", response_model=schemas.TaskOut)
def update_task(
    task_id: int,
    task_in: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id)
    _ensure_can_modify(task, current_user)

    update_data = task_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    task = _get_task_or_404(db, task_id)
    # Only the task owner or an admin can delete - assignees cannot delete.
    if current_user.role != models.UserRole.admin and task.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the task owner or an admin can delete this task",
        )
    db.delete(task)
    db.commit()
    return None
