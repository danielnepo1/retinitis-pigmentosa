#!/usr/bin/env bash
# GNU/Linux. Executar como usuário retina, na raiz do projeto, com os serviços parados.
set -euo pipefail
umask 077
fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $# == 3 && ( $1 == save || $1 == restore ) ]] || fail 'Uso: snapshot.sh save|restore DIRETORIO_DE_ESTADO COPIA'
root=$(realpath -e "$2")
live=$root/live
backup=$(realpath -m "$3")
python=${PYTHON:-.venv/bin/python}
[[ $EUID != 0 && -L $live && -d $live && -d retina_campaigns ]] || fail 'Verifique usuário, diretório de trabalho e link live.'
[[ $backup != "$root" && $backup != "$root/"* ]] || fail 'Use uma cópia externa ao diretório de estado.'
if [[ -d /run/systemd/system ]] && systemctl is-active --quiet retina-web.service retina-worker.service; then
    fail 'Pare a interface e o executor antes da cópia ou restauração.'
fi
exec 9>"$root/snapshot.lock"
flock -n 9 || fail 'Outro procedimento de cópia ou restauração está em andamento.'
exec 8>"$live/worker.lock"
flock -n 8 || fail 'O executor está em atividade.'

verify() {
    "$python" -B - "$1" <<'PY'
from pathlib import Path
import sqlite3
import sys

from retina_campaigns.store import Store
from retina_lab.core.scheduler import read

path = Path(sys.argv[1])
with sqlite3.connect((path/"campaigns.db").as_uri() + "?mode=ro", uri=True) as db:
    if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
        raise SystemExit("SQLite corrompido")
    db.execute("SELECT count(*) FROM campaigns").fetchone()
s = Store(path)
for entry in s.listing():
    for trial in s.get(entry["id"])["trials"]:
        if read(trial["run_id"], path/"checkpoints")["sha256"] != trial["sha256"]:
            raise SystemExit("Checkpoint inconsistente com a medição")
for name in ("checkpoints", "legacy"):
    for file in (path/name).glob("*.json"):
        read(file.stem, file.parent)
PY
}
checksums() {
    (cd "$1" && find . -type f ! -path ./SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum)
}
regular() {
    [[ -z $(find "$1" ! -type d ! -type f -print -quit) ]] || fail 'Apenas arquivos comuns e pastas são aceitos.'
}
if [[ $1 == save ]]; then
    [[ -f $live/campaigns.db && ! -e $backup ]] || fail 'Banco ausente ou cópia já existente.'
    stage=$(mktemp -d "$(dirname "$backup")/.retina-XXXXXXXX")
    "$python" -B -m retina_campaigns --home "$live" backup "$stage/campaigns.db"
    for name in checkpoints legacy; do
        if [[ -d $live/$name ]]; then
            regular "$live/$name"
            cp -a "$live/$name" "$stage/"
        fi
    done
    verify "$stage"
    checksums "$stage" > "$stage/SHA256SUMS"
    mv -T -- "$stage" "$backup"
    printf 'Cópia conferida em %s\n' "$backup"
else
    [[ -f $backup/campaigns.db && -f $backup/SHA256SUMS ]] || fail 'Cópia incompleta.'
    regular "$backup"
    stage=$(mktemp -d "$root/generation-XXXXXXXX")
    cp -a "$backup/." "$stage/"
    checksums "$stage" | cmp - "$stage/SHA256SUMS"
    unlink "$stage/SHA256SUMS"
    verify "$stage"
    # O link temporário e o definitivo ficam no mesmo sistema de arquivos.
    printf 'Geração anterior preservada em %s\n' "$(realpath -e "$live")"
    ln -s "$stage" "$stage.link"
    mv -Tf "$stage.link" "$live"
    printf 'Restauração verificada em %s\n' "$stage"
fi
