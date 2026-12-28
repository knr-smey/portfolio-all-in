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
  [ -z "$(setting DOMAIN)" ] || files+=(-f docker-compose.prod.yml)
  # The Telegram alerts only run once your bot is set up
  [ -z "$(setting TELEGRAM_TOKEN)" ] || files+=(--profile alerts)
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

# Asks for the dashboard username and password. Only a scrambled (hashed) password is stored.
set_login() {
  local user password again hash
  read -r -p "Username: " user
  [[ "$user" =~ ^[A-Za-z][A-Za-z0-9._@-]*$ ]] || fail "Use letters, numbers and . _ @ - only, starting with a letter."
  read -r -s -p "Password (12 characters or more, typing is hidden): " password; echo
  [ "${#password}" -ge 12 ] || fail "Too short: use 12 characters or more."
  read -r -s -p "Same password again: " again; echo
  [ "$password" = "$again" ] || fail "The two passwords are different. Nothing was changed."

  hash="$(printf '%s' "$password" | "${DOCKER[@]}" run --rm -i node:22-slim node -e '
    const { randomBytes, scryptSync } = require("node:crypto")
    const salt = randomBytes(16)
    const password = require("node:fs").readFileSync(0, "utf8")
    console.log(`scrypt:${salt.toString("hex")}:${scryptSync(password, salt, 64).toString("hex")}`)
  ')"
  [[ "$hash" == scrypt:* ]] || fail "Could not save the password. Nothing was changed."
  save_setting ADMIN_USER "$user"
  save_setting ADMIN_PASSWORD_HASH "$hash"
  [ -n "$(setting SESSION_SECRET)" ] || save_setting SESSION_SECRET "$(openssl rand -hex 32)"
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
  login) ensure_docker install; ensure_env; set_login; up ;;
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
./server.sh logs      Show logs (add "frontend", "backend-tool-api" or "chart-worker" for one part)
./server.sh restart   Restart
./server.sh stop      Stop everything
./server.sh clean     Free disk space by removing old image layers
HELP
    ;;
esac
