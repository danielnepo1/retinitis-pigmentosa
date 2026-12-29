"""C3-R1 independent arithmetic check using rational CPM and projected mixtures."""

import argparse
import csv
import gzip
import hashlib
import itertools
import json
import math
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/discovery"
ORIGINALS = {
    "GSE203481_family.soft.gz": "f98d47097d3552c62e5e2eb3f16c62fcea97fb5cfcfd94dd022ee1cde0d381d5",
    "GSE203481_sc_Cone_RNAseq_CPM_for_GEO.csv.gz":
        "ba0dc8c3f9c6fe1719cf18d0a0da8fc14a3810bc810ca61090ec2279c3ced07d",
}
GENES = dict(Gnat2="14686", Cnga3="12790", Pde6c="110855", Opn1mw="14539", Opn1sw="12057")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(soft, cpm):
    """Select from age annotations, verify title and match the complete RNA inventory."""
    with gzip.open(soft, "rt") as source:
        records = source.read().split("^SAMPLE = ")[1:]
    rna, selected = [], {"inferior": [], "superior": []}
    require(len(records) == len({r.splitlines()[0] for r in records}) == 438, "SOFT sample set")
    for record in records:
        lines = record.splitlines()
        title, = [s.removeprefix("!Sample_title = ") for s in lines if s.startswith("!Sample_title = ")]
        label = title.split()[0]
        if "!Sample_library_strategy = RNA-Seq" in lines:
            rna.append(label)
        if "!Sample_characteristics_ch1 = age: post natal day 21" not in lines:
            require(not label.startswith("P21"), "P21 title without P21 age")
            continue
        tissue, = [z for z in selected if f"!Sample_characteristics_ch1 = tissue: {z}-cone" in lines]
        require(re.fullmatch(rf"P21_ctrl_{tissue[:3]}_\d+ \[Single cone cell RNA-seq\]", title),
                "P21 identity mismatch")
        for value in ("library_strategy = RNA-Seq", "library_source = transcriptomic single cell",
                      "source_name_ch1 = P21 single cone", "organism_ch1 = Mus",
                      "characteristics_ch1 = genotype: Trb2Cre-het:Ai6",
                      "characteristics_ch1 = strain: C57BL/6", "platform_id = GPL32277",
                      "data_processing = Assembly: mm10"):
            require("!Sample_" + value in lines, "P21 metadata mismatch")
        require("SMART-Seq v4" in record and "(CPM)" in record, "Unexpected assay")
        selected[tissue].append(label)
    rows = {}
    with gzip.open(cpm, "rt", newline="") as source:
        table = csv.reader(source)
        header = next(table)
        require(header[:2] == ["GeneId", "Symbol"] and header[2:] == rna
                and len(set(rna)) == len(rna) == 430, "RNA inventory mismatch")
        for row in table:
            require(len(row) == len(header), "Incomplete CSV row")
            gene_id, gene = row[:2]
            if gene_id in GENES.values() or gene in GENES:
                require(GENES.get(gene) == gene_id and gene not in rows, "Ambiguous feature")
                rows[gene] = dict(zip(rna, row[2:], strict=True))
    require(rows.keys() == GENES.keys(), "Missing feature")
    pools = {region: [tuple(Fraction(rows[g][col]) for g in GENES) for col in labels]
             for region, labels in selected.items()}
    for cells in pools.values():
        require(len(cells) == 24 and all(min(cell) >= 0 for cell in cells), "Invalid P21 observations")
    return pools


def mean(cells):
    values = tuple(sum(v) / len(cells) for v in list(zip(*cells, strict=True))[:3])
    require(min(values) > 0, "Nonpositive panel mean")
    return values


def product(point):
    g, c, p = point
    return c * p / (g * g)


def score(q):
    return -math.log2(float(q)) / 2


def critical(a, b):
    """Normalize by Gnat2 before optimization. Return any interior product extremum."""
    x, y = a[1] / a[0], a[2] / a[0]
    dx, dy = b[1] / b[0] - x, b[2] / b[0] - y
    if dx * dy:
        t = -(x * dy + y * dx) / (2 * dx * dy)
        if 0 < t < 1:
            # Projected weights are proportional to raw weights times Gnat2.
            w = (t / b[0]) / ((1 - t) / a[0] + t / b[0])
            return {w: (x + dx * t) * (y + dy * t)}
    return {}


def span(points):
    # Positive planar xy has no interior critical point. A polygon edge lies
    # on a segment between projected inputs, so every extremum is covered.
    values = list(map(product, points))
    for a, b in itertools.combinations(points, 2):
        values.extend(critical(a, b).values())
    return dict(min=score(max(values)), max=score(min(values)),
                span=score(min(values) / max(values)))


def grid(a, b):
    (x, y, z), (u, v, t) = [tuple(map(float, point)) for point in (a, b)]
    values = []
    for i in range(100001):
        j = 100000 - i
        ratio = (j * x + i * u) / math.sqrt((j * y + i * v) * (j * z + i * t))
        values.append(math.log(ratio) / math.log(2))
    return dict(points=len(values), min=min(values), max=max(values), span=max(values) - min(values))


def calculate(pools):
    regions, groups, profiles, deleted = {}, {}, [], []
    a, b = map(mean, pools.values())
    for region, cells in pools.items():
        zeros = {g: col.count(0) for g, col in zip(GENES, zip(*cells), strict=True)}
        regions[region] = dict(cells=len(cells), zeros=zeros, missing=0, means=list(map(float, mean(cells))))
        other = b if region == "inferior" else a
        for i in range(len(cells)):
            deleted.append(span([other, mean(cells[:i] + cells[i + 1:])])["span"])
        ranked = sorted((row[3] / (row[3] + row[4]), row) for row in cells)
        require(ranked[11][0] < ranked[12][0], "Tied opsin boundary")
        for name, half in (("low", ranked[:12]), ("high", ranked[12:])):
            profile = mean([row for _, row in half])
            profiles.append(profile)
            groups[f"{region}_{name}"] = dict(cells=len(half), means=list(map(float, profile)),
                                              L=score(product(profile)))
    roots = critical(a, b)
    ratios = {0: product(a), 1: product(b), **roots}
    extrema = dict(**span([a, b]), interior=list(map(float, roots)),
                   w_min=float(max(ratios, key=ratios.get)), w_max=float(min(ratios, key=ratios.get)))
    return dict(regions=regions, extrema=extrema, grid=grid(a, b),
                omit_cell_range=[min(deleted), max(deleted)],
                opsin_strata=dict(status="available", groups=groups, **span(profiles)))


def compare(expected, actual, errors, path="record"):
    if isinstance(actual, dict):
        require(expected.keys() == actual.keys(), path)
        for k in actual:
            compare(expected[k], actual[k], errors, path + "." + k)
    elif isinstance(actual, list):
        for a, b in zip(expected, actual, strict=True):
            compare(a, b, errors, path)
    elif type(actual) is float:
        require(type(expected) in (int, float), path)
        delta = abs(actual - expected)
        require(delta <= 1e-10 if path.endswith(".means") else delta <= 1e-12, path)
        errors["CPM" if path.endswith(".means") else "other"].append(delta)
    else:
        require(type(expected) is type(actual) and expected == actual, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    directory = parser.parse_args().input_dir
    for filename, digest in ORIGINALS.items():
        require(sha(directory / filename) == digest, "Input checksum")
    protocol = ROOT / "docs/discovery/cycle3/REGIONAL_PROTOCOL.md"
    require(sha(protocol) == "170831f8881fa42ff63b372593375637e58cacf78d80b283986b1306b1d02b33",
            "Protocol checksum")
    result = calculate(load(*(directory / name for name in ORIGINALS)))
    ref = DATA / "selectivity.json"
    cone = json.loads(ref.read_text())["scores"]["primary"]["cone"]
    result.update(scale_only=dict(reference_sha256=sha(ref), cone_S=cone,
                                  fraction=result["extrema"]["span"] / abs(cone)),
                  study="C3-R1", version=1, level="F2", clinical_n=0, eligible=False, animal_n=None,
                  protocol_sha256=sha(protocol), SOFT_samples=438, CPM_columns=430,
                  unit="P21 control cone, SMART-Seq v4 CPM", genes=list(GENES)[:3], gene_ids=GENES)
    record = json.loads((DATA / "cycle3/regional.json").read_text())
    for item, (name, digest) in zip(record.pop("inputs"), ORIGINALS.items(), strict=True):
        require(item["url"].endswith("/" + name) and item["sha256"] == digest
                and item["bytes"] == (directory / name).stat().st_size, "Source receipt")
    errors = {"CPM": [], "other": []}
    compare(record, result, errors)
    print(json.dumps(dict(check="PASS", max_absolute_difference={k: max(v) for k, v in errors.items()},
                          regional_span=result["extrema"]["span"], four_group_span=result["opsin_strata"]["span"],
                          omit_cell_range=result["omit_cell_range"]), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
