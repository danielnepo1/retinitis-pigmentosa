#!/usr/bin/env bash
# Sonda HTTP local sem expor a senha nos argumentos de processos.
set -euo pipefail
: "${RETINA_AUTH:?Carregue o usuário e a senha do console}"
port=${1:-3000}
[[ $port =~ ^[0-9]+$ ]] || exit 1
url="http://127.0.0.1:$port/v2/status"
[[ $(curl --noproxy 127.0.0.1 -sS --max-time 5 -o /dev/null -w '%{http_code}' "$url") == 401 ]] || {
    echo 'Console indisponível ou acesso sem autenticação.' >&2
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
    raise SystemExit("Executor sem pulso recente.")
print("OK · versão", d["version"], "· executor ativo · campanhas", len(d["campaigns"]))
'
