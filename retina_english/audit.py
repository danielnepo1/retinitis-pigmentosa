"""Compare frozen tables with their English edition, without network access."""

import csv
import json
import re
from itertools import zip_longest
from hashlib import sha256

from . import ROOT, catalog, source

NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[Ee][+-]?\d+)?")
IDENTITY = frozenset("pmid pmids nct doi url uid id sha256 gene simbolo variante variant symbol hgnc inchikey".split())


def compare(original, current, delimiter=","):
    """Lock row order, numeric literals, keys and multi-value fields."""
    with original.open(encoding="utf-8-sig", newline="") as a, current.open(
        encoding="utf-8-sig", newline=""
    ) as b:
        old, new = (csv.reader(file, delimiter=delimiter) for file in (a, b))
        headings, translated = next(old), next(new)
        width = len(headings)
        if len(translated) != width or len(set(translated)) != width:
            raise ValueError(f"Column mismatch in {current}")
        keys = {i for i, h in enumerate(headings) if h.lower() in IDENTITY}
        if original.name == "arestas.csv":
            keys.update((headings.index("origem"), headings.index("destino")))
        observed = [{} for _ in headings]
        count = 0
        for index, (x, y) in enumerate(zip_longest(old, new), 2):
            if x is None or y is None or len(x) != width or len(y) != width:
                raise ValueError(f"Shape mismatch in {current} at row {index}")
            for j, (before, after) in enumerate(zip(x, y)):
                if before != after and (
                    j in keys or NUMBER.fullmatch(before) or NUMBER.fullmatch(after)
                    or before.count("|") != after.count("|") or bool(before) != bool(after)
                ):
                    raise ValueError(f"Changed value in {current} at row {index}, {headings[j]}")
                if observed[j].setdefault(after, before) != before:
                    raise ValueError(f"Collapsed labels in {current} at row {index}, {headings[j]}")
            count += 1
        return count


def verify():
    root = source()
    paths = catalog("paths")
    tables = rows = 0
    for original in sorted(root.rglob("*")):
        if not original.is_file():
            continue
        name = original.relative_to(root).as_posix()
        target = ROOT / paths.get(name, name)
        if not target.is_file() or not target.resolve().is_relative_to(ROOT):
            raise ValueError(f"Missing English counterpart for {name}")
        # File-size and digest manifests are independently checked by the phase verifiers.
        if original.suffix in (".csv", ".tsv") and target.name != "integrity.csv":
            rows += compare(original, target, "\t" if original.suffix == ".tsv" else ",")
            tables += 1
    from retina_discovery.revision import updates

    receipt = ROOT / "migration/edition.sha256"
    files = {}
    for entry in receipt.read_text().splitlines():
        digest, name = entry.split("  ", 1)
        files[name] = digest
    files.update(updates())
    for name, digest in files.items():
        item = ROOT / name
        if not item.resolve().is_relative_to(ROOT) or sha256(item.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Edition checksum mismatch for {name}")
    print(json.dumps({"status": "PASS", "tables": tables, "rows": rows}))
