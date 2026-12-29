"""C3-R1. Reconstruct aggregate reference geometry from the exact external GEO release."""
import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from . import DATA, DOCS

SOFT = "GSE203481_family.soft.gz"
CPM = "GSE203481_sc_Cone_RNAseq_CPM_for_GEO.csv.gz"
SOURCE = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE203nnn/GSE203481/"
FILES = {
    SOFT: ("soft", "f98d47097d3552c62e5e2eb3f16c62fcea97fb5cfcfd94dd022ee1cde0d381d5"),
    CPM: ("suppl", "ba0dc8c3f9c6fe1719cf18d0a0da8fc14a3810bc810ca61090ec2279c3ced07d"),
}
IDS = {"Gnat2": "14686", "Cnga3": "12790", "Pde6c": "110855", "Opn1mw": "14539", "Opn1sw": "12057"}
REGIONS = ("inferior", "superior")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def samples(lines):
    selected, seen = {}, set()
    body = lines.split("^SAMPLE = ")
    require("^SERIES = GSE203481\n" in body[0], "Wrong series")
    for block in body[1:]:
        fields = defaultdict(list)
        gsm, *other = block.splitlines()
        for row in other:
            key, _, value = row.partition(" = ")
            fields[key].append(value)
        require(gsm not in seen and fields["!Sample_geo_accession"] == [gsm], "Repeated or incorrect GSM")
        seen.add(gsm)
        traits = fields["!Sample_characteristics_ch1"]
        if "age: post natal day 21" not in traits:
            continue
        title, = fields["!Sample_title"]
        match = re.fullmatch(r"(P21_ctrl_(inf|sup)_\d+) \[Single cone cell RNA-seq\]", title)
        require(match and match[1] not in selected, "Invalid or repeated P21 title")
        region = REGIONS[match[2] == "sup"]
        require(sorted(traits) == sorted([f"tissue: {region}-cone", "age: post natal day 21",
                                          "strain: C57BL/6", "genotype: Trb2Cre-het:Ai6"])
                and fields["!Sample_source_name_ch1"] == ["P21 single cone"]
                and fields["!Sample_taxid_ch1"] == ["10088"]
                and fields["!Sample_platform_id"] == ["GPL32277"]
                and "SMART-Seq v4" in " ".join(fields["!Sample_extract_protocol_ch1"])
                and "(CPM)" in " ".join(fields["!Sample_data_processing"]), "Unresolved P21 design")
        selected[match[1]] = region
    require(set(seen) == set(re.findall(r"!Series_sample_id = (GSM\d+)", body[0])), "Incomplete SOFT")
    return selected, len(seen)


def extract(rows, selected):
    header = next(rows)
    require(header[:2] == ["GeneId", "Symbol"] and len(header) == len(set(header))
            and set(selected) == {c for c in header if c.startswith("P21_")}, "Column mismatch")
    indices = [header.index(c) for c in selected]
    values = {}
    for row in rows:
        require(len(row) == len(header), "Ragged CSV")
        gid, symbol = row[:2]
        if symbol in IDS or gid in IDS.values():
            require(IDS.get(symbol) == gid and symbol not in values, "Ambiguous gene")
            xs = [float(row[i]) for i in indices]
            require(all(math.isfinite(x) and x >= 0 for x in xs), "Invalid CPM")
            values[symbol] = xs
    require(values.keys() == IDS.keys(), "Missing gene")
    groups = {r: [] for r in REGIONS}
    for i, region in enumerate(selected.values()):
        groups[region].append(tuple(values[g][i] for g in IDS))
    require(all(groups.values()), "Missing region")
    return groups, len(header) - 2


def log_ratio(g, c, p):
    require(all(math.isfinite(x) and x > 0 for x in (g, c, p)), "Nonpositive or nonfinite mean")
    return math.log2(g) - (math.log2(c) + math.log2(p)) / 2


def extrema(a, b):
    """Clear the positive denominators in 2 ln(2) L'. Quadratic terms cancel."""
    g, c, p = a
    u, v, z = (y - x for x, y in zip(a, b, strict=True))
    intercept = 2*u*c*p - v*g*p - z*g*c
    slope = u*(v*p + z*c) - 2*v*z*g
    weights = [0., 1.]
    if slope and 0 < (root := -intercept/slope) < 1:
        weights.append(root)
    points = [(log_ratio(*(x*(1-w) + y*w for x, y in zip(a, b))), w) for w in weights]
    low, high = min(points), max(points)
    return dict(min=low[0], max=high[0], w_min=low[1], w_max=high[1], span=high[0]-low[0],
                interior=weights[2:])


def grid(a, b):
    """Independent direct-ratio calculation, avoiding the derivative and sum of logs."""
    def value(i):
        g, c, p = ((100000-i)*x + i*y for x, y in zip(a, b))
        return math.log(g / math.sqrt(c*p), 2)
    xs = [value(i) for i in range(100001)]
    return dict(points=len(xs), min=min(xs), max=max(xs), span=max(xs)-min(xs))


def means(cells):
    return [fmean(x) for x in list(zip(*cells, strict=True))[:3]]


def strata(groups):
    pieces = {}
    for r, cells in groups.items():
        n = len(cells)//2
        if not n or len(cells) % 2 or any(m+s == 0 for *_, m, s in cells):
            return {"status": "unavailable split"}
        ranked = sorted((m/(m+s), outcomes) for *outcomes, m, s in cells)
        if ranked[n-1][0] == ranked[n][0]:
            return {"status": "tied boundary"}
        for label, chunk in (("low", ranked[:n]), ("high", ranked[n:])):
            avg = means([row for _, row in chunk])
            if min(avg) <= 0:
                return {"status": "nonpositive pooled mean"}
            pieces[r+"_"+label] = dict(cells=n, means=avg, L=log_ratio(*avg))
    edges = [extrema(a["means"], b["means"]) for a, b in itertools.combinations(pieces.values(), 2)]
    lo, hi = min(e["min"] for e in edges), max(e["max"] for e in edges)
    return dict(status="available", groups=pieces, min=lo, max=hi, span=hi-lo)


def analyze(folder):
    files = []
    for name, (section, checksum) in FILES.items():
        path = folder / name
        require(sha(path) == checksum, "Unexpected GEO bytes")
        files.append(dict(url=SOURCE+section+"/"+name, bytes=path.stat().st_size, sha256=checksum))
    with gzip.open(folder/SOFT, "rt") as stream:
        selected, total = samples(stream.read())
    with gzip.open(folder/CPM, "rt", newline="") as stream:
        groups, width = extract(csv.reader(stream), selected)
    regional = {r: dict(cells=len(rows), means=means(rows),
                        zeros=dict(zip(IDS, (col.count(0) for col in zip(*rows)))), missing=0)
                for r, rows in groups.items()}
    a, b = [regional[r]["means"] for r in REGIONS]
    bounds, check = extrema(a, b), grid(a, b)
    require(all(abs(check[k]-bounds[k]) < 1e-9 for k in ("min", "max", "span")), "Grid disagrees")
    spans = [extrema(means(rows[:i]+rows[i+1:]), other)["span"]
             for rows, other in zip(groups.values(), (b, a)) for i in range(len(rows))]
    reference = DATA / "selectivity.json"
    s = json.loads(reference.read_bytes())["scores"]["primary"]["cone"]
    return dict(study="C3-R1", version=1, level="F2", clinical_n=0, eligible=False,
                protocol_sha256=sha(DOCS/"cycle3/REGIONAL_PROTOCOL.md"), inputs=files,
                unit="P21 control cone, SMART-Seq v4 CPM", animal_n=None, SOFT_samples=total,
                CPM_columns=width, genes=list(IDS)[:3], gene_ids=IDS, regions=regional,
                extrema=bounds, grid=check, omit_cell_range=[min(spans), max(spans)],
                opsin_strata=strata(groups), scale_only=dict(reference_sha256=sha(reference),
                cone_S=s, fraction=bounds["span"]/abs(s)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    print(json.dumps(analyze(cli.parse_args().folder), indent=2, allow_nan=False))
