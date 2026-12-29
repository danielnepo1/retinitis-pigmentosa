"""C4-G6. Screen sealed metadata before opening a single external count file."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import comb
from pathlib import Path
import re

from .c4_common import (G4, G6, GENES, LIMITS, QC, RULES, TARGETS, Invalid, blocked,
                        classify, contrasts, coverage, fields, integer, is_digest,
                        locked, mixture_rival, require, sealed)

HISTORY = locked("cycle3/cohorts.json", G6["cycle3_sha256"])
DENIED = (set(HISTORY["excluded_history"]) | set(G6["additional_exclusions"])
          | {r[k] for r in HISTORY["candidates"] for k in ("id", "project")})
STATES = G6["decision"]


def _eligible(meta):
    require(isinstance(meta, dict), "METADATA")
    aliases = meta.get("aliases", [])
    require(isinstance(aliases, list), "ALIASES")
    sources = [meta.get("id"), meta.get("project"), *aliases]
    require(all(isinstance(s, str) for s in sources), "ACCESSION")
    require(DENIED.isdisjoint(sources), "CYCLE3_OR_EXPOSED")
    fields(meta, G6["metadata_fields"], "METADATA_FIELDS")
    synthetic = meta["id"].startswith("F1-")
    pattern = r"F1-[0-9]+" if synthetic else r"(?:GSE|PRJNA)[1-9][0-9]+"
    require(all(re.fullmatch(pattern, s) for s in sources)
            and (synthetic or meta["project"].startswith("PRJNA")), "ACCESSION")
    require(meta["design"] == G6["design"], "DESIGN")
    require(meta["attestations"] == G6["attestations"], "CUSTODY_OR_BIAS")
    require(meta["resolution"] in G6["resolutions"] and is_digest(meta["counts_sha256"]), "COUNTS_SEAL")
    animals = meta["animals"]
    require(isinstance(animals, list), "ANIMALS")
    pairs = defaultdict(dict)
    for row in animals:
        fields(row, G6["animal_fields"], "ANIMAL_FIELDS")
        for key, pattern in G6["keys"].items():
            require(isinstance(row[key], str) and re.fullmatch(pattern, row[key]), "OPAQUE_KEY")
        group = row["genotype"]
        pair = pairs[row["pair"]]
        require(row["sex"] in ("M", "F") and group in G6["design"]["genotypes"]
                and group not in pair, "PAIRING")
        pair[group] = row
        require(integer(row["called"], 1) and integer(row["qc"], 1)
                and Fraction(QC["retention_min"]) <= Fraction(row["qc"], row["called"]) <= 1,
                "QC_RETENTION")
        for name in ("false_removal", "blank_residual"):
            ppm = row[name + "_ppm"]
            require(integer(ppm) and Fraction(ppm, 10**6) <= Fraction(G4["ambient"][name + "_max"]),
                    "CONTROL_FAILURE")
        require(integer(row["bias_millilog2"]) and row["bias_millilog2"] <= G6["bias_millilog2_max"],
                "BIAS_BOUND")
    for key in ("animal", "litter"):
        require(len({r[key] for r in animals}) == len(animals), "NONINDEPENDENT")
    require(len(pairs) >= G6["minimum_per_group"], "UNDERPOWERED")
    sexes = Counter()
    for pair in pairs.values():
        require(len(pair) == 2 and all(pair["rd10"][k] == pair["WT"][k] for k in ("sex", "batch")),
                "UNMATCHED")
        sexes[pair["WT"]["sex"]] += 1
    require(sexes["M"] == sexes["F"], "SEX_BALANCE")
    return pairs


def eligibility(metadata):
    try:
        pairs = _eligible(metadata)
        return {"eligible": True, "pairs": len(pairs)}
    except (ValueError, TypeError, KeyError) as error:
        return {"eligible": False, **blocked(G6, error)}


def _pools(rows, meta):
    """Accumulate jointly stratified post-QC counts, never independent cell records."""
    require(isinstance(rows, list), "COUNT_SCHEMA")
    known = {a["animal"]: a["qc"] for a in meta["animals"]}
    observed, doublets, errors, classified = (Counter() for _ in range(4))
    pools, strata = defaultdict(Counter), defaultdict(Counter)
    for row in rows:
        fields(row, G6["count_fields"], "COUNT_FIELDS")
        animal, n, identity = row["animal"], row["cells"], row["identity"]
        require(animal in known and integer(n, 1) and (meta["resolution"] == "stratum" or n == 1),
                "COUNT_KEY")
        observed[animal] += n
        require(identity in ("rod", "cone", "other", "doublet"), "IDENTITY")
        markers = row["detected"]
        require(isinstance(markers, list) and len(set(markers)) == len(markers), "MARKERS")
        calls = classify(set(markers))
        values, other = row["outcomes"], row["other_umi"]
        fields(values, TARGETS, "FEATURES")
        require(all(integer(v) for v in values.values()) and integer(other, QC["umi_min"] * n),
                "COUNT_RANGE")
        if calls is None or identity == "doublet":
            doublets[animal] += n
            continue
        if any(calls.values()):
            classified[animal] += n
            if any(kind and kind != identity for kind in calls.values()):
                errors[animal] += n
                continue
        for rule, kind in calls.items():
            if kind:
                pool = pools[animal, rule, kind]
                pool["cells"] += n
                pool["total"] += other + sum(values.values())
                pool.update(values)
                if kind == "cone":
                    mw = "Opn1mw" in markers and "Opn1sw" not in markers
                    stratum = strata[animal, rule, mw]
                    stratum["cells"] += n
                    stratum.update(values)
    require(observed == known, "INCOMPLETE_COUNTS")
    result = {}
    for animal, n in known.items():
        require(Fraction(doublets[animal], n) <= Fraction(QC["doublet_max"]), "DOUBLET_EXCESS")
        require(classified[animal] and Fraction(errors[animal], classified[animal])
                <= Fraction(QC["identity_error_max"]), "LABEL_CONFLICT")
        for rule in RULES:
            profile = result[animal, rule] = {}
            for kind, panel in GENES.items():
                pool = pools[animal, rule, kind]
                profile[kind] = coverage(pool["cells"], pool["total"], [pool[g] for g in panel])
            profile["strata"] = [(s["cells"], [s[g] for g in GENES["cone"]])
                                 for s in (strata[animal, rule, True], strata[animal, rule, False])]
    return result


def interval(values):
    """Outermost rank trimmed as far as the exact two-sided binomial tail allows."""
    n = len(values)
    tail = k = 0
    while 2 * (tail + comb(n, k)) <= Fraction(G6["alpha"]) * 2**n:
        tail += comb(n, k)
        k += 1
    require(k > 0, "UNDERPOWERED")
    ordered = sorted(values)
    margin = G6["bias_millilog2_max"] / 1000
    return [ordered[k-1] - margin, ordered[-k] + margin]


def _score(meta, rows):
    pairs = _eligible(meta)
    pools = _pools(rows, meta)
    results = {}
    passed = refuted = precise = True
    rival = False
    for rule in RULES:
        profiles = [(pools[p["rd10"]["animal"], rule], pools[p["WT"]["animal"], rule])
                    for p in pairs.values()]
        score, paired = contrasts(profiles)
        rival |= any(mixture_rival(a, b, row["S"])
                     for (a, b), row in zip(profiles, paired, strict=True))
        bands = {k: interval([r[k] for r in paired]) for k in ("S", "Gnat2")}
        for k, (lo, hi) in bands.items():
            precise &= hi - lo <= G6["width_max"]
            passed &= max(score[k], hi) <= LIMITS[k + "_max"]
        refuted &= min(score["S"], bands["S"][0]) > LIMITS["S_max"]
        results[rule] = dict(score, median_bounds=bands)
    decision = "abstain"
    if precise and not rival:
        if passed:
            decision = "pass"
        elif refuted:
            decision = "refute"
    return {"status": STATES[decision], "n_per_group": len(pairs), "rules": results,
            "composition_rival": rival, "precision_passed": precise,
            "ordering_agrees": len({r["ordering"] for r in results.values()}) == 1}


def run(register, expected_sha256, load_counts):
    """The callback receives one content digest, never a path supplied by the register."""
    try:
        queue = sealed(register, expected_sha256)
        require(isinstance(queue, list) and queue, "REGISTER")
        synthetic = {str(m.get("id")).startswith("F1-") for m in queue if isinstance(m, dict)}
        require(len(synthetic) == 1, "MIXED_REGISTER")
        reasons = []
        for position, meta in enumerate(queue, 1):
            screen = eligibility(meta)
            if screen["eligible"]:
                digest = meta["counts_sha256"]
                rows = sealed(load_counts(digest), digest)
                return dict(_score(meta, rows), position=position,
                            scope="F1" if meta["id"].startswith("F1-") else "external")
            reasons.append(screen["reason"])
        raise Invalid(reasons[0] if len(queue) == 1 else "NO_ELIGIBLE_COHORT")
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        return blocked(G6, error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("sha256", help="Independently held register.json SHA-256")
    args = parser.parse_args()
    try:
        result = run((args.directory / "register.json").read_bytes(), args.sha256,
                     lambda digest: (args.directory / (digest + ".json")).read_bytes())
    except OSError as error:
        result = blocked(G6, error)
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    raise SystemExit(int(result["status"] == STATES["blocked"]))
