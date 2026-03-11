#!/bin/sh
# Wait for Postgres to be ready, then run migrations and seed (don't exit on failure)
echo "Waiting for database..."
sleep 5
alembic upgrade head || echo "Migrations failed, continuing..."
python -m scripts.seed_lenders || echo "Seed failed or already done, continuing..."
echo "Starting API..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
