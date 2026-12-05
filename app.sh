#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"
STATE_DIR="$ROOT_DIR/.memoranexus"
CONFIG_FILE="$ROOT_DIR/.env.memoranexus"
COMPOSE_FILE="$ROOT_DIR/docker/memoranexus-compose.yaml"

usage() {
  cat <<'EOF'
MemoraNexus — Enterprise Unified Memory Engine

Usage: ./app.sh {start|stop|restart|status|logs|help} [api|console|db]

On the first start, the script creates .env.memoranexus, installs dependencies,
builds the production console, and starts the API and console. It also starts an
isolated PostgreSQL/pgvector instance unless an external database is configured.
Stop preserves database data.
EOF
}

create_config() {
  [[ -e "$CONFIG_FILE" ]] && return
  local password project_suffix
  password="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
  project_suffix="$(python3 -c 'import hashlib,sys; print(hashlib.sha256(sys.argv[1].encode()).hexdigest()[:10])' "$ROOT_DIR")"
  # This file contains a database password and may later contain model API keys.
  (umask 077; cat >"$CONFIG_FILE" <<EOF
# Local MemoraNexus configuration. Run ./app.sh restart after making changes.
MEMORANEXUS_COMPOSE_PROJECT=memoranexus-$project_suffix
MEMORANEXUS_DB_USER=memoranexus
MEMORANEXUS_DB_NAME=memoranexus
MEMORANEXUS_DB_PASSWORD=$password
MEMORANEXUS_DB_PORT=55434
MEMORANEXUS_API_HOST=0.0.0.0
MEMORANEXUS_API_PORT=8888
MEMORANEXUS_CP_HOSTNAME=0.0.0.0
MEMORANEXUS_CONSOLE_PORT=9999
# Optional for the separate development server: proxy hostnames/IPs.
# MEMORANEXUS_ALLOWED_DEV_ORIGINS=console.example.com

# Without a language model, only text chunking is available.
# Configure a model to enable fact extraction and reflection.
MEMORANEXUS_API_LLM_PROVIDER=none
MEMORANEXUS_API_EMBEDDINGS_PROVIDER=onnx
MEMORANEXUS_API_RERANKER_PROVIDER=rrf
# The multilingual embedding model is downloaded on first use; a local path may be configured instead.
HF_ENDPOINT=https://hf-mirror.com
# MEMORANEXUS_API_LLM_PROVIDER=openai
# MEMORANEXUS_API_LLM_API_KEY=your-api-key
# MEMORANEXUS_API_LLM_MODEL=gpt-4o-mini
# MEMORANEXUS_API_DATABASE_URL=postgresql://user:password@host:5432/database
EOF
  )
  echo "Created local configuration: $CONFIG_FILE"
}

# Wildcard addresses are listen-only. Use a concrete local address for health
# checks and for the console's server-side connection to the API.
http_host_for_bind() {
  case "$1" in
    0.0.0.0) printf '%s' '127.0.0.1' ;;
    ::|'[::]') printf '%s' '[::1]' ;;
    \[*\]) printf '%s' "$1" ;;
    *:*) printf '[%s]' "$1" ;;
    *) printf '%s' "$1" ;;
  esac
}

# Next's locale rewrite treats a literal 127.0.0.1 as cross-origin. Bind the
# equivalent localhost name with IPv4 DNS ordering to avoid a redirect loop.
configure_console_bind() {
  CONSOLE_BIND_HOST="$MEMORANEXUS_CP_HOSTNAME"
  CONSOLE_NODE_OPTIONS="${NODE_OPTIONS:-}"
  case "$MEMORANEXUS_CP_HOSTNAME" in
    127.0.0.1)
      CONSOLE_BIND_HOST=localhost
      CONSOLE_NODE_OPTIONS="${CONSOLE_NODE_OPTIONS:+$CONSOLE_NODE_OPTIONS }--dns-result-order=ipv4first"
      ;;
    0.0.0.0|localhost) ;;
    *)
      echo 'The console currently supports 0.0.0.0, 127.0.0.1, or localhost as its bind address.' >&2
      return 1
      ;;
  esac
}

load_config() {
  [[ "${CONFIG_LOADED:-false}" == true ]] && return
  # shellcheck disable=SC1090
  set -a
  source "$CONFIG_FILE"
  set +a
  COMPOSE_PROJECT="${MEMORANEXUS_COMPOSE_PROJECT:-memoranexus}"
  MEMORANEXUS_DB_PORT="${MEMORANEXUS_DB_PORT:-55434}"
  MEMORANEXUS_API_HOST="${MEMORANEXUS_API_HOST:-0.0.0.0}"
  MEMORANEXUS_API_PORT="${MEMORANEXUS_API_PORT:-8888}"
  MEMORANEXUS_CP_HOSTNAME="${MEMORANEXUS_CP_HOSTNAME:-0.0.0.0}"
  MEMORANEXUS_CONSOLE_PORT="${MEMORANEXUS_CONSOLE_PORT:-9999}"
  CONSOLE_BASE_PATH="${NEXT_PUBLIC_BASE_PATH:-}"
  API_CONNECT_HOST="$(http_host_for_bind "$MEMORANEXUS_API_HOST")"
  CONSOLE_CONNECT_HOST="$(http_host_for_bind "$MEMORANEXUS_CP_HOSTNAME")"
  export MEMORANEXUS_DB_PORT MEMORANEXUS_API_HOST MEMORANEXUS_API_PORT MEMORANEXUS_CP_HOSTNAME MEMORANEXUS_CONSOLE_PORT

  if [[ -z "${MEMORANEXUS_API_DATABASE_URL:-}" ]]; then
    MANAGED_POSTGRES=true
    : "${MEMORANEXUS_DB_USER:?Set MEMORANEXUS_DB_USER}"
    : "${MEMORANEXUS_DB_NAME:?Set MEMORANEXUS_DB_NAME}"
    : "${MEMORANEXUS_DB_PASSWORD:?Set MEMORANEXUS_DB_PASSWORD}"
    # User-supplied credentials may contain URL delimiters such as @ or /.
    MEMORANEXUS_API_DATABASE_URL="$(python3 - <<'PYURL'
import os
from urllib.parse import quote

user = quote(os.environ["MEMORANEXUS_DB_USER"], safe="")
password = quote(os.environ["MEMORANEXUS_DB_PASSWORD"], safe="")
name = quote(os.environ["MEMORANEXUS_DB_NAME"], safe="")
print(f"postgresql://{user}:{password}@127.0.0.1:{os.environ['MEMORANEXUS_DB_PORT']}/{name}")
PYURL
)"
    export MEMORANEXUS_API_DATABASE_URL
  else
    MANAGED_POSTGRES=false
  fi
  export HF_HOME="${HF_HOME:-$STATE_DIR/huggingface}"
  CONFIG_LOADED=true
}

compose() {
  docker compose --project-name "$COMPOSE_PROJECT" --env-file "$CONFIG_FILE" -f "$COMPOSE_FILE" "$@"
}

check_compose_owner() {
  local ids id owner volume_name marker="$STATE_DIR/compose-owner"
  # A fixed Compose project name can otherwise make a second checkout stop or
  # reuse the first checkout's database. Check even stopped containers.
  ids="$(docker ps -aq --filter "label=com.docker.compose.project=$COMPOSE_PROJECT")" || {
    echo 'Could not check Docker project ownership. Check the Docker service.' >&2
    return 1
  }
  if [[ -n "$ids" ]]; then
    while IFS= read -r id; do
      [[ -n "$id" ]] || continue
      owner="$(docker inspect --format '{{ index .Config.Labels "com.docker.compose.project.working_dir" }}' "$id")" || return 1
      if [[ "$owner" != "$ROOT_DIR/docker" ]]; then
        echo "Database project $COMPOSE_PROJECT belongs to another workspace: $owner. Set a different MEMORANEXUS_COMPOSE_PROJECT." >&2
        return 1
      fi
    done <<< "$ids"
  else
    volume_name="${COMPOSE_PROJECT}_postgres_data"
    if docker volume inspect "$volume_name" >/dev/null 2>&1; then
      # After a container has been removed, only our local ownership marker
      # establishes that an existing volume belongs to this checkout.
      if [[ ! -f "$marker" ]] || [[ "$(<"$marker")" != "$COMPOSE_PROJECT:$ROOT_DIR" ]]; then
        echo "Database volume $volume_name already exists, but its ownership cannot be verified. Refusing to reuse it automatically." >&2
        return 1
      fi
    fi
  fi
}

remember_compose_owner() {
  mkdir -p "$STATE_DIR"
  (umask 077; printf '%s:%s' "$COMPOSE_PROJECT" "$ROOT_DIR" >"$STATE_DIR/compose-owner")
}

pid_is_ours() {
  local pid_file="$1" pid
  [[ -f "$pid_file" ]] || return 1
  read -r pid <"$pid_file"
  [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null || return 1
  # A recycled PID must never let stop kill a different application.
  tr '\0' '\n' 2>/dev/null <"/proc/$pid/environ" | grep -Fx "MEMORANEXUS_APP_ROOT=$ROOT_DIR" >/dev/null
}

console_is_production() {
  local pid
  pid_is_ours "$STATE_DIR/console.pid" || return 1
  read -r pid <"$STATE_DIR/console.pid"
  tr '\0' '\n' 2>/dev/null <"/proc/$pid/environ" | grep -Fx 'MEMORANEXUS_CONSOLE_MODE=production' >/dev/null
}

stop_process() {
  local name="$1" pid_file="$STATE_DIR/$1.pid" pid pgid i
  if pid_is_ours "$pid_file"; then
    read -r pid <"$pid_file"
    pgid="$(ps -o pgid= -p "$pid" | tr -d ' ')"
    if [[ "$pgid" == "$pid" ]]; then
      kill -- "-$pid" 2>/dev/null || true
    else
      kill "$pid" 2>/dev/null || true
    fi
    for ((i=0; i<20; i++)); do
      pid_is_ours "$pid_file" || break
      sleep 0.5
    done
    if pid_is_ours "$pid_file"; then
      echo "$name did not stop normally. Check process $pid." >&2
      return 1
    fi
    echo "Stopped $name"
  fi
  rm -f -- "$pid_file"
}

check_port_available() {
  local port="$1" name="$2" bind_host="$3"
  if ! python3 - "$bind_host" "$port" <<'PY'
import socket
import sys

host, port = sys.argv[1], int(sys.argv[2])
try:
    addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM, flags=socket.AI_PASSIVE)
except OSError:
    sys.exit(1)
for family, socktype, protocol, _, address in addresses:
    try:
        with socket.socket(family, socktype, protocol) as sock:
            # A recently stopped server may leave TIME_WAIT connections.
            # Match the reusable listener behavior used by Node/Uvicorn.
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(address)
        sys.exit(0)
    except OSError:
        continue
sys.exit(1)
PY
  then
    echo "Cannot listen for $name on $bind_host:$port. Check the address and port, or update $CONFIG_FILE." >&2
    return 1
  fi
}

install_dependencies() {
  command -v uv >/dev/null || { echo 'Install uv first.' >&2; return 1; }
  command -v npm >/dev/null || { echo 'Install Node.js and npm first.' >&2; return 1; }
  local api_hash console_hash
  api_hash="$(sha256sum uv.lock pyproject.toml memoranexus-core/pyproject.toml .python-version | sha256sum | cut -d' ' -f1)"
  console_hash="$(sha256sum package-lock.json package.json memoranexus-console/package.json memoranexus-clients/typescript/package.json | sha256sum | cut -d' ' -f1)"
  if [[ ! -x .venv/bin/memoranexus-api ]] || ! .venv/bin/python -c 'import memoranexus_api, transformers, onnxruntime' >/dev/null 2>&1 || [[ ! -f "$STATE_DIR/api-dependencies.sha256" ]] || [[ "$(<"$STATE_DIR/api-dependencies.sha256")" != "$api_hash" ]]; then
    echo 'Installing or updating API and local embedding dependencies...'
    uv sync --frozen --package memoranexus-core --extra local-onnx --no-dev
    printf '%s' "$api_hash" >"$STATE_DIR/api-dependencies.sha256"
  fi
  if [[ ! -x node_modules/.bin/next || ! -e node_modules/memoranexus-sdk ]] || [[ ! -f "$STATE_DIR/console-dependencies.sha256" ]] || [[ "$(<"$STATE_DIR/console-dependencies.sha256")" != "$console_hash" ]]; then
    echo 'Installing or updating console dependencies...'
    npm ci --workspace=memoranexus-console --workspace=memoranexus-sdk --include-workspace-root --ignore-scripts --no-audit --no-fund
    printf '%s' "$console_hash" >"$STATE_DIR/console-dependencies.sha256"
  fi
  npm run build -w memoranexus-sdk
}

build_console() {
  local build_root="$ROOT_DIR/memoranexus-console/.next-app"
  local server_js server_root release_tmp
  echo 'Building console for production...'
  (
    cd "$ROOT_DIR/memoranexus-console"
    MEMORANEXUS_CONSOLE_DIST_DIR=.next-app NODE_ENV=production "$ROOT_DIR/node_modules/.bin/next" build
  ) || return 1

  server_js="$(find "$build_root/standalone" -path '*/node_modules' -prune -o -name server.js -print -quit)"
  server_root="$(dirname "$server_js")"
  if [[ -z "$server_js" || ! -f "$server_root/.next-app/BUILD_ID" || ! -d "$build_root/standalone/node_modules" || ! -d "$build_root/static" ]]; then
    echo 'Console production build is incomplete.' >&2
    return 1
  fi
  release_tmp="$(mktemp -d "$STATE_DIR/console-release.tmp.XXXXXX")"
  if ! (
    cp -a "$server_root/." "$release_tmp/" &&
    cp -a "$build_root/standalone/node_modules" "$release_tmp/" &&
    mkdir -p "$release_tmp/.next-app" "$release_tmp/public" &&
    cp -a "$build_root/static" "$release_tmp/.next-app/" &&
    cp -a "$ROOT_DIR/memoranexus-console/public/." "$release_tmp/public/"
  ); then
    rm -rf -- "$release_tmp"
    echo 'Could not prepare the console production release.' >&2
    return 1
  fi
  if ! printf '%s\n' "$CONSOLE_BASE_PATH" >"$release_tmp/.memoranexus-base-path"; then
    rm -rf -- "$release_tmp"
    return 1
  fi
  CONSOLE_PREPARED_RELEASE="$release_tmp"
}

wait_for_http() {
  local name="$1" url="$2" pid_file="$3" limit="$4" i pid
  read -r pid <"$pid_file"
  for ((i=0; i<limit; i++)); do
    # The kernel may temporarily make /proc/<pid>/environ unreadable while a
    # newly spawned script is execing its interpreter. Only a missing process
    # means startup failed; ownership is checked again before reporting ready.
    if ! kill -0 "$pid" 2>/dev/null; then
      echo "$name exited. See $STATE_DIR/$name.log" >&2
      return 1
    fi
    if curl --noproxy '*' --silent --fail --location --max-time 2 "$url" >/dev/null && pid_is_ours "$pid_file"; then
      return 0
    fi
    sleep 1
  done
  echo "$name startup timed out. See $STATE_DIR/$name.log" >&2
  return 1
}

verify_console_release() {
  local port static_file static_path result=0
  port="$(python3 - <<'PYPORT'
import socket
with socket.socket() as sock:
    sock.bind(('127.0.0.1', 0))
    print(sock.getsockname()[1])
PYPORT
)"
  echo 'Checking the production console on a temporary local port...'
  MEMORANEXUS_APP_ROOT="$ROOT_DIR" NODE_ENV=production HOSTNAME=localhost NODE_OPTIONS="${CONSOLE_NODE_OPTIONS:+$CONSOLE_NODE_OPTIONS }--dns-result-order=ipv4first" PORT="$port" MEMORANEXUS_CP_DATAPLANE_API_URL="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT" nohup setsid node "$CONSOLE_PREPARED_RELEASE/server.js" >"$STATE_DIR/console-build-check.log" 2>&1 </dev/null &
  echo $! >"$STATE_DIR/console-build-check.pid"
  wait_for_http console-build-check "http://127.0.0.1:$port$CONSOLE_BASE_PATH/dashboard" "$STATE_DIR/console-build-check.pid" 60 || result=1
  static_file="$(find "$CONSOLE_PREPARED_RELEASE/.next-app/static" -type f -name '*.js' -print -quit)"
  if [[ -z "$static_file" ]]; then
    echo 'Console production build has no JavaScript assets.' >&2
    result=1
  else
    static_path="${static_file#"$CONSOLE_PREPARED_RELEASE/.next-app/static/"}"
    curl --noproxy '*' --silent --fail --max-time 5 "http://127.0.0.1:$port$CONSOLE_BASE_PATH/_next/static/$static_path" >/dev/null || result=1
  fi
  if ! stop_process console-build-check; then
    echo 'Could not stop the temporary console check; its release was retained.' >&2
    return 1
  fi
  if [[ "$result" != 0 ]]; then
    rm -rf -- "$CONSOLE_PREPARED_RELEASE"
    CONSOLE_PREPARED_RELEASE=''
    echo "Console production check failed. See $STATE_DIR/console-build-check.log" >&2
    return 1
  fi
}

prepare_console_release() {
  build_console
  verify_console_release
}

activate_console_release() {
  local current="$STATE_DIR/console-release" previous="$STATE_DIR/console-release.previous"
  if [[ -z "${CONSOLE_PREPARED_RELEASE:-}" || ! -f "$CONSOLE_PREPARED_RELEASE/server.js" ]]; then
    echo 'No prepared console release is available to activate.' >&2
    return 1
  fi
  if [[ -e "$current" ]]; then
    rm -rf -- "$previous" || return 1
    mv -- "$current" "$previous" || return 1
  fi
  if ! mv -- "$CONSOLE_PREPARED_RELEASE" "$current"; then
    if [[ -e "$previous" && ! -e "$current" ]]; then
      mv -- "$previous" "$current" || echo 'Could not restore the previous console release directory.' >&2
    fi
    return 1
  fi
  CONSOLE_PREPARED_RELEASE=''
}

launch_production_console() {
  local release_base_path="${1-$CONSOLE_BASE_PATH}"
  MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_CONSOLE_MODE=production NODE_ENV=production NEXT_PUBLIC_BASE_PATH="$release_base_path" HOSTNAME="$CONSOLE_BIND_HOST" NODE_OPTIONS="$CONSOLE_NODE_OPTIONS" PORT="$MEMORANEXUS_CONSOLE_PORT" MEMORANEXUS_CP_DATAPLANE_API_URL="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT" nohup setsid node "$STATE_DIR/console-release/server.js" >"$STATE_DIR/console.log" 2>&1 </dev/null &
  echo $! >"$STATE_DIR/console.pid"
}

running_console_base_path() {
  if console_is_production && [[ -f "$STATE_DIR/console-release/.memoranexus-base-path" ]]; then
    cat "$STATE_DIR/console-release/.memoranexus-base-path"
  else
    printf '%s' "$CONSOLE_BASE_PATH"
  fi
}

restore_console() {
  local restore_legacy="$1" restore_production="$2" activated="$3" current="$STATE_DIR/console-release" previous="$STATE_DIR/console-release.previous" restore_base_path="$CONSOLE_BASE_PATH"
  stop_process console || return 1
  if [[ "$restore_legacy" == true ]]; then
    echo 'Restoring the previous development console...'
    MEMORANEXUS_APP_ROOT="$ROOT_DIR" HOSTNAME="$CONSOLE_BIND_HOST" NODE_OPTIONS="$CONSOLE_NODE_OPTIONS" PORT="$MEMORANEXUS_CONSOLE_PORT" MEMORANEXUS_CP_DATAPLANE_API_URL="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT" nohup setsid npm run dev -w memoranexus-console -- --hostname "$CONSOLE_BIND_HOST" >"$STATE_DIR/console.log" 2>&1 </dev/null &
    echo $! >"$STATE_DIR/console.pid"
  elif [[ "$restore_production" == true ]]; then
    if [[ "$activated" == true && -d "$previous" ]]; then
      rm -rf -- "$current" || { echo 'Could not remove the failed console release.' >&2; return 1; }
      mv -- "$previous" "$current" || { echo 'Could not restore the previous console release.' >&2; return 1; }
    elif [[ ! -e "$current" && -d "$previous" ]]; then
      mv -- "$previous" "$current" || { echo 'Could not restore the previous console release.' >&2; return 1; }
    fi
    [[ -f "$current/server.js" ]] || { echo 'Previous console release is unavailable.' >&2; return 1; }
    if [[ -f "$current/.memoranexus-base-path" ]]; then
      restore_base_path="$(<"$current/.memoranexus-base-path")"
    fi
    echo 'Restoring the previous production console...'
    launch_production_console "$restore_base_path"
  else
    return 0
  fi
  wait_for_http console "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$restore_base_path/dashboard" "$STATE_DIR/console.pid" 60 || return 1
  echo "Restored console: http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$restore_base_path/dashboard"
}

start() {
  local replace_console=false console_activated=false restore_legacy="${RESTART_LEGACY_CONSOLE:-false}" restore_production="${RESTART_PRODUCTION_CONSOLE:-false}" running_base_path probe_base_path
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  running_base_path="$(running_console_base_path)"
  if pid_is_ours "$STATE_DIR/api.pid" && pid_is_ours "$STATE_DIR/console.pid"; then
    if curl --noproxy '*' --silent --fail --max-time 2 "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" >/dev/null && curl --noproxy '*' --silent --fail --location --max-time 5 "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$running_base_path/dashboard" >/dev/null; then
      if console_is_production; then
        echo 'MemoraNexus is already running.'
        status
        return
      fi
      echo 'The console is running in development mode; preparing a production replacement.'
    else
      echo 'Processes are running but services are not ready. Check the logs, then run ./app.sh restart.' >&2
      return 1
    fi
  fi
  if pid_is_ours "$STATE_DIR/console.pid" && ! console_is_production; then
    replace_console=true
    restore_legacy=true
  fi
  if [[ "$restore_legacy" != true && -f "$STATE_DIR/console-release/server.js" ]]; then
    restore_production=true
  fi
  if ! pid_is_ours "$STATE_DIR/api.pid"; then
    check_port_available "$MEMORANEXUS_API_PORT" 'API' "$MEMORANEXUS_API_HOST"
  fi
  if ! pid_is_ours "$STATE_DIR/console.pid"; then
    check_port_available "$MEMORANEXUS_CONSOLE_PORT" 'console' "$MEMORANEXUS_CP_HOSTNAME"
  fi
  if [[ "${DEPENDENCIES_READY:-false}" != true ]]; then
    install_dependencies
  fi
  if [[ "$replace_console" == true ]] || ! pid_is_ours "$STATE_DIR/console.pid"; then
    if [[ -z "${CONSOLE_PREPARED_RELEASE:-}" ]]; then
      prepare_console_release
    fi
  fi
  if [[ "$MANAGED_POSTGRES" == true ]] && ! pid_is_ours "$STATE_DIR/api.pid"; then
    command -v docker >/dev/null || { echo 'Install and start Docker first.' >&2; return 1; }
    check_compose_owner
    remember_compose_owner
    echo 'Starting isolated PostgreSQL/pgvector...'
    compose up -d --wait postgres
  fi
  if ! pid_is_ours "$STATE_DIR/api.pid"; then
    echo 'Starting API...'
    MEMORANEXUS_APP_ROOT="$ROOT_DIR" nohup setsid .venv/bin/memoranexus-api --host "$MEMORANEXUS_API_HOST" --port "$MEMORANEXUS_API_PORT" >"$STATE_DIR/api.log" 2>&1 </dev/null &
    echo $! >"$STATE_DIR/api.pid"
  fi
  wait_for_http api "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" "$STATE_DIR/api.pid" 300
  if [[ "$replace_console" == true ]]; then
    stop_process console
  fi
  if ! pid_is_ours "$STATE_DIR/console.pid"; then
    echo 'Starting console in production mode...'
    if ! activate_console_release; then
      restore_console "$restore_legacy" "$restore_production" false || echo 'Could not restore the previous console. Check the logs.' >&2
      return 1
    fi
    launch_production_console
    console_activated=true
  fi
  if [[ "$console_activated" == true ]]; then
    probe_base_path="$CONSOLE_BASE_PATH"
  else
    probe_base_path="$running_base_path"
  fi
  if ! wait_for_http console "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$probe_base_path/dashboard" "$STATE_DIR/console.pid" 180; then
    if [[ "$console_activated" == true ]]; then
      echo 'Console startup failed; attempting to restore the previous service.' >&2
      cp -- "$STATE_DIR/console.log" "$STATE_DIR/console-failed.log" 2>/dev/null || true
      restore_console "$restore_legacy" "$restore_production" true || echo 'Could not restore the previous console. Check the logs.' >&2
    else
      echo 'The existing console is not ready. Check the logs.' >&2
    fi
    return 1
  fi
  echo "Console: http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$probe_base_path/dashboard (bind: $MEMORANEXUS_CP_HOSTNAME)"
  echo "API docs: http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/docs (bind: $MEMORANEXUS_API_HOST)"
  if [[ "${MEMORANEXUS_API_LLM_PROVIDER:-}" == none ]]; then
    echo 'No language model is configured: only text chunking is available; fact extraction and reflection require a model.'
  fi
}

restart() {
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  if pid_is_ours "$STATE_DIR/console.pid" && ! console_is_production; then
    RESTART_LEGACY_CONSOLE=true
  elif console_is_production; then
    RESTART_PRODUCTION_CONSOLE=true
  fi
  # Build and verify before stopping existing services. A failed build leaves
  # the previous API, console and database running.
  install_dependencies
  DEPENDENCIES_READY=true
  prepare_console_release
  stop
  start
}

stop() {
  [[ -f "$CONFIG_FILE" ]] || { echo 'Not initialized.'; return; }
  load_config
  if [[ "$MANAGED_POSTGRES" == true ]] && command -v docker >/dev/null; then
    check_compose_owner
  fi
  stop_process console
  stop_process api
  if [[ "$MANAGED_POSTGRES" == true ]] && command -v docker >/dev/null; then
    compose stop postgres
  fi
}

status() {
  [[ -f "$CONFIG_FILE" ]] || { echo 'Not initialized. Run ./app.sh start.'; return 1; }
  load_config
  local name url result=0
  for name in api console; do
    if [[ "$name" == api ]]; then
      url="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready"
    else
      url="http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$(running_console_base_path)/dashboard"
    fi
    if ! pid_is_ours "$STATE_DIR/$name.pid"; then
      echo "$name: not running"
      result=1
    elif curl --noproxy '*' --silent --fail --location --max-time 5 "$url" >/dev/null; then
      echo "$name: running (ready)"
    else
      echo "$name: process is running but service is not ready"
      result=1
    fi
  done
  if [[ "$MANAGED_POSTGRES" == true ]]; then
    if ! command -v docker >/dev/null; then
      echo 'Database: Docker not found' >&2
      result=1
    else
      check_compose_owner || return 1
      compose ps postgres || return 1
    fi
  else
    echo 'Database: using an external connection'
  fi
  return "$result"
}

logs() {
  case "${1:-api}" in
    api|console) tail -n 100 -f "$STATE_DIR/${1:-api}.log" ;;
    db) load_config; check_compose_owner; compose logs -f postgres ;;
    *) usage; return 1 ;;
  esac
}

case "${1:-}" in
  help|-h|--help) usage ;;
  start) start ;;
  stop) stop ;;
  restart) restart ;;
  status) status ;;
  logs) logs "${2:-api}" ;;
  *) usage; exit 1 ;;
esac
