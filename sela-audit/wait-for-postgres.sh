#!/bin/bash
set -e

POSTGRES_HOST="postgres"
POSTGRES_USER="auditoria_user"
POSTGRES_PASSWORD="auditoria_pass"
POSTGRES_DB="auditoria_db"

echo "Waiting for PostgreSQL availability at ${POSTGRES_HOST}:5432..."

export PGPASSWORD="${POSTGRES_PASSWORD}"

for i in {1..30}; do
  if psql -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -c '\q' >/dev/null 2>&1; then
    echo "PostgreSQL became available after ${i} attempt(s)."
    break
  fi

  echo "Attempt ${i}/30: PostgreSQL not yet available."
  sleep 2

  if [ "$i" -eq 30 ]; then
    echo "PostgreSQL connection timeout."
    exit 1
  fi
done

echo "Starting SeLA Audit Service..."

exec uvicorn app:app --host 0.0.0.0 --port 8002