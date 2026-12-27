#!/usr/bin/env bash
# Runs the whole project (website + tools API) in Docker, on your Mac or on a VPS.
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

compose() {
  local files=(-f docker-compose.yml)
  [ -z "$(setting DOMAIN)" ] || files+=(-f docker-compose.prod.yml)
  "${DOCKER[@]}" compose "${files[@]}" "$@"
}

ensure_env() {
  [ -f .env ] && return
  cp .env.example .env
  chmod 600 .env
  say "Created .env. Add your Resend key and email there so the contact form can send."
  # On a server, ask for the domain once
  if [ "$(uname)" != "Darwin" ] && [ -t 0 ]; then
    local domain
    read -r -p "Your domain, e.g. raksmey.dev (empty = no HTTPS): " domain
    domain="${domain#http*://}"
    domain="${domain%%/*}"
    [ -z "$domain" ] || echo "DOMAIN=$domain" >>.env
  fi
}

up() {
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

case "${1:-help}" in
  start) ensure_docker install; ensure_env; up ;;
  update) ensure_docker; say "Getting the newest code…"; git pull --ff-only; up ;;
  stop) ensure_docker; compose down ;;
  restart) ensure_docker; compose restart ;;
  status) ensure_docker; compose ps ;;
  logs) ensure_docker; shift; compose logs -f --tail 100 "$@" ;;
  clean) ensure_docker; "${DOCKER[@]}" image prune -f ;; # only old, unused image layers
  *)
    cat <<'HELP'
./server.sh start     Start everything (also use it after changing code or .env)
./server.sh update    Get the newest code from GitHub, rebuild, restart
./server.sh status    Show what's running
./server.sh logs      Show logs (add "frontend" or "backend-tool-api" for one part)
./server.sh restart   Restart
./server.sh stop      Stop everything
./server.sh clean     Free disk space by removing old image layers
HELP
    ;;
esac
