#!/usr/bin/env bash
# Probe the local HTTP server without exposing credentials in process arguments.
set -euo pipefail
: "${RETINA_AUTH:?Load the console username and password}"
port=${1:-3000}
[[ $port =~ ^[0-9]+$ ]] || exit 1
url="http://127.0.0.1:$port/v2/status"
[[ $(curl --noproxy 127.0.0.1 -sS --max-time 5 -o /dev/null -w '%{http_code}' "$url") == 401 ]] || {
    echo 'Console unavailable or accessible without authentication.' >&2
    exit 1
}
token=$(printf '%s' "$RETINA_AUTH" | base64 -w0)
unset RETINA_AUTH
printf 'Authorization: Basic %s\n' "$token" |
    curl --noproxy 127.0.0.1 -fsS --max-time 5 -H @- "$url" |
    /usr/bin/python3 -I -c '
import json, sys
d = json.load(sys.stdin)
if d["online"] is not True:
    raise SystemExit("No recent worker heartbeat.")
print("OK · version", d["version"], "· worker online · campaigns", len(d["campaigns"]))
'
