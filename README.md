# 1010

1010 is a production-style FastAPI backend for URL shortening and click analytics. It provides JWT authentication, per-user link management, public redirects, Redis-backed redirect caching, rate limiting, analytics summaries, activity logs, Docker support, Alembic migrations, and CI checks.

## Features

- Register, log in, and fetch the current user with JWT access tokens
- Create short URLs with generated codes or custom aliases
- List, search, filter, sort, update, and delete links
- Public redirect endpoint with click tracking
- Expired and disabled link handling
- Analytics summary, click list, daily timeseries, and dashboard summary
- Activity feed for link lifecycle events
- Redis caching for short-code lookup and redirect rate limiting
- PostgreSQL schema managed with Alembic
- Pytest coverage for auth, links, redirects, analytics, dashboard, and permissions

## Tech Stack

Python 3.12, FastAPI, SQLAlchemy 2.0 async ORM, Alembic, PostgreSQL, Redis, Pydantic v2, PyJWT, Passlib bcrypt, Pytest, httpx, Ruff, Black, mypy, Docker, and GitHub Actions.

## Architecture

Requests enter thin routers in `app/api/routes`, which delegate business rules to `app/services`. Services coordinate repositories in `app/repositories`, models in `app/models`, and shared helpers in `app/core` and `app/utils`.

## Database Schema

- `users`: account identity and password hash
- `links`: short URL records, owner, status, expiration, and click totals
- `clicks`: redirect analytics including hashed IP, user agent, referrer, country, device, browser, and OS
- `activity_logs`: user-visible link lifecycle events

## API Overview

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

## Auth Flow

Clients register with an email and password. Passwords are hashed with bcrypt. Login returns a bearer token, which must be sent as `Authorization: Bearer <token>` for private endpoints. Repository and service checks ensure users can only access their own links and analytics.

## Analytics

Every successful redirect creates a click row and increments `links.total_clicks`. The summary endpoint reports total clicks, unique hashed IPs, recent time windows, top referrers, countries, devices, and browsers. The timeseries endpoint groups clicks by day.

## Rate Limiting

Redirects use Redis `INCR` and `EXPIRE` keys per client IP. The default limit is controlled by `RATE_LIMIT_REQUESTS` and `RATE_LIMIT_WINDOW_SECONDS`.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
make dev
```

Swagger docs are available at `http://localhost:8000/docs`.

## Docker Setup

```bash
cp .env.example .env
docker compose up --build
```

The Compose stack starts the API, PostgreSQL, and Redis. Migrations run automatically before Uvicorn starts.

## Migrations

```bash
make migrate
make revision m="describe change"
```

## Tests and Quality

```bash
pytest
make lint
make format
make typecheck
```

## Example Requests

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

## Screenshots

- Swagger docs: `docs/screenshots/swagger.png`
- Dashboard response: `docs/screenshots/dashboard.png`
- Analytics response: `docs/screenshots/analytics.png`

## What I Learned

This project demonstrates how to keep FastAPI route handlers small while preserving testable service and repository boundaries, and how redirect analytics can be tracked without mixing public redirect behavior with private reporting concerns.

## Future Improvements

- GeoIP enrichment for country detection
- Refresh tokens and token revocation
- Background event ingestion for very high redirect volume
- Per-user rate limit tiers
- Exportable analytics reports
