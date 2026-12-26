"""Audit D01 offline from five external gzip files, independently of the project modules."""

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict
from math import log2, prod
from pathlib import Path
from statistics import fmean

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REVIEW = (ROOT / "docs/discovery/REVIEW.md").read_text(encoding="utf8").replace("−", "-")
PAIRS = (("Gnat1", "Gnat2"), ("Cnga1", "Cnga3"), ("Pde6a", "Pde6c"))
GENES = {gene for pair in PAIRS for gene in pair}
ORDER = ("WT24", "rd10", "WT18", "P23H18", "WT12", "P23H12")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs():
    parser = argparse.ArgumentParser(description=__doc__)
    labels = {"rd10": "GSE169527 counts", "p23h": "GSE334684 counts",
              "rd10-metadata": "GSE169527 series matrix", "p23h-metadata": "GSE334684 series matrix",
              "gtf": "Ensembl 67 mouse GTF"}
    for flag, label in labels.items():
        parser.add_argument("--" + flag, type=Path, required=True, help=label + " (.gz)")
    args = parser.parse_args()
    for flag, label in labels.items():
        path = getattr(args, flag.replace("-", "_"))
        row, = (line for line in REVIEW.splitlines() if line.startswith("| ") and label in line)
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() not in row:
                parser.error(f"SHA-256 mismatch for --{flag}")
    return args


def gene_names(gtf):
    ids = defaultdict(set)
    with gzip.open(gtf, "rt") as stream:
        for line in stream:
            if any(gene in line for gene in GENES):
                name = re.search(r'gene_name "([^"]+)"', line)
                if name and name[1] in GENES:
                    ids[name[1]].add(re.search(r'gene_id "([^"]+)"', line)[1])
    require(set(ids) == GENES and all(len(v) == 1 for v in ids.values()), "Ambiguous annotation")
    mapping = {next(iter(v)): gene for gene, v in ids.items()}
    require(len(mapping) == 6, "Shared gene identifier")
    return mapping


def read_study(matrix, metadata, mapping, groups, suffixes, samples):
    """Derive the arms from GEO sample characteristics before checking the frozen assignment."""
    training = bool(mapping)
    meta = defaultdict(list)
    with gzip.open(metadata, "rt") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            if row:
                meta[row[0]].append(row[1:])
    titles, = meta["!Sample_title"]
    accessions, = meta["!Sample_geo_accession"]
    counts = {}
    with gzip.open(matrix, "rt") as stream:
        rows = csv.reader(stream, delimiter="," if training else "\t")
        headers = next(rows)[1:]
        for i, (column, title, gsm) in enumerate(zip(headers, titles, accessions, strict=True)):
            fields = dict(r[i].split(": ", 1) for r in meta["!Sample_characteristics_ch1"])
            if training:
                require(f"[{column}]" in title and fields["tissue"] == "retina at PN24", title)
                if not fields["treatment"].startswith("saline "):
                    require(column.endswith("_GSK"), title)
                    continue
                arm = {"wild type": "WT24", "rd10 B6.CXB1-Pde6brd10/Jrd10": "rd10"}[fields["genotype/variation"]]
                label = column
            else:
                label = column.split("_")[0]
                require(title.startswith(label + ":") and fields["group"] == label[0], title)
                require(fields["tissue"] == "retina", title)
                arm = {"wild type": "WT", "P23H heterozygote": "P23H"}[fields["genotype"]] + fields["age"][1:]
                suffixes[label] = "_".join(column.split("_")[-2:])
            require(gsm not in samples and label not in counts, "Duplicate sample")
            samples.add(gsm)
            groups[arm].append(label)
            counts[label] = {}
        markers = {}
        for key, *values in rows:
            gene = mapping.get(key) if training else key
            if gene in GENES:
                require(gene not in markers, "Duplicate marker")
                markers[gene] = dict(zip(headers, values, strict=True))
        for column in headers:
            label = column if training else column.split("_")[0]
            if label in counts:
                counts[label] = {g: int(markers[g][column]) for g in GENES}
                require(min(counts[label].values()) > 0, "Nonpositive marker")
    # The receipts refer to per-library data held outside Git. Rebuild only in memory.
    ratios = {}
    for label, row in counts.items():
        ratios[label] = [log2(row[r]) - log2(row[c]) for r, c in PAIRS]
        direct = [log2(row[r] / row[c]) for r, c in PAIRS]
        np.testing.assert_allclose(direct, ratios[label], rtol=0, atol=3e-15)
    with matrix.open("rb") as stream:
        source = hashlib.file_digest(stream, "sha256").hexdigest()
    panel = dict(series=meta["!Series_geo_accession"][0][0], source_sha256=source, ratios=ratios)
    encoded = json.dumps(panel, sort_keys=True, separators=(",", ":")).encode()
    return counts, hashlib.sha256(encoded).hexdigest()


def score(row, pairs=PAIRS):
    return log2(prod(row[r] for r, _ in pairs) / prod(row[c] for _, c in pairs)) / len(pairs)


def record(name):
    return json.loads((ROOT / "manifests/discovery" / f"{name}.json").read_bytes())


def reviewed(label, *numbers, title=None):
    values = [f"{v:.6f}" for v in numbers]
    line, = (line for line in REVIEW.splitlines() if label in line)
    require(re.findall(r"-?\d+\.\d{6}", line) == values, f"Review mismatch for {label}")
    print(title or label.lstrip("| "), *values)


def audit(args):
    groups, suffixes, samples = defaultdict(list), {}, set()
    counts, training_hash = read_study(args.rd10, args.rd10_metadata, gene_names(args.gtf),
                                       groups, suffixes, samples)
    target, test_hash = read_study(args.p23h, args.p23h_metadata, {}, groups, suffixes, samples)
    counts.update(target)
    forecast, result = record("prediction"), record("result")
    require(groups == forecast["arms"] and len(samples) == 27, "Incorrect sample partitions")
    require({k: len(v) for k, v in groups.items()} == result["n_libraries"], "Arm sizes")
    require(training_hash == forecast["training_sha256"], "Training panel receipt mismatch")
    require(test_hash == result["test_sha256"], "Test panel receipt mismatch")
    require(forecast["seed"] == 4701 and forecast["draws"] == 10000, "Resampling plan mismatch")
    print("Verified 5 inputs, 27 unique GSM records and 81 marker ratios.")
    arms = [[score(counts[s]) for s in groups[k]] for k in ORDER]
    means = np.array(list(map(fmean, arms))).reshape(3, 2)
    d, y, early = means[:, 1] - means[:, 0]
    rng = np.random.Generator(np.random.PCG64(4701))
    draws = [rng.choice(a, (10000, len(a))).mean(axis=1) for a in arms]
    train, test, young = (mut - wt for wt, mut in zip(draws[::2], draws[1::2], strict=True))

    def ci(x):
        return np.percentile(x, [2.5, 97.5])

    def gain(target, prediction):
        return abs(target) - abs(target - prediction)

    def compare(expected, **metrics):
        for key, value in metrics.items():
            np.testing.assert_allclose(value, expected[key], atol=1e-12, rtol=0, err_msg=key)

    errors = abs(y-d), abs(y), abs(y-d/2)
    fixed, refit = ci(gain(test, d)), ci(gain(test, train))
    base = dict.fromkeys(GENES, 2)
    compare(forecast["controls"], equal_scaling=score(base),
            rod_halving=score(base | {rod: 1 for rod, _ in PAIRS}))
    compare(forecast, prediction=d, factor=2**d, attenuated=d/2, reference=0)
    compare(result, prediction=d, observed=y, observed_ci=ci(test), p12=early, p12_ci=ci(young),
            age_change=y-early, age_change_ci=ci(test-young), gain=gain(y, d), gain_ci=fixed,
            refit_gain_ci=refit, error=errors[0], reference_error=errors[1], attenuated_error=errors[2])
    print("Means (WT, mutant), log2 contrast and nominal 95% interval")
    for label, (wt, mutant), boot in zip(("rd10 P24 training", "P23H P18 primary", "P23H P12 secondary"),
                                         means, (train, test, young), strict=True):
        reviewed(label, wt, mutant, mutant-wt, *ci(boot))
    reviewed("Absolute errors for full transfer", *errors, gain(y, d), *fixed, *refit,
             title="Errors (full, zero, half), gain, fixed and refitted intervals")
    reviewed("secondary P18 minus P12 contrast", y-early, *ci(test-young))

    def contrast(wt, mutant, pairs=PAIRS, exclude=()):
        def mean(arm):
            return fmean(score(counts[s], pairs) for s in groups[arm] if s not in exclude)
        return mean(mutant) - mean(wt)

    sensitivity = result["sensitivity"]
    gains = []
    for pair in PAIRS:
        keep = [p for p in PAIRS if p != pair]
        x, z = contrast(*ORDER[:2], keep), contrast(*ORDER[2:4], keep)
        gains.append(gain(z, x))
        compare(sensitivity["omit_family"]["/".join(pair)], prediction=x, observed=z, gain=gains[-1])
    loo = [gain(contrast(*ORDER[2:4], exclude={s}), contrast(*ORDER[:2], exclude={s})) for s in counts]
    compare(sensitivity, omit_library_gain=[min(loo), max(loo)])
    reviewed("Omitting the Gnat", *gains, min(loo), max(loo),
             title="Gains omitting Gnat, Cnga, Pde6 followed by leave-one-library range")

    # Any bootstrap mean lies between the corresponding empirical extrema.
    min_y = min(arms[3]) - max(arms[2])
    max_d = max(arms[1]) - min(arms[0])
    require(max_d < 0 and min_y > max_d/2, "Resampled gain may be nonnegative")
    reviewed("The verdict also follows", d/2, min_y, max_d,
             title="Negative gain for every resample (D/2, minimum Y, maximum D)")
    dropped = {s for s, suffix in suffixes.items() if suffix == "23CT7NLT4_L4"}
    require(dropped == {"D2", "D3"}, "Unexpected run suffix")
    reduced = contrast(*ORDER[2:4], exclude=dropped)
    reviewed("Excluding those two libraries", reduced, gain(reduced, d),
             title="Post hoc P18 contrast and gain excluding D2 and D3")
    print("Apparent suffix | WT n | P23H n | P18 contrast")
    require({suffixes[s] for arm in ORDER[4:] for s in groups[arm]} == {"235L7WLT4_L4"},
            "P12 suffix mismatch")
    for suffix in sorted({suffixes[s] for s in groups["WT18"]}):
        excluded = {s for s, lane in suffixes.items() if lane != suffix}
        wt, mutant = (len(set(groups[k]) - excluded) for k in ORDER[2:4])
        reviewed(f"| {suffix} | {wt} | {mutant} |", contrast(*ORDER[2:4], exclude=excluded))
    require(fixed[1] < 0 and result["verdict"] == "REFUTED" and result["level"] == "F2"
            and not result["eligible"] and result["causal"] == "INDETERMINATE", "Decision mismatch")
    print("PASS · D01 transfer gain REFUTED. Retrospective F2. Causality remains indeterminate.")


if __name__ == "__main__":
    audit(inputs())
