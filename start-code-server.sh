#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="${CODE_SERVER_ROOT:-$(pwd)}"
LOG_DIR="$ROOT_DIR/logs"
LOG_FILE="$LOG_DIR/code-server.log"
FRPC_LOG="$LOG_DIR/frpc.log"
PORT="${CODE_SERVER_PORT:-19001}"
HOST="${CODE_SERVER_HOST:-0.0.0.0}"
CODE_SERVER_BIN="/usr/local/bin/code-server"
FRPC_BIN="$ROOT_DIR/tools/frp/frpc"
FRPC_CONFIG="$ROOT_DIR/tools/frp/frpc.ini"
FRP_SERVER="ha.wwszxc.tax"
FRP_REMOTE_PORT="16692"

mkdir -p "$LOG_DIR"

echo "=========================================="
echo "Starting code-server with FRP tunnel"
echo "=========================================="

# Stop existing code-server
echo "Checking for existing code-server processes..."
if pids="$(pgrep -f "code-server.*$PORT" || true)"; then
  if [ -n "$pids" ]; then
    echo "Found existing code-server on port $PORT, killing PIDs: $pids"
    kill $pids 2>/dev/null || true
    sleep 2
  fi
fi

# Stop existing frpc
echo "Checking for existing frpc processes..."
if pids="$(pgrep -f "frpc.*frpc.ini" || true)"; then
  if [ -n "$pids" ]; then
    echo "Found existing frpc, killing PIDs: $pids"
    kill $pids 2>/dev/null || true
    sleep 2
  fi
fi

# Start code-server
echo ""
echo "Starting code-server..."
nohup env -i \
  HOME="${HOME:-/root}" \
  PATH="${PATH:-/usr/local/bin:/usr/bin:/bin}" \
  SHELL="${SHELL:-/bin/bash}" \
  LANG="${LANG:-en_US.UTF-8}" \
  LC_ALL="${LC_ALL:-en_US.UTF-8}" \
  "$CODE_SERVER_BIN" \
  --bind-addr "$HOST:$PORT" \
  --auth none \
  "$ROOT_DIR" \
  >"$LOG_FILE" 2>&1 &

CODE_SERVER_PID=$!
sleep 3

# Start frpc
echo "Starting frp tunnel..."
if [ -f "$FRPC_BIN" ] && [ -f "$FRPC_CONFIG" ]; then
  nohup "$FRPC_BIN" -c "$FRPC_CONFIG" >"$FRPC_LOG" 2>&1 &
  FRPC_PID=$!
  sleep 3
else
  echo "⚠ FRP client not found, skipping tunnel"
  FRPC_PID=""
fi

# Check status
echo ""
echo "=========================================="
echo "Service Status"
echo "=========================================="

if curl -s http://localhost:$PORT > /dev/null 2>&1; then
  echo "✓ code-server started (PID: $CODE_SERVER_PID)"
  echo "  └─ Local:  http://localhost:$PORT"
  echo "  └─ LAN:    http://$(hostname -I | awk '{print $1}'):$PORT"
else
  echo "✗ code-server not responding"
fi

if [ -n "$FRPC_PID" ] && kill -0 $FRPC_PID 2>/dev/null; then
  echo "✓ frp tunnel started (PID: $FRPC_PID)"
  echo "  └─ Public: http://$FRP_SERVER:$FRP_REMOTE_PORT"
else
  echo "✗ frp tunnel not running"
fi

echo ""
echo "Logs:"
echo "  code-server: $LOG_FILE"
if [ -n "$FRPC_PID" ]; then
  echo "  frpc:        $FRPC_LOG"
fi
echo "=========================================="
