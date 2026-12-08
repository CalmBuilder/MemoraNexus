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
Restart rebuilds the console and restarts the API and console while leaving an
already-running PostgreSQL instance running. Use restart db to restart a managed
database separately. Stop preserves database data.
On restart failure, recovery restores the previous process configuration using
the current source and dependencies; it does not roll back their versions.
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
# Reuse the memory model for text knowledge banks without heavyweight local ML dependencies.
# Configure a multimodal knowledge embedder explicitly when image/audio/video search is needed.
# When connecting to an existing knowledge bank, configure its original provider and exact model.
# A model change requires a separately planned backup, migration and vector rebuild: equal dimensions
# do not imply compatible vectors, and re-uploading unchanged documents may not rebuild them.
MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER=text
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
  local pid_file="$1" pid name item service='' root='' console_mode='' node_env='' dataplane_url='' cmdline
  [[ -f "$pid_file" ]] || return 1
  read -r pid <"$pid_file"
  [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null || return 1
  name="${pid_file##*/}"
  name="${name%.pid}"
  # Both checkout and service identity must match. Keep a narrow fallback for
  # processes launched by older app.sh versions, before the service marker.
  while IFS= read -r -d '' item; do
    case "$item" in
      MEMORANEXUS_APP_ROOT=*) root="${item#*=}" ;;
      MEMORANEXUS_APP_SERVICE=*) service="${item#*=}" ;;
      MEMORANEXUS_CONSOLE_MODE=*) console_mode="${item#*=}" ;;
      MEMORANEXUS_CP_DATAPLANE_API_URL=*) dataplane_url="${item#*=}" ;;
      NODE_ENV=*) node_env="${item#*=}" ;;
    esac
  done <"/proc/$pid/environ" 2>/dev/null || return 1
  [[ "$root" == "$ROOT_DIR" ]] || return 1
  if [[ -n "$service" ]]; then
    [[ "$service" == "$name" ]]
    return
  fi
  cmdline="$(tr '\0' ' ' <"/proc/$pid/cmdline" 2>/dev/null)" || return 1
  case "$name" in
    api) [[ "$cmdline" == *'.venv/bin/memoranexus-api'* ]] ;;
    console)
      [[ ( "$console_mode" == production && ( "$cmdline" == *'next-server'* || "$cmdline" == *'/console-release/server.js'* ) ) ||
         ( "$node_env" == development && -n "$dataplane_url" && ( "$cmdline" == *'memoranexus-console'* || "$cmdline" == *'npm run dev'* ) ) ]]
      ;;
    console-build-check) [[ "$cmdline" == *'console-release.tmp.'* ]] ;;
    *) return 1 ;;
  esac
}

listener_is_ours() {
  local pid_file="$1" url="$2" pid
  pid_is_ours "$pid_file" || return 1
  read -r pid <"$pid_file"
  python3 - "$pid" "$url" <<'PYLISTENER'
import ipaddress, os, socket, struct, sys
from urllib.parse import urlsplit

pid, url = int(sys.argv[1]), urlsplit(sys.argv[2])
host, port = url.hostname, url.port or 80
if not host:
    sys.exit(1)
try:
    group = os.getpgid(pid)
    addresses = {ipaddress.ip_address(item[4][0].split('%')[0])
                 for item in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
                 if item[0] in (socket.AF_INET, socket.AF_INET6)}
except (OSError, ValueError):
    sys.exit(1)
owned = set()
for name in os.listdir('/proc'):
    if not name.isdigit():
        continue
    try:
        if os.getpgid(int(name)) != group:
            continue
        for fd in os.listdir(f'/proc/{name}/fd'):
            try:
                target = os.readlink(f'/proc/{name}/fd/{fd}')
            except OSError:
                continue
            if target.startswith('socket:['):
                owned.add(target[8:-1])
    except OSError:
        continue

listeners = []
for table, version in (('/proc/net/tcp', 4), ('/proc/net/tcp6', 6)):
    try:
        with open(table) as stream:
            next(stream)
            for row in stream:
                fields = row.split()
                iphex, porthex = fields[1].rsplit(':', 1)
                if fields[3] != '0A' or int(porthex, 16) != port:
                    continue
                raw = b''.join(struct.pack('<I', int(iphex[i:i+8], 16)) for i in range(0, len(iphex), 8))
                address = ipaddress.ip_address(raw)
                if version == 6 and address.ipv4_mapped:
                    address = address.ipv4_mapped
                if address.is_unspecified or address in addresses:
                    listeners.append(fields[9])
    except FileNotFoundError:
        continue
sys.exit(0 if listeners and all(inode in owned for inode in listeners) else 1)
PYLISTENER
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
  elif [[ -f "$pid_file" ]]; then
    read -r pid <"$pid_file"
    if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
      echo "Refusing to stop $name: PID $pid is not the expected service." >&2
      return 1
    fi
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

process_env_value() {
  local pid="$1" key="$2" item
  while IFS= read -r -d '' item; do
    if [[ "$item" == "$key="* ]]; then
      printf '%s' "${item#*=}"
      return 0
    fi
  done <"/proc/$pid/environ" 2>/dev/null
  return 1
}

preflight_replacement_port() {
  local pid_file="$1" new_host="$2" new_port="$3" name="$4" host_key="$5" port_key="$6" pid old_host old_port
  if ! pid_is_ours "$pid_file"; then
    if [[ -f "$pid_file" ]]; then
      read -r pid <"$pid_file"
      if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
        echo "Refusing to replace $name: PID $pid is not the expected service." >&2
        return 1
      fi
    fi
    check_port_available "$new_port" "$name" "$new_host"
    return
  fi
  read -r pid <"$pid_file"
  old_host="$(process_env_value "$pid" "$host_key")" && old_port="$(process_env_value "$pid" "$port_key")" || {
    echo "Cannot determine the running $name listener; refusing to interrupt it." >&2
    return 1
  }
  if [[ "$old_port" != "$new_port" ]]; then
    check_port_available "$new_port" "$name" "$new_host"
    return
  fi
  [[ "$old_host" != "$new_host" ]] || return 0
  # When the same port changes addresses, the old service itself may occupy
  # the requested address. Check it is local and reject any other listener on
  # that port; this is conservative for separate IPv4/IPv6 listeners.
  if ! python3 - "$pid" "$new_host" "$new_port" <<'PYCHECK'
import os, socket, sys
pid, host, port = sys.argv[1], sys.argv[2], int(sys.argv[3])
addresses = socket.getaddrinfo(host, 0, type=socket.SOCK_STREAM, flags=socket.AI_PASSIVE)
valid = False
for family, kind, proto, _, address in addresses:
    try:
        with socket.socket(family, kind, proto) as sock:
            sock.bind(address)
            valid = True
            break
    except OSError:
        continue
if not valid:
    sys.exit(1)
own = set()
for fd in os.listdir(f'/proc/{pid}/fd'):
    try:
        target = os.readlink(f'/proc/{pid}/fd/{fd}')
    except OSError:
        continue
    if target.startswith('socket:['):
        own.add(target[8:-1])
found_own_listener = False
for table in ('/proc/net/tcp', '/proc/net/tcp6'):
    try:
        with open(table) as stream:
            next(stream)
            for row in stream:
                fields = row.split()
                if fields[3] == '0A' and int(fields[1].rsplit(':', 1)[1], 16) == port:
                    if fields[9] not in own:
                        sys.exit(1)
                    found_own_listener = True
    except FileNotFoundError:
        continue
sys.exit(0 if found_own_listener else 1)
PYCHECK
  then
    echo "Cannot listen for $name on $new_host:$new_port without conflicting with another listener." >&2
    return 1
  fi
}

reranker_chain_uses() {
  local expected="$1"
  local reranker_provider="${MEMORANEXUS_API_RERANKER_PROVIDER-local}"
  local reranker_name reranker_member index=1
  [[ "${reranker_provider,,}" == "$expected" ]] && return 0
  # The server reads fallback members in order and stops at the first missing
  # or empty provider, so only the contiguous configured chain is active.
  while :; do
    reranker_name="MEMORANEXUS_API_RERANKER_${index}_PROVIDER"
    reranker_member="${!reranker_name-}"
    [[ -n "$reranker_member" ]] || break
    [[ "${reranker_member,,}" == "$expected" ]] && return 0
    ((index += 1))
  done
  return 1
}

requires_local_ml() {
  local memory_provider="${MEMORANEXUS_API_EMBEDDINGS_PROVIDER:-local}"
  local query_provider="${MEMORANEXUS_API_QUERY_EMBEDDINGS_PROVIDER:-$memory_provider}"
  local passage_provider="${MEMORANEXUS_API_PASSAGE_EMBEDDINGS_PROVIDER:-$memory_provider}"
  local kb_provider="${MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER:-local}"
  local kb_text_provider="${MEMORANEXUS_API_KB_TEXT_EMBEDDINGS_PROVIDER:-$memory_provider}"
  local kb_enabled="${MEMORANEXUS_API_ENABLE_KB:-true}"
  local name kb_text_configured=false
  [[ "${query_provider,,}" == local || "${passage_provider,,}" == local ]] && return 0
  reranker_chain_uses local && return 0
  [[ "${kb_enabled,,}" == true ]] || return 1
  [[ "${kb_provider,,}" == local ]] && return 0
  for name in ${!MEMORANEXUS_API_KB_TEXT_EMBEDDINGS_@}; do
    kb_text_configured=true
    break
  done
  [[ "${kb_provider,,}" == text && "$kb_text_configured" == true && "${kb_text_provider,,}" == local ]]
}

validate_optional_ml_dependencies() {
  local kb_enabled="${MEMORANEXUS_API_ENABLE_KB:-true}" kb_provider="${MEMORANEXUS_API_KB_EMBEDDINGS_PROVIDER:-local}"
  if requires_local_ml; then
    if [[ ! -x .venv/bin/python ]] || ! .venv/bin/python -c 'import torch; import sentence_transformers' >/dev/null 2>&1; then
      echo 'The configured local embedding or reranker provider requires compatible torch and sentence-transformers dependencies. Install the local-ml extra before starting or restarting; no model weights are downloaded by this check.' >&2
      return 1
    fi
    if [[ "${kb_enabled,,}" == true && "${kb_provider,,}" == local ]] && ! .venv/bin/python -c 'import torchvision' >/dev/null 2>&1; then
      echo 'The local multimodal knowledge embedder also requires a compatible torchvision installation.' >&2
      return 1
    fi
  fi
  if reranker_chain_uses flashrank && { [[ ! -x .venv/bin/python ]] || ! .venv/bin/python -c 'import flashrank' >/dev/null 2>&1; }; then
    echo 'The configured flashrank reranker requires the flashrank package. Install it before starting or restarting.' >&2
    return 1
  fi
}

install_api_dependencies() {
  command -v uv >/dev/null || { echo 'Install uv first.' >&2; return 1; }
  local api_hash
  # Keep optional packages used by the running configuration or an API that
  # might need restoring. Exact sync would silently uninstall these extras.
  local -a sync_args=(--frozen --package memoranexus-core --extra local-onnx --no-dev --inexact)
  api_hash="$(sha256sum uv.lock pyproject.toml memoranexus-core/pyproject.toml .python-version | sha256sum | cut -d' ' -f1)" || return 1
  validate_optional_ml_dependencies || return 1
  if [[ ! -x .venv/bin/memoranexus-api ]] || ! .venv/bin/python -c 'import memoranexus_api, transformers, onnxruntime' >/dev/null 2>&1 || [[ ! -f "$STATE_DIR/api-dependencies.sha256" ]] || [[ "$(<"$STATE_DIR/api-dependencies.sha256")" != "$api_hash" ]]; then
    echo 'Installing or updating API and local embedding dependencies...'
    uv sync "${sync_args[@]}" || return 1
    printf '%s' "$api_hash" >"$STATE_DIR/api-dependencies.sha256" || return 1
  fi
  validate_optional_ml_dependencies
}

install_console_dependencies() {
  command -v npm >/dev/null || { echo 'Install Node.js and npm first.' >&2; return 1; }
  local console_hash
  console_hash="$(sha256sum package-lock.json package.json memoranexus-console/package.json memoranexus-clients/typescript/package.json | sha256sum | cut -d' ' -f1)" || return 1
  if [[ ! -x node_modules/.bin/next || ! -e node_modules/memoranexus-sdk ]] || [[ ! -f "$STATE_DIR/console-dependencies.sha256" ]] || [[ "$(<"$STATE_DIR/console-dependencies.sha256")" != "$console_hash" ]]; then
    echo 'Installing or updating console dependencies...'
    npm ci --workspace=memoranexus-console --workspace=memoranexus-sdk --include-workspace-root --ignore-scripts --no-audit --no-fund || return 1
    printf '%s' "$console_hash" >"$STATE_DIR/console-dependencies.sha256" || return 1
  fi
  npm run build -w memoranexus-sdk
}

install_dependencies() {
  install_api_dependencies || return 1
  install_console_dependencies || return 1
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
    if curl --noproxy '*' --silent --fail --location --max-time 2 "$url" >/dev/null && listener_is_ours "$pid_file" "$url"; then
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
  MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_APP_SERVICE=console-build-check NODE_ENV=production HOSTNAME=localhost NODE_OPTIONS="${CONSOLE_NODE_OPTIONS:+$CONSOLE_NODE_OPTIONS }--dns-result-order=ipv4first" PORT="$port" MEMORANEXUS_CP_DATAPLANE_API_URL="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT" nohup setsid node "$CONSOLE_PREPARED_RELEASE/server.js" >"$STATE_DIR/console-build-check.log" 2>&1 </dev/null &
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
  build_console || return 1
  verify_console_release
}

discard_console_candidate() {
  case "${CONSOLE_PREPARED_RELEASE:-}" in
    "$STATE_DIR"/console-release.tmp.*) rm -rf -- "$CONSOLE_PREPARED_RELEASE" ;;
  esac
  CONSOLE_PREPARED_RELEASE=''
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
  local bind_host="${2-$CONSOLE_BIND_HOST}" port="${3-$MEMORANEXUS_CONSOLE_PORT}"
  local api_url="${4-http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT}" node_options="${5-$CONSOLE_NODE_OPTIONS}"
  MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_APP_SERVICE=console MEMORANEXUS_CONSOLE_MODE=production NODE_ENV=production NEXT_PUBLIC_BASE_PATH="$release_base_path" HOSTNAME="$bind_host" NODE_OPTIONS="$node_options" PORT="$port" MEMORANEXUS_CP_DATAPLANE_API_URL="$api_url" nohup setsid node "$STATE_DIR/console-release/server.js" >"$STATE_DIR/console.log" 2>&1 </dev/null &
  echo $! >"$STATE_DIR/console.pid"
}

capture_running_console_config() {
  local pid
  pid_is_ours "$STATE_DIR/console.pid" || return 0
  read -r pid <"$STATE_DIR/console.pid"
  RESTORE_CONSOLE_HOST="$(process_env_value "$pid" HOSTNAME)" &&
    RESTORE_CONSOLE_PORT="$(process_env_value "$pid" PORT)" &&
    RESTORE_CONSOLE_API_URL="$(process_env_value "$pid" MEMORANEXUS_CP_DATAPLANE_API_URL)" || {
      echo 'Cannot read the running console settings; refusing to interrupt it.' >&2
      return 1
    }
  RESTORE_CONSOLE_NODE_OPTIONS="$(process_env_value "$pid" NODE_OPTIONS || true)"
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
  local restore_bind="${RESTORE_CONSOLE_HOST-$CONSOLE_BIND_HOST}" restore_port="${RESTORE_CONSOLE_PORT-$MEMORANEXUS_CONSOLE_PORT}"
  local restore_api_url="${RESTORE_CONSOLE_API_URL-http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT}" restore_node_options="${RESTORE_CONSOLE_NODE_OPTIONS-$CONSOLE_NODE_OPTIONS}"
  local restore_connect_host
  restore_connect_host="$(http_host_for_bind "$restore_bind")"
  stop_process console || return 1
  if [[ "$restore_legacy" != true && "$restore_production" != true ]]; then
    if [[ "$activated" == true && "${CONSOLE_ROLLBACK_HAD_RELEASE:-false}" == true && -d "$previous" ]]; then
      rm -rf -- "$current" || return 1
      mv -- "$previous" "$current" || return 1
    fi
    return 0
  fi
  if [[ "$restore_legacy" == true ]]; then
    echo 'Restoring the previous development console...'
    MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_APP_SERVICE=console HOSTNAME="$restore_bind" NODE_OPTIONS="$restore_node_options" PORT="$restore_port" MEMORANEXUS_CP_DATAPLANE_API_URL="$restore_api_url" nohup setsid npm run dev -w memoranexus-console -- --hostname "$restore_bind" >"$STATE_DIR/console.log" 2>&1 </dev/null &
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
    launch_production_console "$restore_base_path" "$restore_bind" "$restore_port" "$restore_api_url" "$restore_node_options" || return 1
  else
    return 0
  fi
  wait_for_http console "http://$restore_connect_host:$restore_port$restore_base_path/dashboard" "$STATE_DIR/console.pid" 60 || return 1
  echo "Restored console: http://$restore_connect_host:$restore_port$restore_base_path/dashboard"
}

start() {
  local replace_console=false console_activated=false api_launched=false restore_legacy="${RESTART_LEGACY_CONSOLE:-false}" restore_production="${RESTART_PRODUCTION_CONSOLE:-false}" running_base_path probe_base_path
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  running_base_path="$(running_console_base_path)"
  if pid_is_ours "$STATE_DIR/api.pid" && pid_is_ours "$STATE_DIR/console.pid"; then
    if curl --noproxy '*' --silent --fail --max-time 2 "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" >/dev/null && listener_is_ours "$STATE_DIR/api.pid" "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" && curl --noproxy '*' --silent --fail --location --max-time 5 "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$running_base_path/dashboard" >/dev/null && listener_is_ours "$STATE_DIR/console.pid" "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$running_base_path/dashboard"; then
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
    capture_running_console_config || return 1
    preflight_replacement_port "$STATE_DIR/console.pid" "$CONSOLE_BIND_HOST" "$MEMORANEXUS_CONSOLE_PORT" console HOSTNAME PORT || return 1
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
    MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_APP_SERVICE=api nohup setsid .venv/bin/memoranexus-api --host "$MEMORANEXUS_API_HOST" --port "$MEMORANEXUS_API_PORT" >"$STATE_DIR/api.log" 2>&1 </dev/null &
    echo $! >"$STATE_DIR/api.pid"
    api_launched=true
  fi
  if ! wait_for_http api "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" "$STATE_DIR/api.pid" 300; then
    if [[ "$api_launched" == true ]]; then
      stop_process api || echo 'Could not stop the failed API; check its PID and logs.' >&2
    fi
    return 1
  fi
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
  local api_was_running=false console_was_running=false
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  pid_is_ours "$STATE_DIR/api.pid" && api_was_running=true
  pid_is_ours "$STATE_DIR/console.pid" && console_was_running=true
  if [[ "$api_was_running" != true && "$console_was_running" != true ]]; then
    preflight_replacement_port "$STATE_DIR/api.pid" "$MEMORANEXUS_API_HOST" "$MEMORANEXUS_API_PORT" api MEMORANEXUS_API_HOST MEMORANEXUS_API_PORT || return 1
    preflight_replacement_port "$STATE_DIR/console.pid" "$CONSOLE_BIND_HOST" "$MEMORANEXUS_CONSOLE_PORT" console HOSTNAME PORT || return 1
    start
    return
  fi
  capture_running_console_config || return 1
  preflight_replacement_port "$STATE_DIR/api.pid" "$MEMORANEXUS_API_HOST" "$MEMORANEXUS_API_PORT" api MEMORANEXUS_API_HOST MEMORANEXUS_API_PORT || return 1
  preflight_replacement_port "$STATE_DIR/console.pid" "$CONSOLE_BIND_HOST" "$MEMORANEXUS_CONSOLE_PORT" console HOSTNAME PORT || return 1
  if [[ "$MANAGED_POSTGRES" == true ]]; then
    command -v docker >/dev/null || { echo 'Install and start Docker first.' >&2; return 1; }
    check_compose_owner || return 1
    check_database_health || { echo 'Start the managed database before restarting the application.' >&2; return 1; }
  fi
  # Build and verify before stopping existing services. A failed build leaves
  # the previous API, console and database running.
  install_dependencies || return 1
  prepare_console_release || return 1
  if ! API_DEPENDENCIES_READY=true restart_api_service; then
    discard_console_candidate
    return 1
  fi
  if ! DEFER_CONSOLE_ROLLBACK=true CONSOLE_DEPENDENCIES_READY=true restart_console_service; then
    if [[ "$api_was_running" == true ]]; then
      restore_api_snapshot || echo 'Could not restore the previous API. Check the logs.' >&2
    else
      stop_process api || echo 'Could not stop the newly started API. Check the logs.' >&2
    fi
    if [[ "${CONSOLE_ROLLBACK_STOPPED:-false}" == true ]]; then
      restore_console "$CONSOLE_ROLLBACK_LEGACY" "$CONSOLE_ROLLBACK_PRODUCTION" "$CONSOLE_ROLLBACK_ACTIVATED" || echo 'Could not restore the previous console. Check the logs.' >&2
    fi
    discard_console_candidate
    return 1
  fi
  echo 'API and console restarted; the database was left running.'
}

start_api_service() {
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  if pid_is_ours "$STATE_DIR/api.pid"; then
    { curl --noproxy '*' --silent --fail --max-time 2 "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" >/dev/null && listener_is_ours "$STATE_DIR/api.pid" "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready"; } || {
      echo 'API is running but not ready. Check the logs.' >&2
      return 1
    }
    echo 'API is already running.'
    return
  fi
  check_port_available "$MEMORANEXUS_API_PORT" 'API' "$MEMORANEXUS_API_HOST" || return 1
  if [[ "${API_DEPENDENCIES_READY:-false}" != true ]]; then
    install_api_dependencies || return 1
  fi
  echo 'Starting API...'
  MEMORANEXUS_APP_ROOT="$ROOT_DIR" MEMORANEXUS_APP_SERVICE=api nohup setsid .venv/bin/memoranexus-api --host "$MEMORANEXUS_API_HOST" --port "$MEMORANEXUS_API_PORT" >"$STATE_DIR/api.log" 2>&1 </dev/null &
  echo $! >"$STATE_DIR/api.pid"
  if ! wait_for_http api "http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready" "$STATE_DIR/api.pid" 300; then
    stop_process api || echo 'Could not stop the failed API; check its PID and logs.' >&2
    return 1
  fi
  echo "API docs: http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/docs (bind: $MEMORANEXUS_API_HOST)"
}

restore_api_snapshot() {
  local host="${API_ROLLBACK_HOST:-}" port="${API_ROLLBACK_PORT:-}" connect_host
  [[ -n "${API_ROLLBACK_FILE:-}" && -s "$API_ROLLBACK_FILE" && -n "$host" && -n "$port" ]] || return 1
  connect_host="$(http_host_for_bind "$host")"
  echo 'Restoring the previous API with its original configuration...'
  stop_process api || return 1
  nohup setsid python3 -c '
import os, sys
with open(sys.argv[1], "rb") as snapshot:
    entries = snapshot.read().split(b"\0")
env = {}
for entry in entries:
    if b"=" in entry:
        key, value = entry.split(b"=", 1)
        env[os.fsdecode(key)] = os.fsdecode(value)
env["MEMORANEXUS_APP_SERVICE"] = "api"
os.execvpe(sys.argv[2], sys.argv[2:], env)
' "$API_ROLLBACK_FILE" .venv/bin/memoranexus-api --host "$host" --port "$port" >"$STATE_DIR/api.log" 2>&1 </dev/null &
  echo $! >"$STATE_DIR/api.pid"
  wait_for_http api "http://$connect_host:$port/health/ready" "$STATE_DIR/api.pid" 300 || {
    echo 'Could not restore the previous API. Check the logs.' >&2
    return 1
  }
  echo "Restored API: http://$connect_host:$port"
}

restart_api_service() {
  local old_pid='' old_host='' old_port=''
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  # Check dependencies before interrupting the running API. A targeted API
  # restart must not start, stop, or rebuild the console or database.
  preflight_replacement_port "$STATE_DIR/api.pid" "$MEMORANEXUS_API_HOST" "$MEMORANEXUS_API_PORT" api MEMORANEXUS_API_HOST MEMORANEXUS_API_PORT || return 1
  if pid_is_ours "$STATE_DIR/api.pid"; then
    read -r old_pid <"$STATE_DIR/api.pid"
    old_host="$(process_env_value "$old_pid" MEMORANEXUS_API_HOST)" && old_port="$(process_env_value "$old_pid" MEMORANEXUS_API_PORT)" || return 1
    API_ROLLBACK_HOST="$old_host"
    API_ROLLBACK_PORT="$old_port"
    API_ROLLBACK_DIR="$(umask 077; mktemp -d "$STATE_DIR/api-rollback.XXXXXXXX")" || return 1
    API_ROLLBACK_FILE="$API_ROLLBACK_DIR/environment"
    trap 'if [[ -n "${API_ROLLBACK_FILE:-}" ]]; then rm -f -- "$API_ROLLBACK_FILE"; fi; if [[ -n "${API_ROLLBACK_DIR:-}" ]]; then rmdir -- "$API_ROLLBACK_DIR" 2>/dev/null || true; fi' EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM
    (umask 077; cat "/proc/$old_pid/environ" >"$API_ROLLBACK_FILE") || return 1
  fi
  if [[ "${API_DEPENDENCIES_READY:-false}" != true ]]; then
    install_api_dependencies || return 1
  fi
  stop_process api || return 1
  if API_DEPENDENCIES_READY=true start_api_service; then
    return 0
  fi
  if [[ -n "${API_ROLLBACK_FILE:-}" ]]; then
    restore_api_snapshot || return 1
  fi
  return 1
}

start_console_service() {
  local restore_production=false
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  if pid_is_ours "$STATE_DIR/console.pid"; then
    { curl --noproxy '*' --silent --fail --location --max-time 5 "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$(running_console_base_path)/dashboard" >/dev/null && listener_is_ours "$STATE_DIR/console.pid" "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$(running_console_base_path)/dashboard"; } || {
      echo 'Console is running but not ready. Check the logs.' >&2
      return 1
    }
    echo 'Console is already running.'
    return
  fi
  check_port_available "$MEMORANEXUS_CONSOLE_PORT" 'console' "$CONSOLE_BIND_HOST"
  install_console_dependencies
  CONSOLE_ROLLBACK_HAD_RELEASE=false
  [[ -f "$STATE_DIR/console-release/server.js" ]] && CONSOLE_ROLLBACK_HAD_RELEASE=true
  prepare_console_release
  if ! activate_console_release; then
    restore_console false "$restore_production" false || true
    return 1
  fi
  launch_production_console
  if ! wait_for_http console "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$CONSOLE_BASE_PATH/dashboard" "$STATE_DIR/console.pid" 180; then
    restore_console false "$restore_production" true || true
    return 1
  fi
  echo "Console: http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$CONSOLE_BASE_PATH/dashboard (bind: $MEMORANEXUS_CP_HOSTNAME)"
}

restart_console_service() {
  local restore_legacy=false restore_production=false
  mkdir -p "$STATE_DIR"
  create_config
  load_config
  configure_console_bind
  CONSOLE_ROLLBACK_HAD_RELEASE=false
  [[ -f "$STATE_DIR/console-release/server.js" ]] && CONSOLE_ROLLBACK_HAD_RELEASE=true
  if pid_is_ours "$STATE_DIR/console.pid"; then
    if console_is_production; then restore_production=true; else restore_legacy=true; fi
  fi
  CONSOLE_ROLLBACK_LEGACY="$restore_legacy"
  CONSOLE_ROLLBACK_PRODUCTION="$restore_production"
  CONSOLE_ROLLBACK_STOPPED=false
  CONSOLE_ROLLBACK_ACTIVATED=false
  capture_running_console_config || return 1
  preflight_replacement_port "$STATE_DIR/console.pid" "$CONSOLE_BIND_HOST" "$MEMORANEXUS_CONSOLE_PORT" console HOSTNAME PORT || return 1
  if [[ "${CONSOLE_DEPENDENCIES_READY:-false}" != true ]]; then
    install_console_dependencies || return 1
  fi
  if [[ -z "${CONSOLE_PREPARED_RELEASE:-}" ]]; then
    prepare_console_release || return 1
  fi
  if ! stop_process console; then
    discard_console_candidate
    return 1
  fi
  CONSOLE_ROLLBACK_STOPPED=true
  if ! activate_console_release; then
    if [[ "${DEFER_CONSOLE_ROLLBACK:-false}" != true ]]; then
      restore_console "$restore_legacy" "$restore_production" false || true
    fi
    return 1
  fi
  CONSOLE_ROLLBACK_ACTIVATED=true
  launch_production_console || return 1
  if ! wait_for_http console "http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$CONSOLE_BASE_PATH/dashboard" "$STATE_DIR/console.pid" 180; then
    if [[ "${DEFER_CONSOLE_ROLLBACK:-false}" != true ]]; then
      restore_console "$restore_legacy" "$restore_production" true || true
    fi
    return 1
  fi
  echo "Console: http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$CONSOLE_BASE_PATH/dashboard (bind: $MEMORANEXUS_CP_HOSTNAME)"
}

check_database_health() {
  local ids id state
  ids="$(compose ps -q --status running postgres)" || return 1
  if [[ -z "$ids" ]]; then
    echo 'Database: no running PostgreSQL container.' >&2
    return 1
  fi
  while IFS= read -r id; do
    [[ -n "$id" ]] || continue
    state="$(docker inspect --format '{{.State.Status}} {{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' "$id")" || return 1
    if [[ "$state" != 'running healthy' ]]; then
      echo "Database: PostgreSQL container is not healthy ($state)." >&2
      return 1
    fi
  done <<< "$ids"
  echo 'Database: running (healthy)'
}

database_service() {
  local action="$1"
  mkdir -p "$STATE_DIR"
  if [[ "$action" == start || "$action" == restart ]]; then
    create_config
  else
    [[ -f "$CONFIG_FILE" ]] || { echo 'Not initialized. Run ./app.sh start.'; return 1; }
  fi
  load_config
  [[ "$MANAGED_POSTGRES" == true ]] || { echo 'Database is external; manage it separately.' >&2; return 1; }
  command -v docker >/dev/null || { echo 'Install and start Docker first.' >&2; return 1; }
  check_compose_owner
  case "$action" in
    start) remember_compose_owner; compose up -d --wait postgres ;;
    stop) compose stop postgres ;;
    restart) compose restart postgres; compose up -d --wait postgres ;;
    status) compose ps postgres; check_database_health ;;
  esac
}

service_action() {
  local action="$1" target="$2" url
  case "$action:$target" in
    start:api) start_api_service ;;
    restart:api) restart_api_service ;;
    start:console) start_console_service ;;
    restart:console) restart_console_service ;;
    stop:api|stop:console)
      stop_process "$target"
      ;;
    status:api|status:console)
      [[ -f "$CONFIG_FILE" ]] || { echo 'Not initialized. Run ./app.sh start.'; return 1; }
      load_config
      if [[ "$target" == api ]]; then
        url="http://$API_CONNECT_HOST:$MEMORANEXUS_API_PORT/health/ready"
      else
        url="http://$CONSOLE_CONNECT_HOST:$MEMORANEXUS_CONSOLE_PORT$(running_console_base_path)/dashboard"
      fi
      if ! pid_is_ours "$STATE_DIR/$target.pid"; then
        echo "$target: not running"
        return 1
      elif curl --noproxy '*' --silent --fail --location --max-time 5 "$url" >/dev/null && listener_is_ours "$STATE_DIR/$target.pid" "$url"; then
        echo "$target: running (ready)"
      else
        echo "$target: process is running but service is not ready"
        return 1
      fi
      ;;
    start:db|stop:db|restart:db|status:db) database_service "$action" ;;
    *) echo "Unknown service: $target" >&2; return 2 ;;
  esac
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
    elif curl --noproxy '*' --silent --fail --location --max-time 5 "$url" >/dev/null && listener_is_ours "$STATE_DIR/$name.pid" "$url"; then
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
      check_database_health || result=1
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
  help|-h|--help) [[ $# == 1 ]] || { usage; exit 2; }; usage ;;
  start|stop|restart|status)
    [[ $# -le 2 ]] || { usage; exit 2; }
    if [[ $# == 2 ]]; then
      service_action "$1" "$2"
    else
      "$1"
    fi
    ;;
  logs) [[ $# -le 2 ]] || { usage; exit 2; }; logs "${2:-api}" ;;
  *) usage; exit 1 ;;
esac
