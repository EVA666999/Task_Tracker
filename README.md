# 📋 Task Tracker API

Простой REST API для управления задачами с аутентификацией и календарем.

## 🚀 Быстрый старт

### 1. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 2. Настройка базы данных
Файл `.env` уже настроен для PostgreSQL:
```
POSTGRES_USER=postgres
POSTGRES_PASSWORD=Kohkau11999
POSTGRES_DB=tast_bd_1
DB_HOST=localhost
DB_PORT=5432
```

### 3. Запуск API сервера
```bash
python -m uvicorn main:app --reload
```
**API доступен:** http://127.0.0.1:8000

### 4. Запуск веб-приложения (опционально)
```bash
streamlit run streamlit_app.py
```
**Веб-интерфейс:** http://localhost:8501

## 📚 Документация API

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## 🔐 API Endpoints

### Аутентификация
- `POST /auth/register` - Регистрация (email, password)
- `POST /auth/login` - Вход в систему (email, password)
- `GET /auth/me` - Информация о пользователе
- `POST /auth/logout` - Выход из системы

### Задачи
- `GET /tasks/` - Получить все задачи
- `POST /tasks/` - Создать задачу (title, description, priority)
- `GET /calendar` - Задачи-период


## 🛠️ Технологии

- **FastAPI** - веб-фреймворк
- **PostgreSQL** - база данных
- **SQLAlchemy** - ORM
- **JWT** - аутентификация
- **Streamlit** - веб-интерфейс

## 📝 Особенности

- ✅ Автоматическая установка даты для задач
- ✅ Понятные сообщения об ошибках на русском
- ✅ Валидация данных через Pydantic
- ✅ Безопасное хеширование паролей
- ✅ Responsive веб-интерфейс
