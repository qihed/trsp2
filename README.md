# Контрольная работа №2 — FastAPI

Готовое FastAPI-приложение по заданиям **3.1–3.2** и **5.1–5.5**.

## Что реализовано

### Задание 3.1
- `POST /create_user`
- модель `UserCreate`
- валидация:
  - `name` — обязательное поле
  - `email` — корректный email
  - `age` — необязательное положительное целое число
  - `is_subscribed` — необязательный `bool`

### Задание 3.2
- `GET /product/{product_id}` — получение товара по id
- `GET /products/search` — поиск товаров по `keyword`, `category`, `limit`

### Задания 5.1–5.3
- `POST /login` — логин через JSON или form-data
- cookie `session_token`
- подпись cookie через `itsdangerous`
- формат cookie: `<user_id>.<timestamp>.<signature>`
- `GET /user` и `GET /profile` — защищённые маршруты
- сессия действует 5 минут
- при активности между 3-й и 5-й минутой cookie продлевается ещё на 5 минут
- при подделке cookie возвращается `401 {"message": "Invalid session"}`
- при истечении срока — `401 {"message": "Session expired"}`

### Задания 5.4–5.5
- `GET /headers`
- `GET /info`
- модель `CommonHeaders` для переиспользования заголовков
- обработка обязательных заголовков:
  - `User-Agent`
  - `Accept-Language`
- валидация формата `Accept-Language`
- в `/info` добавляется HTTP-заголовок `X-Server-Time`

---

## Структура проекта

```text
fastapi_kr2_ready/
├── app/
│   ├── main.py
│   ├── models.py
│   └── session.py
├── requirements.txt
├── install_and_run.txt
└── README.md
```

---

## Установка и запуск

### 1. Создать виртуальное окружение

```bash
python -m venv .venv
```

### 2. Активировать окружение

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

### 3. Установить зависимости

```bash
pip install -r requirements.txt
```

### 4. Запустить приложение

```bash
uvicorn app.main:app --reload
```

После запуска документация будет доступна по адресам:
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

---

## Примеры запросов

### 1. Создание пользователя

```bash
curl -X POST "http://127.0.0.1:8000/create_user" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice",
    "email": "alice@example.com",
    "age": 30,
    "is_subscribed": true
  }'
```

### 2. Получение товара

```bash
curl "http://127.0.0.1:8000/product/123"
```

### 3. Поиск товаров

```bash
curl "http://127.0.0.1:8000/products/search?keyword=phone&category=Electronics&limit=5"
```

### 4. Логин через JSON

```bash
curl -i -X POST "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "user123", "password": "password123"}'
```

### 5. Логин через form-data

```bash
curl -i -X POST "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user123&password=password123"
```

### 6. Защищённый маршрут

```bash
curl -i "http://127.0.0.1:8000/user" \
  --cookie "session_token=ВАШ_ТОКЕН"
```

### 7. Заголовки

```bash
curl "http://127.0.0.1:8000/headers" \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9,es;q=0.8"
```

### 8. Info + X-Server-Time

```bash
curl -i "http://127.0.0.1:8000/info" \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9,es;q=0.8"
```

---

## Тестовые учётные данные

```text
username: user123
password: password123
```

Дополнительно:

```text
username: admin
password: admin123
```

---

## Важное замечание

Для контрольной работы используется **in-memory** хранилище сессий и профилей, чтобы решение запускалось сразу без базы данных. Для учебного задания этого достаточно.
