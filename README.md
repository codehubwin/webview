# AI Resume Builder — Backend API

Production-oriented Flask API for the AI Resume Builder. Provides authentication,
resume data models/storage, a versioned REST API, and a provider-agnostic AI
abstraction layer (no AI generation implemented yet).

## Tech stack
- Flask 3 (application-factory pattern)
- Flask-SQLAlchemy 2.0 + Flask-Migrate (Alembic)
- Flask-JWT-Extended (JWT auth)
- flask-smorest + marshmallow (validation + auto OpenAPI/Swagger)
- Flask-CORS
- SQLite for local dev, PostgreSQL for production

## Project structure
```
app/
  __init__.py        # create_app() application factory
  config.py          # env-driven config (dev/testing/production)
  extensions.py      # db, migrate, jwt, cors, api singletons
  models/            # SQLAlchemy models (User, Resume, ResumeSection, ResumeTemplate, UsageRecord)
  schemas/           # marshmallow request/response schemas
  api/
    __init__.py      # version registration
    v1/              # /api/v1 blueprints (health, auth, resumes)
  services/
    ai/              # provider-agnostic AI abstraction (base, registry, providers/mock)
migrations/          # Alembic migration scripts
docs/API.md          # API reference (auth flow, versioning, migration strategy)
tests/               # pytest suite
wsgi.py              # gunicorn entry: `gunicorn wsgi:app`
```

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit secrets
export FLASK_APP=wsgi.py FLASK_ENV=development
flask db upgrade              # apply migrations
flask run
```

API docs: http://localhost:5000/docs

## Tests
```bash
pytest
```

## Environment variables
See `.env.example`. Secrets (`SECRET_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`,
`AI_API_KEY`) are read from the environment and must never be committed.

## Production
- Set `FLASK_ENV=production` and a strong `SECRET_KEY` / `JWT_SECRET_KEY` (the app
  refuses to boot in production with the insecure default).
- Point `DATABASE_URL` at PostgreSQL.
- Run `flask db upgrade` on deploy, then serve with `gunicorn wsgi:app`.
