from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum

class PriorityEnum(str, Enum):
    """Приоритет задачи"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

# Схемы для пользователей
class UserBase(BaseModel):
    """Базовая схема пользователя"""
    email: EmailStr = Field(
        ..., 
        description="Email пользователя (валидный email адрес)",
        example="user@example.com"
    )

class UserCreate(UserBase):
    """Схема для создания пользователя"""
    password: str = Field(
        ..., 
        min_length=6, 
        description="Пароль пользователя (минимум 6 символов)",
        example="password123"
    )

class UserResponse(UserBase):
    """Схема ответа с данными пользователя"""
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Схемы для задач
class TaskBase(BaseModel):
    """Базовая схема задачи"""
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=200, 
        description="Название задачи (1-200 символов)",
        example="Завершить проект"
    )
    description: Optional[str] = Field(
        None, 
        description="Описание задачи (необязательно)",
        example="Доделать документацию и протестировать API"
    )
    due_date: Optional[datetime] = Field(
        None, 
        description="Дата и время выполнения задачи (ISO формат). Если не указано, устанавливается текущая дата",
        example="2024-01-15T10:00:00"
    )
    priority: PriorityEnum = Field(
        PriorityEnum.MEDIUM, 
        description="Приоритет задачи: low, medium, high",
        example="high"
    )

class TaskCreate(TaskBase):
    """Схема для создания задачи"""
    pass

class TaskUpdate(BaseModel):
    """Схема для обновления задачи"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    priority: Optional[PriorityEnum] = None
    is_completed: Optional[bool] = None

class TaskResponse(TaskBase):
    """Схема ответа с данными задачи"""
    id: int
    is_completed: bool
    created_at: datetime
    updated_at: datetime
    owner_id: int
    
    class Config:
        from_attributes = True

# Схемы для аутентификации
class Token(BaseModel):
    """Схема токена доступа"""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """Схема данных токена"""
    username: Optional[str] = None

class LoginRequest(BaseModel):
    """Схема для входа в систему"""
    email: str = Field(
        ..., 
        description="Email пользователя",
        example="user@example.com"
    )
    password: str = Field(
        ..., 
        description="Пароль пользователя",
        example="password123"
    )

# Схемы для календаря
class CalendarDay(BaseModel):
    """Схема дня календаря"""
    date: datetime
    tasks: List[TaskResponse]

class CalendarResponse(BaseModel):
    """Схема ответа календаря"""
    days: List[CalendarDay]
