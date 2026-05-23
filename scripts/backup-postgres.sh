#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-backups}"
DATABASE_URL_VALUE="${DATABASE_URL:-}"
POSTGRES_CONTAINER_VALUE="${POSTGRES_CONTAINER:-}"

if [[ -z "$DATABASE_URL_VALUE" ]]; then
  echo "DATABASE_URL is required" >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
target="$BACKUP_DIR/pbl_apd_${timestamp}.dump"

if command -v pg_dump >/dev/null 2>&1; then
  pg_dump --format=custom --no-owner --no-acl --dbname="$DATABASE_URL_VALUE" --file="$target"
elif [[ -n "$POSTGRES_CONTAINER_VALUE" ]] && command -v docker >/dev/null 2>&1; then
  docker exec "$POSTGRES_CONTAINER_VALUE" pg_dump --format=custom --no-owner --no-acl --dbname="$DATABASE_URL_VALUE" > "$target"
else
  echo "pg_dump is required, or set POSTGRES_CONTAINER to use pg_dump inside a running Postgres container" >&2
  exit 1
fi
sha256sum "$target" > "$target.sha256"

echo "Backup written: $target"
