#!/usr/bin/env bash
set -euo pipefail

DATABASE_URL_VALUE="${DATABASE_URL:-}"
BACKUP_FILE="${1:-}"
POSTGRES_CONTAINER_VALUE="${POSTGRES_CONTAINER:-}"

if [[ -z "$DATABASE_URL_VALUE" ]]; then
  echo "DATABASE_URL is required" >&2
  exit 1
fi

if [[ -z "$BACKUP_FILE" || ! -f "$BACKUP_FILE" ]]; then
  echo "Usage: $0 <backup.dump>" >&2
  exit 1
fi

if [[ -f "$BACKUP_FILE.sha256" ]]; then
  sha256sum --check "$BACKUP_FILE.sha256"
fi

if command -v pg_restore >/dev/null 2>&1; then
  pg_restore --clean --if-exists --no-owner --no-acl --dbname="$DATABASE_URL_VALUE" "$BACKUP_FILE"
elif [[ -n "$POSTGRES_CONTAINER_VALUE" ]] && command -v docker >/dev/null 2>&1; then
  docker exec -i "$POSTGRES_CONTAINER_VALUE" pg_restore --clean --if-exists --no-owner --no-acl --dbname="$DATABASE_URL_VALUE" < "$BACKUP_FILE"
else
  echo "pg_restore is required, or set POSTGRES_CONTAINER to use pg_restore inside a running Postgres container" >&2
  exit 1
fi
echo "Restore completed: $BACKUP_FILE"
