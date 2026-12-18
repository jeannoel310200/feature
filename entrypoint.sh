#!/bin/bash

set -e

echo "Runnig migration alembic ..."
alembic upgrade head

echo "Starting server"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload