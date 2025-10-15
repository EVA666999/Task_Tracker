from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List
from datetime import datetime, date, timedelta
from collections import defaultdict

from app.database import get_db
from app.models import User, Task
from app.schemas import CalendarDay, CalendarResponse, TaskResponse
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=CalendarResponse)
async def get_calendar_tasks(
    start_date: date = Query(..., description="Начальная дата периода"),
    end_date: date = Query(..., description="Конечная дата периода"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> CalendarResponse:
    """
    Получение задач для календаря за указанный период
    
    Args:
        start_date: Начальная дата периода
        end_date: Конечная дата периода
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        CalendarResponse: Задачи сгруппированные по дням
    """
    # Преобразование дат в datetime для сравнения
    start_datetime = datetime.combine(start_date, datetime.min.time())
    end_datetime = datetime.combine(end_date, datetime.max.time())
    
    # Получение задач за период
    result = await db.execute(
        select(Task).where(
            and_(
                Task.owner_id == current_user.id,
                Task.due_date >= start_datetime,
                Task.due_date <= end_datetime
            )
        ).order_by(Task.due_date)
    )
    tasks = result.scalars().all()
    
    # Группировка задач по дням
    tasks_by_date = defaultdict(list)
    for task in tasks:
        task_date = task.due_date.date()
        tasks_by_date[task_date].append(task)
    
    # Создание списка дней календаря
    calendar_days = []
    current_date = start_date
    
    while current_date <= end_date:
        day_tasks = tasks_by_date.get(current_date, [])
        calendar_day = CalendarDay(
            date=datetime.combine(current_date, datetime.min.time()),
            tasks=day_tasks
        )
        calendar_days.append(calendar_day)
        current_date += timedelta(days=1)
    
    return CalendarResponse(days=calendar_days)

@router.get("/today", response_model=List[TaskResponse])
async def get_today_tasks(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[Task]:
    """
    Получение задач на сегодня
    
    Args:
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        List[Task]: Задачи на сегодня
    """
    today = date.today()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    result = await db.execute(
        select(Task).where(
            and_(
                Task.owner_id == current_user.id,
                Task.due_date >= start_of_day,
                Task.due_date <= end_of_day
            )
        ).order_by(Task.due_date)
    )
    tasks = result.scalars().all()
    
    return tasks

@router.get("/upcoming", response_model=List[TaskResponse])
async def get_upcoming_tasks(
    days: int = Query(7, description="Количество дней вперед"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> List[Task]:
    """
    Получение предстоящих задач
    
    Args:
        days: Количество дней вперед
        current_user: Текущий пользователь
        db: Сессия базы данных
        
    Returns:
        List[Task]: Предстоящие задачи
    """
    now = datetime.utcnow()
    future_date = now + timedelta(days=days)
    
    result = await db.execute(
        select(Task).where(
            and_(
                Task.owner_id == current_user.id,
                Task.due_date >= now,
                Task.due_date <= future_date,
                Task.is_completed == False
            )
        ).order_by(Task.due_date)
    )
    tasks = result.scalars().all()
    
    return tasks
