from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine
from app.routers import auth, tasks, calendar
from app.models import Base
from app.utils.error_handlers import create_validation_error_handler

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Создание таблиц при запуске
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Закрытие соединений при завершении
    await engine.dispose()

# Создание приложения FastAPI
app = FastAPI(
    title="Task Tracker API",
    description="Минимальный таск-трекер с календарём",
    version="1.0.0",
    lifespan=lifespan
)

# Подключение обработчиков ошибок
create_validation_error_handler(app)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(calendar.router, prefix="/calendar", tags=["calendar"])

@app.get("/")
async def root():
    """Корневой endpoint"""
    return {"message": "Task Tracker API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    """Проверка состояния API"""
    return {"status": "healthy"}
