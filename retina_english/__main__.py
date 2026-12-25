"""Verify, recover or inspect the original edition without modifying it."""
import argparse
import json
from . import extract, english, source
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
sub = p.add_subparsers(required=True, dest="action")
sub.add_parser("restore", help="Extract a verified Portuguese edition to a new directory").add_argument("directory", type=Path)
sub.add_parser("export", help="Convert historical JSON to an English reading copy").add_argument("file", type=Path)
sub.add_parser("verify", help="Verify the original distribution")
a = p.parse_args()
if a.action == "restore":
    a.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    extract(a.directory)
elif a.action == "verify":
    source()
    print("PASS · 9dd0de982c3c0a3a8eed6483c2d0f44106085953")
else:
    print(json.dumps(english(json.loads(a.file.read_bytes()), schema=True), ensure_ascii=False, indent=2))
