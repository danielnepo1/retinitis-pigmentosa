"""Independently replay D03 and its D03-E1 annex from the two pinned external GEO files."""

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from math import log2, prod
from os.path import abspath
from pathlib import Path
from statistics import fmean

import h5py

ROOT = Path(__file__).resolve().parents[1]
MATRIX = "daa8700921db912300a378596ad7e452913243ea55e62c693debdeae3d927e51"
META = "7f3b150b9bf90a0dd3c9967b688588050abfc7e43dd0f5117c7c8644a0dd206b"
TARGETS = {"rod": ("Gnat1", "Cnga1", "Pde6a"), "cone": ("Gnat2", "Cnga3", "Pde6c")}
LABELS = ("Nrl", "Nr2e3", "Gngt1", "Arr3", "Rxrg", "Opn1mw", "Opn1sw")
RUNS = ("primary", "strict", "assignment", "scaling")
OPPOSITE = {"rod": LABELS[3:], "cone": LABELS[:3]}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def external(path, expected):
    require(not Path(abspath(path)).is_relative_to(ROOT), "Inputs must stay outside the repository")
    path = path.resolve(strict=True)
    require(not path.is_relative_to(ROOT) and path.is_file(), "Expected an external file")
    with path.open("rb") as source:
        require(hashlib.file_digest(source, "sha256").hexdigest() == expected, "Input hash mismatch")
    return path


def check_groups(metadata, attrs):
    fields = defaultdict(list)
    with gzip.open(metadata, "rt") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            if row:
                fields[row[0]].append(row[1:])
    require(fields["!Series_geo_accession"] == [["GSE183206"]], "Incorrect series")
    require(fields["!Sample_title"] == [["rd10_m", "rd10_f", "wt_m", "wt_f"]], "Title order")
    require(fields["!Sample_geo_accession"] == [[f"GSM555330{i}" for i in range(4, 8)]], "GSM order")
    traits = fields["!Sample_characteristics_ch1"]
    require(["genotype: rd10"] * 2 + ["genotype: wild type"] * 2 in traits
            and ["age: Postnatal day 21"] * 4 in traits and ["tissue: Retina"] * 4 in traits,
            "Unexpected groups")
    desc, = fields["!Sample_description"]
    require([re.findall(r'"_(\d+)"', d) for d in desc] == [["1"], ["2"], ["3"], ["4"]], "Tags")
    require(list(attrs["condition"]) == [b"rd", b"rd", b"wt", b"wt"]
            and list(attrs["library_ids"]) == [b"rd10_1_M", b"rd10_2_F", b"wt_3_M", b"wt_4_F"],
            "Aggregate metadata disagree")


def classify(counts, alternate):
    nrl, nr2e3, gngt, arr, rxrg, mw, sw = (counts[g] > 0 for g in LABELS)
    rod = sum((nrl, nr2e3, gngt)) >= 2
    cone = sum((arr, rxrg, mw or sw)) >= 2
    if rod and cone:
        return "mixed"
    if rod and (not alternate or gngt):
        return "rod"
    if cone and (not alternate or (arr and (mw or sw))):
        return "cone"
    return "unassigned"


def pools(matrix):
    """Stream CSC columns into counters. Apply QC by exact integer inequalities."""
    names = list(matrix["features/name"].asstr()[:])
    codes = matrix["barcodes"].asstr()[:]
    require(tuple(matrix["shape"][:]) == (len(names), len(codes)) == (26078, 35264)
            and len(set(codes)) == len(codes)
            and all(re.fullmatch("[ACGT]{16}-[1-4]", s) for s in codes)
            and {s[-1] for s in codes} == set("1234"), "Unexpected cells")
    require(set(matrix["features/feature_type"][:]) == {b"Gene Expression"}
            and len(set(matrix["features/id"][:])) == len(names), "Unexpected features")
    outcomes = sum(TARGETS.values(), ())
    require(all(names.count(g) == 1 for g in outcomes + LABELS), "Ambiguous gene")
    genes = {g: names.index(g) for g in outcomes + LABELS}
    mito = {i for i, g in enumerate(names) if g.lower().startswith("mt-")}
    require(len(mito) == 37, "Unexpected mitochondrial set")
    ptr = matrix["indptr"][:].tolist()
    require(len(ptr) == len(codes) + 1 and ptr[0] == 0
            and ptr[-1] == len(matrix["indices"]) == len(matrix["data"])
            and matrix["data"].dtype.kind in "ui", "Invalid CSC")
    counts, sums = defaultdict(Counter), defaultdict(Counter)
    for start in range(0, len(codes), 512):
        block = slice(ptr[start], ptr[min(start + 512, len(codes))])
        rows, values = matrix["indices"][block], matrix["data"][block]
        require(rows.min() >= 0 and rows.max() < len(names) and values.min() > 0, "Invalid counts")
        for i in range(start, min(start + 512, len(codes))):
            col = slice(ptr[i] - block.start, ptr[i + 1] - block.start)
            cell = dict(zip(rows[col].tolist(), values[col].tolist(), strict=True))
            require(len(cell) == col.stop - col.start, "Repeated gene or invalid pointer")
            v = {g: cell.get(j, 0) for g, j in genes.items()}
            total = sum(cell.values())
            detected = len(cell) - sum(v[g] > 0 for g in outcomes)
            other = total - sum(v[g] for g in outcomes)
            mt = sum(cell[j] for j in mito.intersection(cell))
            mouse = int(codes[i][-1])
            group = "rd10" if mouse <= 2 else "WT"
            for run in (*RUNS, "veto"):
                arm = counts[run, group]
                minimum, divisor = (500, 20) if run == "strict" else (200, 10)
                if detected < minimum or mt * divisor > other:
                    arm["excluded"] += 1
                    continue
                label = classify(v, run == "assignment")
                if run == "veto" and label in TARGETS:
                    detected_others = [g for g in OPPOSITE[label] if v[g]]
                    counts["opposing", label, group].update(detected_others)
                    if detected_others:
                        continue
                arm[label] += 1
                if label in TARGETS:
                    pool = sums[run, label, mouse]
                    pool["cells"] += 1
                    pool["den"] += other if run == "scaling" else total
                    pool.update({g: v[g] for g in TARGETS[label]})
    return counts, sums


def estimate(pools, genes, floor):
    """Use log of the geometric mean and average the two sex-matched differences."""
    if any(p["cells"] < floor for p in pools):
        return dict(status="below cell floor"), None
    require(all(p[g] > 0 for g in genes for p in pools), "Zero target count")

    def score(p, targets):
        return log2(prod(p[g] for g in targets) * 10**(6 * len(targets))
                    / p["den"]**len(targets)) / len(targets)

    def paired(targets):
        return [score(pools[i], targets) - score(pools[i + 2], targets) for i in (0, 1)]

    diffs = paired(genes)
    direction = ("includes a tie" if 0 in diffs else "both positive" if min(diffs) > 0
                 else "both negative" if max(diffs) < 0 else "discordant")
    row = dict(status="available", delta=fmean(diffs), sex_check=direction,
               genes={g: fmean(paired((g,))) for g in genes})
    return row, {g: fmean(paired([x for x in genes if x != g])) for g in genes}


def selectivity(counts, sums):
    """D03-E1 only. Use pooled target counts directly without any CPM denominator."""
    shifts, veto = {}, {}
    for run in (*RUNS, "veto"):
        shifts[run] = {}
        for label, genes in TARGETS.items():
            samples = [sums[run, label, m] for m in range(1, 5)]
            row, _ = estimate(samples, genes, 50 if run == "strict" else 20)
            score = None
            if row["status"] == "available":
                g, c, p = genes
                values = [log2(s[g]**2 / (s[c] * s[p])) / 2 for s in samples]
                score = fmean(values[:2]) - fmean(values[2:])
                compare(score, row["genes"][g] - (row["genes"][c] + row["genes"][p]) / 2)
            shifts[run][label] = score
            if run == "veto":
                kept = {arm: counts[run, arm][label] for arm in ("WT", "rd10")}
                opposing = {arm: {g: counts["opposing", label, arm][g] for g in OPPOSITE[label]}
                            for arm in kept}
                veto[label] = dict(row, retained=kept, opposing=opposing)
    return dict(scores=shifts, veto=veto)


def replay(h5, metadata):
    with h5py.File(external(h5, MATRIX), "r") as source:
        check_groups(external(metadata, META), source.attrs)
        counts, sums = pools(source["matrix"])
    variants, sensitivity = {}, {}
    for run in RUNS:
        row = {"flow": {}}
        for arm in ("rd10", "WT"):
            c = counts[run, arm]
            row["flow"][arm] = dict(total=c.total(), qc=c.total() - c["excluded"],
                                    **{k: c[k] for k in ("rod", "cone", "mixed", "unassigned")})
        for label, genes in TARGETS.items():
            samples = [sums[run, label, m] for m in range(1, 5)]
            row[label], omit = estimate(samples, genes, 50 if run == "strict" else 20)
            if run == "primary":
                sensitivity[label] = dict(omit=omit)
        row["rod_minus_cone"] = (row["rod"]["delta"] - row["cone"]["delta"]
                                 if all("delta" in row[k] for k in TARGETS) else None)
        variants[run] = row
    for label, item in sensitivity.items():
        direction = variants["primary"][label].get("sex_check")
        checks = [row[label].get("delta") for row in variants.values()]
        complete = None not in checks
        if complete:
            checks.extend(item["omit"].values())
        item.update(complete=complete, stable=complete and (
            (direction == "both negative" and max(checks) < 0)
            or (direction == "both positive" and min(checks) > 0)))
    return dict(variants=variants, sensitivity=sensitivity), selectivity(counts, sums)


def inputs():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="GSE183206 matrix (.h5)")
    parser.add_argument("--metadata", type=Path, required=True, help="GSE183206 series matrix (.gz)")
    return parser.parse_args()


def compare(computed, saved, field="D03"):
    if isinstance(computed, dict):
        require(isinstance(saved, dict) and computed.keys() == saved.keys(), field)
        for key, value in computed.items():
            compare(value, saved[key], field + "." + key)
    elif isinstance(computed, float):
        require(type(saved) in (float, int) and abs(computed - saved) <= 1e-12, field)
    else:
        require(type(saved) is type(computed) and computed == saved, field)


def canonical_digest(record):
    encoded = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


if __name__ == "__main__":
    args = inputs()
    computed, annex = replay(args.input, args.metadata)
    records = ROOT / "manifests/discovery"
    sources = json.loads((records / "d03_sources.json").read_bytes())
    require(sources["matrix"]["sha256"] == MATRIX and sources["metadata"]["sha256"] == META,
            "Source receipt disagrees with independent hashes")
    for name, path in (("protocol", ROOT / "docs/discovery/D03_PROTOCOL.md"),
                       ("question", records / "d03_question.json")):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == sources[name + "_sha256"], name)
    computed.update(study="D03", level="F2", scope="exploratory", eligible=False, clinical_n=0,
                    n_per_group=2, barcodes=35264, source_sha256=canonical_digest(sources),
                    unit="log2 relative RNA, rd10 minus WT")
    primary = json.loads((records / "d03_result.json").read_bytes())
    compare(computed, primary)
    print("PASS · D03 F2. Two input hashes, four aggregate flows, RNA contrasts and sensitivity checks.")
    protocol, _ = (ROOT / "docs/discovery/SELECTIVITY.md").read_bytes().split(b"## Results")
    annex.update(study="D03-E1", level="F2", scope="post_hoc", eligible=False, clinical_n=0,
                 parent_sha256=canonical_digest(primary), protocol_sha256=hashlib.sha256(protocol).hexdigest())
    compare(annex, json.loads((records / "selectivity.json").read_bytes()), "D03-E1")
    print("PASS · D03-E1 post hoc F2. Opposing markers, veto counts, gene shifts and selectivity.")
