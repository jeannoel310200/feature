# FastAPI Modular Monolith Template

Backend FastAPI structure en monolithe modulaire avec :

- **FastAPI** + SQLAlchemy 2 async (PostgreSQL/asyncpg, SQLite pour les tests)
- **Auth JWT** : access token + refresh token avec rotation de session
- **Alembic** pour les migrations

## Structure

```
app/
  core/       # config, email, security
  db/         # base, session
  modules/
    register/ # register,validate code
    users/    # CRUD utilisateurs
  shared/
    dependencies/
    models/base.py         # UUIDTimestampMixin
alembic/      # migrations
tests/        # conftest + tests par module
```

## Demarrage rapide

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

cp .env.example .env
# Editer .env : renseigner JWT_SECRET_KEY et DATABASE_URL

# Dev sans migration (tables auto-crees)
AUTO_CREATE_TABLES=true uvicorn app.main:app --reload

# Avec migrations
alembic upgrade head
uvicorn app.main:app --reload
```

## Docker

```bash
cp .env.example .env
docker compose up --build
```

## Tests

```bash
.venv/bin/python -m pytest -q
```

## Ajouter un module

1. Creer `app/modules/<module>/{__init__,model,schema,repository,service,router}.py`
