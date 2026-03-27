#!/usr/bin/env bash


if [ -z "$1" ]; then
  COMMITS="origin/main"
else
  COMMITS=("$@")
fi

changed_migrations=$(git diff --name-only --diff-filter=MDR "${COMMITS[@]}" -- ../server/db/)

if [ -n "$changed_migrations" ]; then
  echo "❌ ERROR: The following Flyway migration files were modified:"
  echo "$changed_migrations"
  echo "Migration files must not be changed or deleted after commiting them."
  exit 1
fi

echo "✅ No modified migration files detected."
