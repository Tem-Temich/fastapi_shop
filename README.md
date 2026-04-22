# FastAPI Shop

Backend API интернет-магазина на FastAPI с JWT-аутентификацией, товарами и заказами.

## Стек

- Python 3.13 (локально через Poetry)
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL 16
- Docker / Docker Compose
- Pytest
- Flake8

## Возможности

- Регистрация и логин пользователя
- JWT-доступ к защищенным ручкам
- Создание и просмотр товаров
- Создание заказа с проверкой остатков
- Просмотр заказов текущего пользователя

## Структура API

Базовый префикс: `http://localhost:8000/api/v1`

### Auth

- `POST /auth/register` - регистрация
- `POST /auth/login` - получение JWT токена
- `GET /auth/me` - данные текущего пользователя (требует Bearer token)

### Products

- `POST /products/` - создать товар (требует Bearer token)
- `GET /products/` - список товаров
- `GET /products/{product_id}` - товар по ID

### Orders

- `POST /orders/` - создать заказ (требует Bearer token)
- `GET /orders/my` - мои заказы (требует Bearer token)

## Переменные окружения

Скопируй пример:

```bash
cp .env.example .env
```

Файл `.env.example` содержит:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`

## Быстрый запуск через Docker Compose

```bash
docker compose up -d --build
```

Проверка:

- API: `http://localhost:8000`
- Health-check: `http://localhost:8000/health`
- Swagger UI: `http://localhost:8000/docs`

Остановка:

```bash
docker compose down
```

## Локальный запуск (без Docker)

```bash
poetry install --no-root
poetry run uvicorn app.main:app --reload
```

## Тесты и линт

Запуск тестов:

```bash
poetry run pytest -q
```

Проверка стиля:

```bash
poetry run flake8 .
```

## Пример сценария работы

1. Зарегистрировать пользователя: `POST /api/v1/auth/register`
2. Залогиниться: `POST /api/v1/auth/login`
3. Взять `access_token` и передавать в `Authorization: Bearer <token>`
4. Создать товар: `POST /api/v1/products/`
5. Создать заказ: `POST /api/v1/orders/`

## Примечания

- В контейнере приложение запускается командой `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- Для корректной работы нужен доступный PostgreSQL (через `docker compose` или внешний инстанс).