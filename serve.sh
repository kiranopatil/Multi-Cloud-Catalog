#!/usr/bin/env bash
# Control script for the multi-cloud catalog static site.
#   ./serve.sh start|stop|restart|status
#   PORT=9000 ./serve.sh start
set -uo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SITE="$DIR/site"
PORT="${PORT:-8080}"
PIDFILE="$DIR/.serve.pid"
LOG="$DIR/serve.log"

bind_addr() {
    echo "0.0.0.0"
}

is_running() {
    [[ -f $PIDFILE ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null
}

start() {
    if is_running; then
        echo "already running (pid $(cat "$PIDFILE")) on port $PORT"
        return 0
    fi
    if [[ ! -f $SITE/index.html ]]; then
        echo "site/ not built — run: python3 build_site.py" >&2
        return 1
    fi
    if ss -tln 2>/dev/null | grep -q ":$PORT "; then
        echo "port $PORT is already in use by another process" >&2
        ss -tlnp 2>/dev/null | grep ":$PORT " >&2
        return 1
    fi
    ( cd "$SITE" && setsid nohup python3 -m http.server "$PORT" --bind "$(bind_addr)" \
        >"$LOG" 2>&1 </dev/null & echo $! >"$PIDFILE" )
    sleep 1
    if is_running; then
        echo "started (pid $(cat "$PIDFILE"))"
        show_urls
    else
        echo "failed to start; see $LOG" >&2
        return 1
    fi
}

stop() {
    if is_running; then
        kill "$(cat "$PIDFILE")" 2>/dev/null
        sleep 0.5
        echo "stopped"
    elif ss -tln 2>/dev/null | grep -q ":$PORT "; then
        # port taken by an instance we did not start
        pkill -f "python3 -m http.server $PORT" 2>/dev/null && sleep 0.5
        echo "stopped (untracked process)"
    else
        echo "not running"
    fi
    rm -f "$PIDFILE"
}

status() {
    if is_running; then
        echo "running (pid $(cat "$PIDFILE")) on port $PORT"
        show_urls
    else
        echo "not running"
        return 1
    fi
}

show_urls() {
    echo "  local   http://127.0.0.1:$PORT/"
    for ip in $(ip -4 -o addr show scope global 2>/dev/null \
                | awk '$2 !~ /^(docker|br-|veth|virbr|tun|wg)/ {print $4}' | cut -d/ -f1); do
        echo "  network http://$ip:$PORT/"
    done
    echo "  log     $LOG"
}

case "${1:-start}" in
    start)   start ;;
    stop)    stop ;;
    restart) stop; sleep 0.3; start ;;
    status)  status ;;
    *)       echo "usage: $0 start|stop|restart|status" >&2; exit 2 ;;
esac
