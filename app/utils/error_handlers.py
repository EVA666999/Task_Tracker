from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from typing import Union

def create_validation_error_handler(app: FastAPI):
    """Создает обработчик ошибок валидации с понятными сообщениями"""
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Обработчик ошибок валидации с подробными сообщениями"""
        
        errors = []
        for error in exc.errors():
            field_path = " -> ".join(str(loc) for loc in error["loc"])
            field_name = error["loc"][-1] if error["loc"] else "поле"
            
            if error["type"] == "missing":
                if field_name == "email":
                    message = f"Поле 'email' обязательно для регистрации. Добавьте email адрес в запрос."
                elif field_name == "password":
                    message = f"Поле 'password' обязательно. Добавьте пароль в запрос."
                elif field_name == "title":
                    message = f"Поле 'title' обязательно для создания задачи. Добавьте название задачи в запрос."
                else:
                    message = f"Поле '{field_name}' обязательно. Добавьте это поле в запрос."
                    
            elif error["type"] == "value_error.email" or "email" in str(error.get("msg", "")):
                message = f"Некорректный email адрес. Проверьте формат email (например: user@example.com)."
                
            elif error["type"] == "string_too_short":
                if field_name == "username":
                    message = f"Имя пользователя слишком короткое. Минимум 3 символа."
                elif field_name == "password":
                    message = f"Пароль слишком короткий. Минимум 6 символов."
                elif field_name == "title":
                    message = f"Название задачи слишком короткое. Минимум 1 символ."
                else:
                    message = f"Поле '{field_name}' слишком короткое."
                    
            elif error["type"] == "string_too_long":
                if field_name == "username":
                    message = f"Имя пользователя слишком длинное. Максимум 50 символов."
                elif field_name == "title":
                    message = f"Название задачи слишком длинное. Максимум 200 символов."
                else:
                    message = f"Поле '{field_name}' слишком длинное."
                    
            elif error["type"] == "type_error.enum":
                if field_name == "priority":
                    message = f"Некорректный приоритет. Используйте: 'low', 'medium' или 'high'."
                else:
                    message = f"Некорректное значение для поля '{field_name}'."
                    
            elif error["type"] == "value_error.datetime":
                message = f"Некорректный формат даты. Используйте ISO формат: '2024-01-15T10:00:00'."
                
            else:
                message = f"Ошибка валидации поля '{field_name}': {error['msg']}"
            
            errors.append({
                "field": field_name,
                "message": message,
                "type": error["type"],
                "location": field_path
            })
        
        return JSONResponse(
            status_code=422,
            content={
                "error": "Ошибка валидации данных",
                "message": "Проверьте правильность заполнения полей",
                "details": errors,
                "help": {
                    "registration": "Для регистрации нужны поля: email, password",
                    "login": "Для входа нужны поля: email, password", 
                    "task_creation": "Для создания задачи нужно поле: title (due_date устанавливается автоматически)",
                    "date_format": "Используйте формат даты: 2024-01-15T10:00:00",
                    "priority_values": "Приоритет может быть: low, medium, high"
                }
            }
        )
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """Обработчик HTTP ошибок с понятными сообщениями"""
        
        if exc.status_code == 400:
            if "already registered" in str(exc.detail):
                message = "Пользователь с таким email уже зарегистрирован. Попробуйте другой email."
            else:
                message = "Некорректный запрос. Проверьте данные."
                
        elif exc.status_code == 401:
            if "credentials" in str(exc.detail):
                message = "Неверный email или пароль. Проверьте данные для входа."
            else:
                message = "Требуется авторизация. Получите токен через /auth/login."
                
        elif exc.status_code == 404:
            if "Task not found" in str(exc.detail):
                message = "Задача не найдена. Проверьте ID задачи или права доступа."
            else:
                message = "Ресурс не найден. Проверьте URL запроса."
                
        else:
            message = str(exc.detail)
        
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "Ошибка запроса",
                "message": message,
                "status_code": exc.status_code
            }
        )
