#!/bin/sh
# Starts the API: update the database tables, cache the settings, then serve.
set -e
if [ -z "$APP_KEY" ]; then
  echo "APP_KEY is missing in .env. Start the project with ./server.sh start: it creates one." >&2
  exit 1
fi
php artisan migrate --force
php artisan optimize
exec frankenphp php-server --root public/ --listen :8000
