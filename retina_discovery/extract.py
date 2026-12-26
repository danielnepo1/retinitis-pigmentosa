"""Read public GEO counts outside Git. Keep library scores in memory."""

import csv
import gzip
from hashlib import sha256
from io import StringIO
from pathlib import Path

from retina_matrix.validation import check
from .transfer import TRAIN, TEST, libraries, panel

GENES = {
    "ENSMUSG00000034837": "Gnat1", "ENSMUSG00000067220": "Cnga1",
    "ENSMUSG00000024575": "Pde6a", "ENSMUSG00000009108": "Gnat2",
    "ENSMUSG00000026114": "Cnga3", "ENSMUSG00000024992": "Pde6c",
}
EXCLUDED = ["G764.03_B6_GSK", "G764.04_B6_GSK", "G764.05_B6_GSK",
            "G764.09_rd10_GSK", "G764.10_rd10_GSK", "G764.11_rd10_GSK"]


RECEIPTS = {
    TRAIN: "c23b941a43cbafd45c6b7bddffb7b06adfae18d7d4826c47f6238b6b9e33a030",
    TEST: "34a179c6410fa449e28acb3ca55f82d6d0f81b00a5f6a0dfdcc7eae7287af26f",
}


def extract(series, path):
    selected = libraries(series)
    raw = Path(path).read_bytes()
    check(sha256(raw).hexdigest() == RECEIPTS[series], "Unexpected GEO release")
    lines = StringIO(gzip.decompress(raw).decode("utf-8-sig"))
    delim = "\t" if "\t" in lines.readline() else ","
    lines.seek(0)
    rows = csv.reader(lines, delimiter=delim)
    header = next(rows)
    if series == TEST:
        # Library IDs in GEO precede the sequencing run suffix in the count file.
        header = [name.partition("_")[0] for name in header]
    columns = header[1:]
    expected = selected + (EXCLUDED if series == TRAIN else [])
    check(sorted(columns) == sorted(expected), "Unexpected library header")
    counts = {name: {} for name in selected}
    positions = {name: header.index(name) for name in selected}
    found = set()
    for row in rows:
        check(len(row) == len(header), "Malformed row")
        gene_id, dot, version = row[0].partition(".")
        if dot and (gene_id not in GENES or not version.isdecimal()):
            continue
        gene = GENES.get(gene_id, gene_id)
        if gene not in GENES.values():
            continue
        check(gene not in found, "Duplicate marker")
        found.add(gene)
        for name, i in positions.items():
            check(row[i].isascii() and row[i].isdecimal(), "Invalid count")
            counts[name][gene] = int(row[i])
    return dict(series=series, source_sha256=sha256(raw).hexdigest(),
                ratios={lib: panel(c) for lib, c in counts.items()})
