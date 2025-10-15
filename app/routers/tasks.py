from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import User, Task
from app.schemas import TaskCreate, TaskUpdate, TaskResponse
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[TaskResponse])
async def get_user_tasks(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[Task]:
    """
    Получение всех задач пользователя
    
    Args:
        skip: Количество пропускаемых записей
        limit: Максимальное количество записей
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        List[Task]: Список задач пользователя
    """
    result = await db.execute(
        select(Task)
        .where(Task.owner_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Task.due_date)
    )
    tasks = result.scalars().all()
    return tasks

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Создание новой задачи
    
    Args:
        task_data: Данные для создания задачи
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        Task: Созданная задача
    """
    # Если дата не указана, устанавливаем текущую дату
    due_date = task_data.due_date if task_data.due_date else datetime.utcnow()
    
    db_task = Task(
        title=task_data.title,
        description=task_data.description,
        due_date=due_date,
        priority=task_data.priority.value,
        owner_id=current_user.id
    )
    
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    
    return db_task

@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Получение конкретной задачи
    
    Args:
        task_id: ID задачи
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        Task: Задача
        
    Raises:
        HTTPException: Если задача не найдена или не принадлежит пользователю
    """
    result = await db.execute(
        select(Task).where(
            and_(Task.id == task_id, Task.owner_id == current_user.id)
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task

@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Task:
    """
    Обновление задачи
    
    Args:
        task_id: ID задачи
        task_update: Данные для обновления
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        Task: Обновленная задача
        
    Raises:
        HTTPException: Если задача не найдена или не принадлежит пользователю
    """
    result = await db.execute(
        select(Task).where(
            and_(Task.id == task_id, Task.owner_id == current_user.id)
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Обновление полей
    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "priority" and value is not None:
            setattr(task, field, value.value)
        else:
            setattr(task, field, value)
    
    task.updated_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(task)
    
    return task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> None:
    """
    Удаление задачи
    
    Args:
        task_id: ID задачи
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Raises:
        HTTPException: Если задача не найдена или не принадлежит пользователю
    """
    result = await db.execute(
        select(Task).where(
            and_(Task.id == task_id, Task.owner_id == current_user.id)
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    await db.delete(task)
    await db.commit()
