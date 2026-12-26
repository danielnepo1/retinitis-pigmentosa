#!/usr/bin/env python3
"""Recompute numbers stated in prose from the tables that support them.

Standard library only. Reads files, writes nothing, needs no network.

    python3 .claude/tools/retina_claims.py            # check every registered claim
    python3 .claude/tools/retina_claims.py --json     # same, machine readable
    python3 .claude/tools/retina_claims.py --peek data/studies.csv

The registry is .claude/tools/claims.json. Each entry names a document, a
regular expression whose first group captures the stated number, and a
computation over one or more tables. Exit status is 1 when any claim is
MISMATCH or UNTRACEABLE, so the script can gate a review.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = Path(__file__).with_name("claims.json")
WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}

csv.field_size_limit(sys.maxsize)


def table(path):
    file = ROOT / path
    delimiter = "\t" if file.suffix == ".tsv" else ","
    with file.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle, delimiter=delimiter)


def keep(row, where):
    return all(row.get(column, "") == value for column, value in (where or {}).items())


def values(source):
    """A source is [path, column] or [path, column, {filter_column: value}]."""
    path, columns, *rest = source
    where = rest[0] if rest else None
    names = columns if isinstance(columns, list) else [columns]
    for row in table(path):
        if keep(row, where):
            key = tuple(row[name].strip() for name in names)
            if all(key):
                yield key


def compute(spec):
    op = spec["op"]
    if op == "rows":
        return sum(1 for row in table(spec["path"]) if keep(row, spec.get("where")))
    if op == "distinct":
        return len({key for source in spec["sources"] for key in values(source)})
    if op == "added":
        base = set(values(spec["base"]))
        return len({key for source in spec["sources"] for key in values(source)} - base)
    if op == "json":
        node = json.loads((ROOT / spec["path"]).read_text(encoding="utf-8"))
        for key in spec["key"]:
            node = node[key]
        return node
    raise ValueError(f"Unknown op {op!r}")


def stated(entry):
    """Return (number, line) for the first match, or (None, None)."""
    doc = ROOT / entry["doc"]
    if doc.suffix == ".json":
        return compute({"op": "json", "path": entry["doc"], "key": entry["key"]}), None
    text = doc.read_text(encoding="utf-8")
    match = re.search(entry["pattern"], text, re.IGNORECASE)
    if not match:
        return None, None
    raw = match.group(1).lower()
    number = WORDS[raw] if raw in WORDS else int(raw.replace(",", "").replace(".", ""))
    return number, text.count("\n", 0, match.start(1)) + 1


def check():
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    for entry in registry["claims"]:
        result = dict(id=entry["id"], doc=entry["doc"], line=None, stated=None,
                      recomputed=None, source=entry.get("source", ""), status="")
        try:
            result["stated"], result["line"] = stated(entry)
            result["recomputed"] = compute(entry["compute"])
        except (OSError, KeyError, ValueError) as error:
            result["status"] = f"UNTRACEABLE ({type(error).__name__}: {error})"
        else:
            if result["stated"] is None:
                result["status"] = "UNTRACEABLE (pattern not found in document)"
            else:
                result["status"] = "MATCH" if result["stated"] == result["recomputed"] else "MISMATCH"
        yield result


def peek(path, limit=12):
    rows = list(table(path))
    print(f"{path}: {len(rows)} data rows")
    for column in rows[0] if rows else []:
        counts = Counter(row[column] for row in rows)
        head = f"  {column}: {len(counts)} distinct"
        if len(counts) <= limit:
            head += "  " + ", ".join(f"{value or '∅'}={n}" for value, n in counts.most_common())
        print(head)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    parser.add_argument("--peek", metavar="TABLE", help="describe one table and exit")
    parser.add_argument("--root", type=Path, help="check another checkout instead of this one")
    args = parser.parse_args()
    if args.root:
        global ROOT
        ROOT = args.root.resolve()
    if args.peek:
        peek(args.peek)
        return 0
    results = list(check())
    if args.json:
        json.dump(results, sys.stdout, indent=2, ensure_ascii=False)
        print()
    else:
        for r in results:
            where = f"{r['doc']}:{r['line']}" if r["line"] else r["doc"]
            print(f"{r['status']:<10.10} {r['id']:<28} stated={r['stated']} recomputed={r['recomputed']}  {where}")
            if not r["status"].startswith("MATCH"):
                print(f"           {r['status']}  source: {r['source']}")
    bad = [r for r in results if r["status"] != "MATCH"]
    print(f"{len(results) - len(bad)} of {len(results)} claims match", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
