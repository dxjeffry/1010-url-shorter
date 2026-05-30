# 1010

1010 - это production-style backend на FastAPI для сокращения ссылок и аналитики переходов. Проект включает JWT-аутентификацию, управление ссылками по пользователям, публичные редиректы, кеширование редиректов через Redis, rate limiting, сводки аналитики, журнал активности, Docker, миграции Alembic и CI-проверки.

## Возможности

- Регистрация, вход и получение текущего пользователя через JWT access tokens
- Создание коротких ссылок с автоматически сгенерированными кодами или custom alias
- Просмотр, поиск, фильтрация, сортировка, обновление и удаление ссылок
- Публичный endpoint редиректа с трекингом кликов
- Обработка истекших и отключенных ссылок
- Сводка аналитики, список кликов, дневной timeseries и dashboard summary
- Лента активности для событий жизненного цикла ссылок
- Redis-кеширование поиска по short code и rate limiting редиректов
- PostgreSQL-схема под управлением Alembic
- Pytest-покрытие для auth, links, redirects, analytics, dashboard и permissions

## Технологический стек

Python 3.12, FastAPI, SQLAlchemy 2.0 async ORM, Alembic, PostgreSQL, Redis, Pydantic v2, PyJWT, Passlib bcrypt, Pytest, httpx, Ruff, Black, mypy, Docker и GitHub Actions.

## Архитектура

Запросы попадают в тонкие routers в `app/api/routes`, которые передают бизнес-логику в `app/services`. Сервисы координируют repositories из `app/repositories`, models из `app/models` и общие helpers из `app/core` и `app/utils`.

## Схема базы данных

- `users`: данные аккаунта и хеш пароля
- `links`: короткие ссылки, владелец, статус, срок действия и счетчики кликов
- `clicks`: аналитика редиректов, включая хеш IP, user agent, referrer, страну, устройство, браузер и ОС
- `activity_logs`: события жизненного цикла ссылок, видимые пользователю

## Обзор API

- `POST /auth/register`
- `POST /auth/login`
- `GET /users/me`
- `POST /links`
- `GET /links`
- `GET /links/{link_id}`
- `PATCH /links/{link_id}`
- `DELETE /links/{link_id}`
- `GET /r/{short_code}`
- `GET /links/{link_id}/analytics/summary`
- `GET /links/{link_id}/analytics/clicks`
- `GET /links/{link_id}/analytics/timeseries`
- `GET /dashboard/summary`
- `GET /activity`

## Поток аутентификации

Клиент регистрируется с email и паролем. Пароли хешируются через bcrypt. При входе API возвращает bearer token, который нужно передавать в приватные endpoints как `Authorization: Bearer <token>`. Проверки в repositories и services гарантируют, что пользователи могут работать только со своими ссылками и аналитикой.

## Аналитика

Каждый успешный редирект создает запись click и увеличивает `links.total_clicks`. Endpoint сводки возвращает общее число кликов, уникальные хешированные IP, недавние временные окна, топ referrers, стран, устройств и браузеров. Endpoint timeseries группирует клики по дням.

## Rate Limiting

Редиректы используют Redis-ключи `INCR` и `EXPIRE` для каждого client IP. Лимит по умолчанию задается переменными `RATE_LIMIT_REQUESTS` и `RATE_LIMIT_WINDOW_SECONDS`.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
make dev
```

Swagger-документация доступна по адресу `http://localhost:8000/docs`.

## Запуск через Docker

```bash
cp .env.example .env
docker compose up --build
```

Compose stack запускает API, PostgreSQL и Redis. Миграции выполняются автоматически перед стартом Uvicorn.

## Миграции

```bash
make migrate
make revision m="describe change"
```

## Тесты и качество кода

```bash
pytest
make lint
make format
make typecheck
```

## Примеры запросов

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"password123"}'
```

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"me@example.com","password":"password123"}' | python -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
```

```bash
curl -X POST http://localhost:8000/links \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"original_url":"https://example.com/article","custom_alias":"article"}'
```

```bash
curl -i http://localhost:8000/r/article
```

## Скриншоты

- Swagger docs: `docs/screenshots/swagger.png`
- Dashboard response: `docs/screenshots/dashboard.png`
- Analytics response: `docs/screenshots/analytics.png`

## Что я изучил

Проект показывает, как держать FastAPI route handlers компактными, сохраняя тестируемые границы между services и repositories, а также как собирать аналитику редиректов без смешивания публичного поведения редиректа с приватной отчетностью.

## Возможные улучшения

- GeoIP-обогащение для определения страны
- Refresh tokens и отзыв токенов
- Фоновая обработка событий для очень высокой нагрузки на редиректы
- Уровни rate limit для разных пользователей
- Экспортируемые отчеты аналитики
Но мне их делать лень, по этому кому надо - дорабатывайте
