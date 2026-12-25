#!/usr/bin/env bash
# GNU/Linux. Run as the retina user from the project root with services stopped.
set -euo pipefail
umask 077
fail() { printf '%s\n' "$*" >&2; exit 1; }
[[ $# == 3 && ( $1 == save || $1 == restore ) ]] || fail 'Usage: snapshot.sh save|restore STATE_DIRECTORY BACKUP'
root=$(realpath -e "$2")
live=$root/live
backup=$(realpath -m "$3")
python=${PYTHON:-.venv/bin/python}
[[ $EUID != 0 && -L $live && -d $live && -d retina_campaigns ]] || fail 'Check the user, working directory and live symlink.'
[[ $backup != "$root" && $backup != "$root/"* ]] || fail 'Keep the backup outside the state directory.'
if [[ -d /run/systemd/system ]] && systemctl is-active --quiet retina-web.service retina-worker.service; then
    fail 'Stop the interface and worker before backup or restore.'
fi
exec 9>"$root/snapshot.lock"
flock -n 9 || fail 'Another backup or restore is in progress.'
exec 8>"$live/worker.lock"
flock -n 8 || fail 'The worker is active.'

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
        raise SystemExit("Corrupt SQLite database")
    db.execute("SELECT count(*) FROM campaigns").fetchone()
s = Store(path)
for entry in s.listing():
    for trial in s.get(entry["id"])["trials"]:
        if read(trial["run_id"], path/"checkpoints")["sha256"] != trial["sha256"]:
            raise SystemExit("Checkpoint and measurement do not match")
for name in ("checkpoints", "legacy"):
    for file in (path/name).glob("*.json"):
        read(file.stem, file.parent)
PY
}
checksums() {
    (cd "$1" && find . -type f ! -path ./SHA256SUMS -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum)
}
regular() {
    [[ -z $(find "$1" ! -type d ! -type f -print -quit) ]] || fail 'Only regular files and directories are accepted.'
}
if [[ $1 == save ]]; then
    [[ -f $live/campaigns.db && ! -e $backup ]] || fail 'Database missing or backup already exists.'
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
    printf 'Verified backup at %s\n' "$backup"
else
    [[ -f $backup/campaigns.db && -f $backup/SHA256SUMS ]] || fail 'Incomplete backup.'
    regular "$backup"
    stage=$(mktemp -d "$root/generation-XXXXXXXX")
    cp -a "$backup/." "$stage/"
    checksums "$stage" | cmp - "$stage/SHA256SUMS"
    unlink "$stage/SHA256SUMS"
    verify "$stage"
    # Temporary and final links share a filesystem.
    printf 'Previous generation preserved at %s\n' "$(realpath -e "$live")"
    ln -s "$stage" "$stage.link"
    mv -Tf "$stage.link" "$live"
    printf 'Verified restore at %s\n' "$stage"
fi
