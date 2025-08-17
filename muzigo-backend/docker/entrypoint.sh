#!/usr/bin/env bash
set -euo pipefail

wait_for_service() {
  local host="$1" port="$2" name="$3"
  if [[ -z "$host" || -z "$port" ]]; then
    echo "Skip waiting for ${name}: host/port not provided"
    return 0
  fi
  echo "Waiting for ${name} at ${host}:${port} ..."
  python - <<PY
import socket, sys, time
host = "${host}"
port = int("${port}")
name = "${name}"
for i in range(60):
    s = socket.socket()
    try:
        s.settimeout(2.0)
        s.connect((host, port))
        s.close()
        print(f"{name} is ready.")
        sys.exit(0)
    except Exception as e:
        print(f"Still waiting for {name}: {e}")
        time.sleep(2)
print(f"ERROR: Timeout waiting for {name} at {host}:{port}")
sys.exit(1)
PY
}

# Parse DB host/port from DATABASE_URL
DB_HOST=""; DB_PORT=""
if [[ -n "${DATABASE_URL:-}" ]]; then
  py_script='from urllib.parse import urlparse;import os;u=urlparse(os.environ["DATABASE_URL"]);print((u.hostname or ""));print((u.port or 3306))'
  mapfile -t OUT < <(python -c "$py_script")
  DB_HOST="${OUT[0]:-}"
  DB_PORT="${OUT[1]:-}"
fi
wait_for_service "${DB_HOST}" "${DB_PORT}" "MySQL"

# Parse Redis host/port
R_HOST=""; R_PORT=""
if [[ -n "${REDIS_URL:-}" ]]; then
  py_script='from urllib.parse import urlparse;import os;u=urlparse(os.environ["REDIS_URL"]);print((u.hostname or ""));print((u.port or 6379))'
  mapfile -t OUT2 < <(python -c "$py_script")
  R_HOST="${OUT2[0]:-}"
  R_PORT="${OUT2[1]:-}"
fi
wait_for_service "${R_HOST}" "${R_PORT}" "Redis"

# Run migrations (ignore if Alembic not present yet)
if command -v alembic >/dev/null 2>&1; then
  echo "Running Alembic migrations..."
  alembic upgrade head || true
fi

# Start API
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level info 