"""Verify, recover or inspect the original edition without modifying it."""
import argparse
import json
import sys
from . import extract, english
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
sub = p.add_subparsers(required=True, dest="action")
sub.add_parser("restore", help="Extract a verified Portuguese edition to a new directory").add_argument("directory", type=Path)
export = sub.add_parser("export", help="Convert project JSON to an English reading copy")
export.add_argument("file", type=Path)
export.add_argument("--schema", choices=("english", "legacy"), default="english")
sub.add_parser("verify", help="Verify the original distribution")
a = p.parse_args()
if a.action == "restore":
    a.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    extract(a.directory)
elif a.action == "verify":
    from .audit import verify
    verify()
elif a.schema == "legacy":
    sys.stdout.buffer.write(a.file.read_bytes())
else:
    print(json.dumps(english(json.loads(a.file.read_bytes()), schema=True), ensure_ascii=False, indent=2))
