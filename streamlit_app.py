import streamlit as st
import requests
import json
from datetime import datetime

# Настройка страницы
st.set_page_config(
    page_title="Task Tracker API",
    page_icon="📋",
    layout="wide"
)

# Заголовок
st.title("📋 Task Tracker API")
st.markdown("Простое веб-приложение для тестирования Task Tracker API")

# Боковая панель для настроек
st.sidebar.header("⚙️ Настройки")
api_url = st.sidebar.text_input(
    "API URL", 
    value="http://127.0.0.1:8000",
    help="Базовый URL для API"
)

# Основные вкладки
tab1, tab2, tab3, tab4 = st.tabs(["🔐 Аутентификация", "👤 Профиль", "📝 Задачи", "📊 Статистика"])

# Инициализация session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user_info' not in st.session_state:
    st.session_state.user_info = None

# Функция для API запросов
def make_api_request(method, endpoint, data=None, headers=None):
    """Выполняет API запрос"""
    try:
        url = f"{api_url}{endpoint}"
        st.write(f"🔗 Запрос к: {url}")  # Отладочная информация
        
        if method == "GET":
            response = requests.get(url, headers=headers, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers, timeout=10)
        
        st.write(f"📊 Статус ответа: {response.status_code}")  # Отладочная информация
        return response
    except requests.exceptions.ConnectionError:
        st.error("❌ Не удается подключиться к API. Убедитесь, что сервер запущен.")
        return None
    except requests.exceptions.Timeout:
        st.error("❌ Таймаут запроса. Сервер не отвечает.")
        return None
    except Exception as e:
        st.error(f"❌ Ошибка: {e}")
        return None

# Вкладка Аутентификация
with tab1:
    st.header("🔐 Аутентификация")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📝 Регистрация")
        with st.form("register_form"):
            reg_email = st.text_input("Email", placeholder="user@example.com")
            reg_password = st.text_input("Пароль", type="password", placeholder="password123")
            reg_submit = st.form_submit_button("Зарегистрироваться")
            
            if reg_submit:
                if reg_email and reg_password:
                    response = make_api_request("POST", "/auth/register", {
                        "email": reg_email,
                        "password": reg_password
                    })
                    
                    if response and response.status_code == 201:
                        st.success("✅ Регистрация успешна!")
                        st.json(response.json())
                    elif response:
                        st.error(f"❌ Ошибка регистрации: {response.status_code}")
                        st.json(response.json())
                else:
                    st.warning("⚠️ Заполните все поля")
    
    with col2:
        st.subheader("🔑 Вход в систему")
        with st.form("login_form"):
            login_email = st.text_input("Email", key="login_email", placeholder="user@example.com")
            login_password = st.text_input("Пароль", type="password", key="login_password", placeholder="password123")
            login_submit = st.form_submit_button("Войти")
            
            if login_submit:
                if login_email and login_password:
                    response = make_api_request("POST", "/auth/login", {
                        "email": login_email,
                        "password": login_password
                    })
                    
                    if response and response.status_code == 200:
                        token_data = response.json()
                        st.session_state.token = token_data["access_token"]
                        st.success("✅ Вход успешен!")
                        st.json(token_data)
                    elif response:
                        st.error(f"❌ Ошибка входа: {response.status_code}")
                        st.json(response.json())
                else:
                    st.warning("⚠️ Заполните все поля")
    
    # Кнопка выхода
    if st.session_state.token:
        if st.button("🚪 Выйти"):
            headers = {"Authorization": f"Bearer {st.session_state.token}"}
            response = make_api_request("POST", "/auth/logout", headers=headers)
            
            if response and response.status_code == 200:
                st.session_state.token = None
                st.session_state.user_info = None
                st.success("✅ Выход выполнен!")
                st.rerun()
            else:
                st.error("❌ Ошибка при выходе")

# Вкладка Профиль
with tab2:
    st.header("👤 Профиль пользователя")
    
    if st.session_state.token:
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        
        if st.button("🔄 Обновить информацию"):
            response = make_api_request("GET", "/auth/me", headers=headers)
            
            if response and response.status_code == 200:
                user_info = response.json()
                st.session_state.user_info = user_info
                st.success("✅ Информация обновлена!")
            elif response:
                st.error(f"❌ Ошибка получения данных: {response.status_code}")
        
        if st.session_state.user_info:
            user = st.session_state.user_info
            st.subheader("📋 Информация о пользователе")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("ID", user["id"])
                st.metric("Email", user["email"])
            with col2:
                st.metric("Статус", "Активен" if user["is_active"] else "Неактивен")
                st.metric("Дата регистрации", user["created_at"][:10])
            
            st.subheader("📄 Полные данные")
            st.json(user)
    else:
        st.warning("⚠️ Сначала войдите в систему")

# Вкладка Задачи
with tab3:
    st.header("📝 Управление задачами")
    
    if st.session_state.token:
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        
        # Создание задачи
        st.subheader("➕ Создать задачу")
        with st.form("create_task_form"):
            task_title = st.text_input("Название задачи", placeholder="Завершить проект")
            task_description = st.text_area("Описание", placeholder="Доделать документацию")
            task_priority = st.selectbox("Приоритет", ["low", "medium", "high"], index=1)
            task_due_date = st.date_input("Дата выполнения (необязательно)")
            task_due_time = st.time_input("Время выполнения (необязательно)")
            
            create_submit = st.form_submit_button("Создать задачу")
            
            if create_submit and task_title:
                task_data = {
                    "title": task_title,
                    "description": task_description,
                    "priority": task_priority
                }
                
                # Если указана дата, добавляем её
                if task_due_date:
                    due_datetime = datetime.combine(task_due_date, task_due_time)
                    task_data["due_date"] = due_datetime.isoformat()
                
                response = make_api_request("POST", "/tasks/", task_data, headers)
                
                if response and response.status_code == 201:
                    st.success("✅ Задача создана!")
                    st.json(response.json())
                elif response:
                    st.error(f"❌ Ошибка создания задачи: {response.status_code}")
                    st.json(response.json())
            elif create_submit:
                st.warning("⚠️ Введите название задачи")
        
        # Получение задач
        st.subheader("📋 Мои задачи")
        if st.button("🔄 Обновить список задач"):
            response = make_api_request("GET", "/tasks/", headers=headers)
            
            if response and response.status_code == 200:
                tasks = response.json()
                if tasks:
                    st.success(f"✅ Найдено задач: {len(tasks)}")
                    
                    for i, task in enumerate(tasks):
                        with st.expander(f"📝 {task['title']}"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.write(f"**Описание:** {task.get('description', 'Нет описания')}")
                                st.write(f"**Приоритет:** {task['priority']}")
                            with col2:
                                st.write(f"**Дата выполнения:** {task['due_date']}")
                                st.write(f"**Статус:** {'✅ Выполнена' if task['is_completed'] else '⏳ В процессе'}")
                else:
                    st.info("📝 У вас пока нет задач")
            elif response:
                st.error(f"❌ Ошибка получения задач: {response.status_code}")
    else:
        st.warning("⚠️ Сначала войдите в систему")

# Вкладка Статистика
with tab4:
    st.header("📊 Статистика API")
    
    # Информация о API
    st.subheader("ℹ️ Информация о API")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("API URL", api_url)
    with col2:
        st.metric("Статус подключения", "🟢 Активно" if st.session_state.token else "🔴 Не подключено")
    with col3:
        st.metric("Пользователь", "В системе" if st.session_state.token else "Не авторизован")
    
    # Тест подключения
    st.subheader("🔧 Тест подключения")
    if st.button("🧪 Проверить API"):
        st.write("🔍 Проверяем подключение к API...")
        response = make_api_request("GET", "/docs")
        if response:
            st.success("✅ API доступен!")
            st.write(f"Статус: {response.status_code}")
        else:
            st.error("❌ API недоступен")
    
    # Тест простого запроса
    if st.button("🧪 Тест простого запроса"):
        st.write("🔍 Тестируем простой запрос...")
        response = make_api_request("GET", "/")
        if response:
            st.success("✅ Простой запрос работает!")
            st.write(f"Статус: {response.status_code}")
        else:
            st.error("❌ Простой запрос не работает")
    
    # Доступные endpoints
    st.subheader("📚 Доступные endpoints")
    endpoints = [
        "POST /auth/register - Регистрация",
        "POST /auth/login - Вход в систему", 
        "GET /auth/me - Информация о пользователе",
        "POST /auth/logout - Выход из системы",
        "GET /tasks/ - Получить все задачи",
        "POST /tasks/ - Создать задачу",
        "GET /calendar/today - Задачи на сегодня"
    ]
    
    for endpoint in endpoints:
        st.write(f"• {endpoint}")

# Футер
st.markdown("---")
st.markdown("**Task Tracker API** - Простое веб-приложение для управления задачами")
st.markdown("Создано с помощью [Streamlit](https://streamlit.io/)")
