#!/usr/bin/env bash
# Runs the whole project (website, Laravel, Python, database) in Docker, on your Mac or on a VPS.
# Run `./server.sh start` once: it restarts by itself after a crash or a reboot.
set -euo pipefail
cd "$(dirname "$0")"

say() { printf '\n\033[1m%s\033[0m\n' "$*"; }
fail() { printf '\n\033[31m%s\033[0m\n' "$*" >&2; exit 1; }

# Reads one value from .env
setting() {
  [ -f .env ] || return 0
  sed -n "s/^$1=//p" .env | tail -1 | tr -d "\"'\r"
}

# Writes one value to .env, replacing the old one
save_setting() {
  local temp
  temp="$(mktemp)"
  grep -v "^$1=" .env >"$temp" || true
  printf '%s=%s\n' "$1" "$2" >>"$temp"
  cat "$temp" >.env
  rm -f "$temp"
  chmod 600 .env
}

DOCKER=(docker)

install_docker_linux() {
  local sudo=""
  [ "$(id -u)" -eq 0 ] || sudo="sudo"
  if ! command -v docker >/dev/null; then
    say "Installing Docker (official script from get.docker.com)…"
    curl -fsSL https://get.docker.com | $sudo sh
  fi
  # Start Docker now and after every reboot
  if command -v systemctl >/dev/null; then $sudo systemctl enable --now docker >/dev/null 2>&1 || true; fi
}

ensure_docker() {
  if [ "$(uname)" = "Darwin" ]; then
    command -v docker >/dev/null || fail "Install Docker Desktop first: https://www.docker.com/products/docker-desktop"
    if ! docker info >/dev/null 2>&1; then
      say "Opening Docker Desktop…"
      open -a Docker
      for _ in $(seq 60); do docker info >/dev/null 2>&1 && return; sleep 2; done
      fail "Docker did not start. Open Docker Desktop, then try again."
    fi
  else
    [ "${1:-}" = "install" ] && install_docker_linux
    command -v docker >/dev/null || fail "Docker is not installed. Run: ./server.sh start"
    docker info >/dev/null 2>&1 || DOCKER=(sudo docker)
    "${DOCKER[@]}" info >/dev/null 2>&1 || fail "Docker is not running."
  fi
}

# On your own Mac, the dashboard account can be created in the browser. Never on a public server.
export ALLOW_SETUP=false
[ "$(uname)" != "Darwin" ] || ALLOW_SETUP=true

compose() {
  local files=(-f docker-compose.yml)
  if [ -n "$(setting DOMAIN)" ]; then
    if [ "$(setting WEB_SERVER)" = "nginx" ]; then files+=(-f docker-compose.nginx.yml); else files+=(-f docker-compose.prod.yml); fi
  fi
  # Trade Learn's paper-trading bot only runs once it is set up
  [ -z "$(setting LEARN_TELEGRAM_TOKEN)" ] || files+=(--profile learn)
  "${DOCKER[@]}" compose "${files[@]}" "$@"
}

ensure_env() {
  [ -f .env ] && return
  cp .env.example .env
  chmod 600 .env
  say "Created .env. Add your Resend key and email there so the contact form can send."
  # A new server gets its own database password (it can't be changed here after the first start)
  [ "$(uname)" = "Darwin" ] || save_setting POSTGRES_PASSWORD "$(openssl rand -hex 24)"
  # On a server, ask for the domain once
  if [ "$(uname)" != "Darwin" ] && [ -t 0 ]; then
    local domain
    read -r -p "Your domain, e.g. raksmey.tech (empty = no HTTPS): " domain
    domain="${domain#http*://}"
    domain="${domain%%/*}"
    [ -z "$domain" ] || echo "DOMAIN=$domain" >>.env
  fi
}

# A server that already runs Nginx keeps it: Nginx does the domain and HTTPS, Caddy stays behind it.
detect_nginx() {
  if [ -z "$(setting DOMAIN)" ] || [ -n "$(setting WEB_SERVER)" ]; then return 0; fi
  if command -v systemctl >/dev/null && systemctl is-active --quiet nginx; then
    save_setting WEB_SERVER nginx
    say "Nginx is running on this server, so it stays in front. Set it up once: see docs/setup.md, \"If the VPS already uses Nginx\"."
  fi
}

# Laravel signs the login cookie with this key. Made once, then kept.
ensure_app_key() {
  [ -n "$(setting APP_KEY)" ] || save_setting APP_KEY "base64:$(openssl rand -base64 32)"
}

# Locks the Telegram bots' tokens and chat IDs in the database. Made once, then kept.
ensure_bot_key() {
  [ -n "$(setting BOT_KEY)" ] || save_setting BOT_KEY "$(openssl rand -hex 32)"
}

# The commit in the website's footer. A + means: with changes that are not committed.
set_commit() {
  SITE_COMMIT="$(git rev-parse --short=7 HEAD 2>/dev/null || true)"
  if [ -n "$SITE_COMMIT" ] && [ -n "$(git status --porcelain 2>/dev/null)" ]; then SITE_COMMIT+="+"; fi
  export SITE_COMMIT
}

up() {
  set_commit
  ensure_app_key
  ensure_bot_key
  detect_nginx
  say "Building and starting (the first time takes a few minutes)…"
  if ! compose up -d --build --remove-orphans --wait; then
    fail "Something did not start. See why with: ./server.sh logs"
  fi
  local domain
  domain="$(setting DOMAIN)"
  if [ -n "$domain" ]; then
    say "Running: https://$domain (API: https://api.$domain)"
    echo "First time? Point $domain, www.$domain and api.$domain to this server's IP in your DNS."
  else
    say "Running: http://localhost:3000 (API: http://localhost:8000)"
  fi
  if [ -z "$(setting RESEND_API_KEY)" ] || [ -z "$(setting CONTACT_TO_EMAIL)" ]; then
    echo "Contact form is off: fill RESEND_API_KEY and CONTACT_TO_EMAIL in .env, then run ./server.sh start again."
  fi
}

# Without a commit: the newest code. GitHub Actions gives the exact commit it has tested.
get_code() {
  if [ -z "$1" ]; then
    say "Getting the newest code…"
    git pull --ff-only
    return
  fi
  [[ "$1" =~ ^[0-9a-f]{40}$ ]] || fail "Not a commit: use the full 40-character id."
  say "Getting commit ${1:0:7}…"
  git fetch origin main
  git merge-base --is-ancestor "$1" origin/main || fail "This commit is not on main."
  git merge --ff-only "$1"
}

case "${1:-help}" in
  start) ensure_docker install; ensure_env; up ;;
  update) ensure_docker; get_code "${2:-}"; up ;;
  login) ensure_docker install; ensure_env; up; compose exec laravel php artisan admin:login ;;
  stop) ensure_docker; compose down ;;
  restart) ensure_docker; compose restart ;;
  status) ensure_docker; compose ps ;;
  logs) ensure_docker; shift; compose logs -f --tail 100 "$@" ;;
  clean) ensure_docker; "${DOCKER[@]}" image prune -f ;; # only old, unused image layers
  *)
    cat <<'HELP'
./server.sh start     Start everything (also use it after changing code or .env)
./server.sh update    Get the newest code from GitHub, rebuild, restart
./server.sh login     Set or change your dashboard login (/admin)
./server.sh status    Show what's running
./server.sh logs      Show logs (add "frontend", "laravel", "backend-tool-api" or "chart-worker" for one part)
./server.sh restart   Restart
./server.sh stop      Stop everything
./server.sh clean     Free disk space by removing old image layers
HELP
    ;;
esac
