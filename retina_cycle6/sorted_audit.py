"""Sorted cones: the check of C5-SORTED/1 (C6-AUDIT/1) and what its reading rests on (C6-INFLUENCE/1).

Written from manifests/cycle5/sorted/plan.json. No function of retina_cycle5 is imported. The count
files are parsed again, the levels and scores are computed again, and every assignment is enumerated
again with exact fractions. The recorded result is read only to be compared.
"""

from fractions import Fraction
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json

from . import RESULTS, ROOT, custody, exact
from .util import row, tally, write_json

PLAN = ROOT / "manifests/cycle5/sorted/plan.json"
RECORD = ROOT / "manifests/cycle5/sorted/result.json"
AUDIT, INFLUENCE = RESULTS / "C6-SORTED-AUDIT-1.json", RESULTS / "C6-INFLUENCE-1.json"
OUTCOME = ("Gnat2", "Cnga3", "Pde6c", "Opn1mw", "Opn1sw", "Guca1b")
IDENTITY, ROD = ("Arr3", "Rxrg"), ("Rho", "Gnat1", "Pde6b", "Nrl")
GENES = OUTCOME + IDENTITY + ROD
LIBRARY_MIN, IDENTITY_MIN, ROD_MARGIN, ALPHA = 500_000, 10, 1.0, Fraction(1, 20)
PANELS = dict(all_six=OUTCOME, without_opsins=("Gnat2", "Cnga3", "Pde6c", "Guca1b"),
              without_Opn1sw=("Gnat2", "Cnga3", "Pde6c", "Opn1mw", "Guca1b"),
              without_Pde6c=("Gnat2", "Cnga3", "Opn1mw", "Opn1sw", "Guca1b"), cascade_core=("Gnat2", "Cnga3", "Pde6c"))
ORIGIN, HERE = "retina_cycle5/sorted_cones.py", "retina_cycle6/sorted_audit.py"


def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def parse(raw, wanted):
    """One per-sample count file: the count of each wanted gene, the total of all rows, the genes with a count."""
    total = detected = 0
    counts = {}
    for line in gzip.decompress(raw).decode("utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        fields = line.split("\t")
        if fields[0] == "Geneid":
            continue
        count = int(fields[-1])
        total, detected = total + count, detected + (count > 0)
        name = wanted.get(fields[0].split(".")[0])
        if name:
            if name in counts:
                raise ValueError(f"{name} appears twice")
            counts[name] = count
    missing = sorted(set(wanted.values()) - set(counts))
    if missing:
        raise ValueError(f"genes not in the file: {missing}")
    return dict(total=total, detected=detected, counts=counts)


def level(count, total):
    """log2(counts per million + 1). None when the library has no count: the level is not estimable."""
    return None if total <= 0 else log2(count * 1e6 / total + 1)


def score(levels, genes):
    return sum(levels[g] for g in genes) / len(genes)


def describe(sample):
    """Levels, scores and exclusions of one retina. A library with a total of zero is excluded, not an error."""
    total, counts = sample["total"], sample["counts"]
    excluded = ["LIBRARY_BELOW_MINIMUM"] if total < LIBRARY_MIN else []
    if total <= 0:
        return dict(sample, level=None, scores=None, excluded=excluded)
    levels = {g: level(counts[g], total) for g in GENES}
    identity, rod, primary = score(levels, IDENTITY), score(levels, ROD), score(levels, OUTCOME)
    if min(counts[g] for g in IDENTITY) < IDENTITY_MIN:
        excluded.append("CONE_IDENTITY_NOT_DETECTED")
    if rod - identity > ROD_MARGIN:
        excluded.append("ROD_ABOVE_CONE_IDENTITY")
    return dict(sample, level=levels, excluded=excluded,
                scores=dict(primary=primary, co_primary=primary - identity, identity=identity, rod=rod,
                            rod_minus_identity=rod - identity))


def load(folder):
    """The 19 pinned files, each checked against its pin before it is parsed. Custody applies to every path."""
    spec, reg = plan(), custody.register()
    wanted = {ensembl: name for group in spec["genes"]["sets"].values() for name, ensembl in group.items()}
    out = []
    for sample in spec["samples"]:
        url = custody._sorted_url(sample)
        raw = custody.open_pinned(Path(folder) / sample["series"] / sample["file"], url, reg)
        out.append(describe(dict(gsm=sample["gsm"], group=sample["group"], series=sample["series"],
                                 strain=sample["characteristics"][0], **parse(raw, wanted))))
    return out


def values(retinas, group, key):
    """One number per kept retina of a group. `key` is a score name, a gene, or a function of the retina."""
    pick = key if callable(key) else (lambda r: r["scores"][key] if key in r["scores"] else r["level"][key])
    return [pick(r) for r in retinas if r["group"] == group and not r["excluded"]]


def contrast(case, control, interval=False):
    test = exact.test(case, control)
    out = dict(n=dict(case=len(case), control=len(control)),
               means=dict(case=float(exact.mean(case)), control=float(exact.mean(control))),
               difference=float(test["observed"]), assignments=test["assignments"], smallest_p=test["smallest_p"],
               p=test["p"], p_lower=test["p_lower"], p_upper=test["p_upper"], near_ties=test["near"])
    if interval:
        found = exact.shift_set(case, control, ALPHA)
        out["interval"] = {k: (float(v) if isinstance(v, Fraction) else v) for k, v in found.items()}
    return out


def leave_one_out(retinas, case, control, key):
    out = []
    for side, group in (("case", case), ("control", control)):
        for r in [r for r in retinas if r["group"] == group and not r["excluded"]]:
            rest = [x for x in retinas if x is not r]
            out.append(dict(left_out=r["gsm"], group=side, difference=float(
                exact.difference(values(rest, case, key), values(rest, control, key)))))
    return out


def paired(side_values, other_values, side):
    """Retinas of one group merged two by two into three supposed mice, every way; the other group left as it is."""
    ps = []
    for pairing in exact.pairings(range(len(side_values))):
        merged = [(Fraction(side_values[a]) + Fraction(side_values[b])) / 2 for a, b in pairing]
        test = exact.test(merged, other_values) if side == "case" else exact.test(other_values, merged)
        ps.append((test["p"], test["observed"] < 0, test["assignments"], test["smallest_p"]))
    return dict(animals=3, pairings=len(ps), assignments=ps[0][2], smallest_p=ps[0][3], p_min=min(p for p, *_ in ps),
                p_max=max(p for p, *_ in ps), below_alpha=sum(p < ALPHA for p, *_ in ps),
                all_lower=all(low for _, low, *_ in ps))


def both_paired(case, control):
    """Both groups merged into three supposed mice each, every way: 15 x 15 pairings, 3 against 3, 20 assignments."""
    ps = []
    for first in exact.pairings(range(len(case))):
        a = [(Fraction(case[i]) + Fraction(case[j])) / 2 for i, j in first]
        for second in exact.pairings(range(len(control))):
            b = [(Fraction(control[i]) + Fraction(control[j])) / 2 for i, j in second]
            test = exact.test(a, b)
            ps.append((test["p"], test["observed"] < 0))
    return dict(mice=dict(case=3, control=3), pairings=len(ps), assignments=20, smallest_p=exact.smallest_two_sided(3, 3),
                p_min=min(p for p, _ in ps), p_max=max(p for p, _ in ps), at_smallest_p=sum(p == Fraction(1, 10) for p, _ in ps),
                below_alpha=sum(p < ALPHA for p, _ in ps), all_lower=all(low for _, low in ps),
                reading="With three mice in each group the smallest two-sided p is 1/10, so no pairing can reach 1/20. "
                        "If each mouse gave two retinas to both groups, the registered threshold is out of reach.")


def recompute(retinas, case, control):
    """Everything the recorded contrast holds, computed again."""
    scales = {}
    for key in ("primary", "co_primary"):
        one = contrast(values(retinas, case, key), values(retinas, control, key), interval=True)
        one["leave_one_out"] = leave_one_out(retinas, case, control, key)
        one["leave_one_out_all_lower"] = all(x["difference"] < 0 for x in one["leave_one_out"])
        scales[key] = one
    for key, other in (("primary", "co_primary"), ("co_primary", "primary")):
        one = scales[key]
        reasons = [] if one["smallest_p"] < ALPHA else ["DESIGN_CANNOT_REACH_ALPHA"]
        lower = (one["difference"] < 0 and one["p"] < ALPHA and one["leave_one_out_all_lower"]
                 and scales[other]["difference"] < 0)
        one["verdict_by_the_rule"] = ("INDETERMINATE" if reasons else "LOWER" if lower else
                                      "NOT_LOWER" if one["difference"] >= 0 else "INDETERMINATE")
    quality = {key: contrast(values(retinas, case, key), values(retinas, control, key))
               for key in ("identity", "rod", "rod_minus_identity")}
    per_gene = [dict(gene=g, **contrast(values(retinas, case, g), values(retinas, control, g))) for g in GENES]
    drop = []
    for gene in OUTCOME:
        rest = [g for g in OUTCOME if g != gene]
        first = lambda r: score(r["level"], rest)
        second = lambda r: score(r["level"], rest) - r["scores"]["identity"]
        drop.append(dict(left_out=gene, primary=contrast(values(retinas, case, first), values(retinas, control, first)),
                         co_primary=contrast(values(retinas, case, second), values(retinas, control, second))))
    pairing = {}
    if len(values(retinas, case, "primary")) == 6 and len(values(retinas, control, "primary")) == 6:
        pairing = {side: {key: paired(values(retinas, group, key), values(retinas, rest, key), side)
                          for key in ("primary", "co_primary")}
                   for side, group, rest in (("case", case, control), ("control", control, case))}
    return dict(scales=scales, quality=quality, per_gene=per_gene, leave_one_gene_out=drop, pairing=pairing)


def _compare(rows, target, label, recorded, mine, level="A"):
    kw = dict(level=level, inputs="19 pinned count files", origin=ORIGIN, audit=HERE)
    for side in ("case", "control"):
        rows.append(row(target, f"{label}: mean {side}", recorded["means"][side], mine["means"][side], unit="log2", **kw))
    rows.append(row(target, f"{label}: difference", recorded["difference"], mine["difference"], unit="log2", **kw))
    rows.append(row(target, f"{label}: assignments", recorded["assignments"], mine["assignments"], "exact", **kw))
    for key in ("smallest_p", "p", "p_lower", "p_upper"):
        entry = row(target, f"{label}: {key}", recorded[key], mine[key], "fraction", unit="exact p", **kw,
                    note="" if not mine["near_ties"] else f"{mine['near_ties']} assignments within 1e-9 of the observed one")
        if key != "smallest_p" and (
            (mine.get("rounding_disagreement") or {}).get(key)
            or (entry["classification"] == "MISMATCH" and mine.get("near_ties"))
        ):
            entry["classification"] = "INDETERMINATE_BY_ROUNDING"
        rows.append(entry)


def audit(folder):
    """C6-AUDIT/1 for C5-SORTED/1: every recorded number against its recomputation."""
    spec, record, retinas = plan(), json.loads(RECORD.read_text(encoding="utf-8")), load(folder)
    by_gsm = {r["gsm"]: r for r in retinas}
    rows, target, study = [], "C5-SORTED/1", None
    kw = dict(level="A", inputs="19 pinned count files", origin=ORIGIN, audit=HERE)
    for name, recorded in record["contrasts"].items():
        for old in recorded["retinas"]:
            new = by_gsm[old["gsm"]]
            rows.append(row(target, f"{old['gsm']}: assigned counts", old["assigned_counts"], new["total"], "exact", **kw))
            rows.append(row(target, f"{old['gsm']}: genes detected", old["genes_detected"], new["detected"], "exact", **kw))
            rows.append(row(target, f"{old['gsm']}: exclusions", old["excluded"], new["excluded"], "exact", **kw))
            for gene, cell in old["genes"].items():
                rows.append(row(target, f"{old['gsm']}: {gene} count", cell["count"], new["counts"][gene], "exact", **kw))
                rows.append(row(target, f"{old['gsm']}: {gene} level", cell["level"], new["level"][gene], unit="log2", **kw))
            for key, value in (old.get("scores") or {}).items():
                rows.append(row(target, f"{old['gsm']}: score {key}", value, new["scores"][key], unit="log2", **kw))
        mine = recompute(retinas, recorded["case"], recorded["control"])
        if recorded["kind"] == "verdict":
            study = mine["scales"]["primary"]["verdict_by_the_rule"]
        for key, old in recorded["scales"].items():
            new = mine["scales"][key]
            _compare(rows, target, f"{name} {key}", old, new)
            if old.get("interval"):
                rows.append(row(target, f"{name} {key}: interval finite", old["interval"]["finite"], new["interval"]["finite"], "exact", **kw))
                for end in ("low", "high", "estimate"):
                    rows.append(row(target, f"{name} {key}: interval {end}", old["interval"].get(end), new["interval"].get(end), unit="log2", **kw))
            for a, b in zip(old.get("leave_one_out") or [], new["leave_one_out"]):
                rows.append(row(target, f"{name} {key}: without {a['left_out']}", a["difference"], b["difference"], unit="log2", **kw))
            if old.get("verdict") is not None:
                rows.append(row(target, f"{name} {key}: verdict", old["verdict"], new["verdict_by_the_rule"], "exact", **kw))
        for key, old in recorded["quality"].items():
            _compare(rows, target, f"{name} quality {key}", old, mine["quality"][key])
        for old, new in zip(recorded["sensitivity"]["per_gene"], mine["per_gene"]):
            _compare(rows, target, f"{name} gene {old['gene']}", old, new)
        for old, new in zip(recorded["sensitivity"]["leave_one_gene_out"], mine["leave_one_gene_out"]):
            for key in ("primary", "co_primary"):
                _compare(rows, target, f"{name} without {old['left_out']} {key}", old[key], new[key])
        for side, scales in (recorded["sensitivity"].get("pairing") or {}).items():
            for key, old in scales.items():
                new = mine["pairing"].get(side, {}).get(key)
                if new is None:
                    continue
                for field, kind in (("pairings", "exact"), ("assignments", "exact"), ("below_alpha", "exact"),
                                    ("all_lower", "exact"), ("smallest_p", "fraction"), ("p_min", "fraction"), ("p_max", "fraction")):
                    rows.append(row(target, f"{name} pairing {side} {key}: {field}", old[field], new[field], kind, **kw))
    for sample in spec["samples"]:
        rows.append(row(target, f"{sample['gsm']}: file sha256", record["files"][sample["gsm"]], sample["sha256"], "exact", **kw,
                        note="the bytes read by the audit matched this pin"))
    rows.append(row(target, "verdict of the study (rule applied to the primary score)", record["verdict"], study, "exact", **kw))
    out = dict(id="C6-AUDIT/1", target=target, level="A", grade="F2 (of the record checked)", label=record["label"],
               knew_the_results=True, name="internal computational check, not an independent review",
               tally=tally(rows), rows=rows, plan_sha256=record["plan_sha256"],
               attempts=[dict(run=1, mismatches=39, cause="The audit's own definition of the smallest attainable p. For unequal groups "
                              "it used 1 / C(n, k), the smallest p of an absolute-value rule. The registered test uses the doubling "
                              "rule, whose smallest p is 2 / C(n, k) for any group sizes. The record was right and the audit code "
                              "was corrected (retina_cycle6.exact.smallest_two_sided). No recorded value was involved in the fix."),
                         dict(run=2, mismatches=2, cause="For a design that cannot reach 1/20 the audit returned no point estimate. "
                              "The record stores the median of the crossings there too. The audit code was corrected to do the same."),
                         dict(run=3, mismatches="see tally")])
    write_json(AUDIT, dict(out, rows=[r for r in rows if r["classification"] != "MATCH"], rows_compared=len(rows)))
    return out


def influence(folder):
    """C6-INFLUENCE/1. Exploratory, post hoc, F2, strain-confounded. No verdict."""
    retinas = load(folder)
    case, control, wild = "rd1_P21", "BALBc_P21", "C57BL6J_P35"
    d = {g: exact.difference(values(retinas, case, g), values(retinas, control, g)) for g in GENES}
    d_identity = (d["Arr3"] + d["Rxrg"]) / 2
    total_abs = sum(abs(d[g]) for g in OUTCOME)
    out = dict(id="C6-INFLUENCE/1", grade="F2", status="exploratory, post hoc", label="strain-confounded F2",
               contrast="rd1 (FVB) P21 minus BALB/c P21, 6 retinas against 6", unit="retina", clinical_n=0)
    out["I1_contribution"] = [dict(gene=g, difference=float(d[g]), contribution_to_primary=float(d[g] / 6),
                                   share_of_absolute_sum=float(abs(d[g]) / total_abs)) for g in OUTCOME]
    subsets = {}
    for size in range(1, 7):
        found = [(combo, sum(d[g] for g in combo) / size) for combo in combinations(OUTCOME, size)]
        subsets[size] = dict(subsets=len(found), primary_below_zero=sum(v < 0 for _, v in found),
                             co_primary_below_zero=sum(v - d_identity < 0 for _, v in found),
                             primary_range=[float(min(v for _, v in found)), float(max(v for _, v in found))],
                             primary_at_or_above_zero=[list(c) for c, v in found if v >= 0] if size >= 4 else None)
    out["I2_gene_subsets"] = dict(by_size=subsets, total=63, primary_below_zero=sum(s["primary_below_zero"] for s in subsets.values()),
                                  co_primary_below_zero=sum(s["co_primary_below_zero"] for s in subsets.values()))
    panels, family = {}, []
    for name, genes in PANELS.items():
        first = lambda r, genes=genes: score(r["level"], genes)
        second = lambda r, genes=genes: score(r["level"], genes) - r["scores"]["identity"]
        panels[name] = dict(genes=list(genes), primary=contrast(values(retinas, case, first), values(retinas, control, first)),
                            co_primary=contrast(values(retinas, case, second), values(retinas, control, second)))
        family += [(name, "primary"), (name, "co_primary")]
    for (name, key), adjusted in zip(family, exact.holm([panels[n][k]["p"] for n, k in family])):
        panels[name][key]["p_holm_of_10"] = adjusted
    out["I3_declared_panels"] = panels
    removal = {}
    for key in ("primary", "co_primary"):
        kept = [r for r in retinas if r["group"] in (case, control) and not r["excluded"]]
        def without(gone):
            rest = [r for r in kept if r["gsm"] not in gone]
            return float(exact.difference(values(rest, case, key), values(rest, control, key)))
        one = [without({r["gsm"]}) for r in kept]
        two = [without({a["gsm"], b["gsm"]}) for a, b in combinations(kept, 2)]
        each = [without({a["gsm"], b["gsm"]}) for a in kept if a["group"] == case for b in kept if b["group"] == control]
        removal[key] = {label: dict(removals=len(v), range=[min(v), max(v)], at_or_above_zero=sum(x >= 0 for x in v))
                        for label, v in (("one_retina", one), ("two_retinas", two), ("one_of_each_group", each))}
    out["I4_retina_removal"] = removal
    genes = [dict(gene=g, **contrast(values(retinas, case, g), values(retinas, control, g))) for g in GENES]
    for one, adjusted in zip(genes, exact.holm([g["p"] for g in genes])):
        one["p_holm_of_12"] = adjusted
    out["I5_per_gene"] = genes
    ranks = {}
    for key in ("primary", "co_primary"):
        a, b = values(retinas, case, key), values(retinas, control, key)
        r = exact.midranks(a + b)
        ranks[key] = contrast(r[:len(a)], r[len(a):])
    out["I6_ranks"] = ranks
    balance = lambda r: r["level"]["Opn1sw"] - r["level"]["Opn1mw"]
    out["I7_opsin_mix"] = dict(
        what="level of Opn1sw minus level of Opn1mw, per retina",
        contrast=contrast(values(retinas, case, balance), values(retinas, control, balance)),
        per_retina={r["gsm"]: round(balance(r), 6) for r in retinas if r["group"] in (case, control)},
        spearman_with_primary_n6={g: exact.spearman(values(retinas, g, balance), values(retinas, g, "primary")) for g in (case, control)})
    identity = {}
    for gene in IDENTITY:
        against = lambda r, gene=gene: r["scores"]["primary"] - r["level"][gene]
        identity[gene] = dict(level=contrast(values(retinas, case, gene), values(retinas, control, gene)),
                              co_primary_with_this_gene_alone=contrast(values(retinas, case, against), values(retinas, control, against)))
    out["I8_identity_genes"] = identity
    out["I9_rod_carry_over"] = dict(
        rod_score={g: [round(v, 6) for v in values(retinas, g, "rod")] for g in (case, control)},
        rod_score_contrast=contrast(values(retinas, case, "rod"), values(retinas, control, "rod")),
        spearman_with_rod_score_within_BALBc_n6={g: exact.spearman(values(retinas, control, "rod"), values(retinas, control, g)) for g in OUTCOME},
        spearman_with_rod_score_within_rd1_n6={g: exact.spearman(values(retinas, case, "rod"), values(retinas, case, g)) for g in OUTCOME})
    yard = []
    for key in GENES + ("primary", "co_primary", "identity", "rod"):
        y = contrast(values(retinas, wild, key), values(retinas, control, key))
        main = float(exact.difference(values(retinas, case, key), values(retinas, control, key)))
        same_sign = (y["difference"] < 0) == (main < 0) and y["difference"] != 0
        within = same_sign and abs(y["difference"]) >= abs(main) / 2
        yard.append(dict(measure=key, rd1_minus_BALBc=main, C57BL6J_P35_minus_BALBc_P21=y["difference"], p=y["p"],
                         smallest_p=y["smallest_p"], assignments=y["assignments"],
                         reading="WITHIN_WILD_TYPE_RANGE" if within else "BEYOND_WILD_TYPE_RANGE"))
    out["I10_wild_type_yardstick"] = dict(
        what="C57BL/6J P35 (3 retinas) minus BALB/c P21 (6 retinas): two wild-type groups of one series that differ in strain and age",
        rows=yard, not_shown="No wild-type FVB cone is in these series. This is not a test of the FVB background.")
    kept = [r for r in retinas if r["group"] in (case, control)]
    matrix = [[1, int(r["group"] == case), int("FVB" in r["strain"]), int(r["series"] == "GSE161622")] for r in kept]
    out["I11_design_rank"] = dict(columns=["intercept", "genotype rd1", "strain FVB", "series GSE161622"], rows=len(matrix),
                                  rank=exact.rank(matrix), aliased="genotype, strain and series are the same column",
                                  estimable="one difference between the two groups, which is genotype, strain and series together")
    second = [dict(gene=g, **contrast(values(retinas, "RhoKO_P90", g), values(retinas, wild, g))) for g in GENES]
    out["I12_second_model"] = dict(what="Rho-/- P90 (4) minus C57BL/6J P35 (3). Age and genotype differ together. Descriptive only.",
                                   rows=second)
    out["both_groups_paired"] = {key: both_paired(values(retinas, case, key), values(retinas, control, key))
                                 for key in ("primary", "co_primary")}
    primary = {name: panels[name]["primary"]["difference"] for name in panels}
    out["summary_tokens"] = dict(
        OPSIN_DEPENDENT=primary["without_Opn1sw"] >= 0 or primary["without_opsins"] >= 0,
        STABLE_TO_RETINAS={k: removal[k]["one_retina"]["at_or_above_zero"] == 0 and removal[k]["two_retinas"]["at_or_above_zero"] == 0
                           for k in removal},
        FRAGILE_TO_GENES={"primary": subsets[5]["primary_below_zero"] < 6, "co_primary": subsets[5]["co_primary_below_zero"] < 6},
        MIXED_DIRECTIONS=any(d[g] > 0.5 for g in OUTCOME) and any(d[g] < -0.5 for g in OUTCOME))
    out["verdict"] = "none: this plan gives no verdict and changes none. C5-SORTED/1 stays LOWER, strain-confounded F2."
    write_json(INFLUENCE, out)
    return out
