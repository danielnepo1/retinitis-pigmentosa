"""C6-SIGNALS/1. O01: candidate molecular patterns. O02: discordant genes and the rivals of a compensatory reading.

Descriptive, F2, exploratory. No open contrast has a light response paired with expression, so nothing here is a
signature of function. The synthetic example is F1 and is written to a file of its own.
"""

from math import log2
import json
import random
import statistics

from . import DATA, RESULTS, ROOT, artifact_audit as aa, custody, exact, sorted_audit as sa
from .util import write_csv, write_json

PRODUCTS = DATA / "products"
GENES, REFERENCE, OPSINS = list(sa.OUTCOME), list(sa.IDENTITY), ("Opn1mw", "Opn1sw")
GAP = log2(1.5)
RIVALS = ("strain or batch", "cone subtype mixture", "retinal region", "rod carry-over in the sorted fraction", "depth",
          "compositional effect", "remodelling with disease", "compensatory response")
NO_FUNCTION = "none: no light response was measured in the same unit"


def _sd(values):
    return statistics.stdev(values) if len(values) > 1 else None


def sorted_contexts(folder):
    retinas, known = sa.load(folder), json.loads((RESULTS / "C6-INFLUENCE-1.json").read_text(encoding="utf-8"))
    tested = {"rd1_P21": {r["gene"]: r for r in known["I5_per_gene"]}, "RhoKO_P90": {r["gene"]: r for r in known["I12_second_model"]["rows"]}}
    out = []
    for key, case, control, label, confound in (
            ("sorted_rd1", "rd1_P21", "BALBc_P21", "Sorted cones, rd1 (FVB) P21 minus BALB/c P21", "genotype, strain and series change together"),
            ("sorted_RhoKO", "RhoKO_P90", "C57BL6J_P35", "Sorted cones, Rho-/- P90 minus C57BL/6J P35", "genotype and age change together")):
        kept = [r for r in retinas if r["group"] in (case, control) and not r["excluded"]]
        genes = {}
        for g in GENES + REFERENCE:
            a, b = sa.values(retinas, case, g), sa.values(retinas, control, g)
            interval, old = exact.shift_set(a, b), tested[case].get(g, {})
            genes[g] = dict(state="used", difference=float(exact.difference(a, b)), sd_case=_sd(a), sd_control=_sd(b), p=old.get("p"),
                            p_holm=old.get("p_holm_of_12"), smallest_p=old.get("smallest_p"),
                            interval=[float(interval["low"]), float(interval["high"])] if interval["finite"] else None,
                            smallest_cpm=min(2 ** r["level"][g] - 1 for r in kept))
        out.append(dict(key=key, label=label, tissue="sorted cones", unit="retina (1,000 sorted cones each)",
                        n=dict(case=len(sa.values(retinas, case, GENES[0])), control=len(sa.values(retinas, control, GENES[0]))),
                        scale="log2(counts per million + 1)", genes=genes, confound=confound, function=NO_FUNCTION,
                        cone_identification="FACS of cones labelled by a viral reporter (H2BGFP); no gene of the outcome selects the cells",
                        viability="cells that took up the virus, kept the reporter and survived dissociation; cone survival in the retina was not counted",
                        circular=[]))
    rd1 = [r for r in retinas if r["group"] in ("rd1_P21", "BALBc_P21") and not r["excluded"]]
    within = {group: {g: exact.spearman([r["level"]["Pde6c"] for r in rd1 if r["group"] == group], [r["level"][g] for r in rd1 if r["group"] == group])
                      for g in GENES if g != "Pde6c"} for group in ("rd1_P21", "BALBc_P21")}
    return out, within


def bulk_contexts(folder):
    spec, reg, out = aa.plan(), custody.register(), []
    for dataset in spec["datasets"]:
        if dataset["held"]:
            continue
        table = aa.load(folder, dataset, reg)
        for one in dataset["contrasts"]:
            columns, k = one["control"] + one["case"], len(one["control"])
            level, genes = aa.levels(table, GENES + REFERENCE, columns), {}
            for g, found in level.items():
                if not isinstance(found, list):
                    genes[g] = dict(state=found)
                    continue
                base, top = sum(found[:k]) / k, sum(found[k:]) / (len(columns) - k)
                if base <= 0 or top <= 0 or (table["kind"] == "count_like" and base < spec["rule"]["floor"]):
                    genes[g] = dict(state="below_floor")
                    continue
                logs = [log2(v / base) if v > 0 else None for v in found]
                genes[g] = dict(state="used", difference=log2(top / base), p=None, p_holm=None, smallest_p=None, interval=None,
                                sd_control=None if None in logs[:k] else _sd(logs[:k]), sd_case=None if None in logs[k:] else _sd(logs[k:]))
            out.append(dict(key=f"bulk_{dataset['id']}_{len(out)}", label=f"Bulk retina, {dataset['id']}, {one['name']}", tissue="whole retina",
                            unit=dataset["unit"], n=dict(case=len(columns) - k, control=k), genes=genes, function=NO_FUNCTION,
                            scale="log2 of the ratio of group means, on the registered scale of the series",
                            confound="a change in whole retina can be a change in the number of cones",
                            cone_identification="none: whole tissue", viability="not measured",
                            circular=["Gnat2"]))
    return out


def d03_context():
    first = json.loads((ROOT / "manifests/discovery/cycle3/subsets.json").read_text(encoding="utf-8"))["rows"][0]
    genes = {g: dict(state="used", difference=first["cone"]["genes"][g], sd_case=None, sd_control=None, p=None, p_holm=None,
                     smallest_p=dict(exact="1/3", value=0.333333), interval=None) for g in ("Gnat2", "Cnga3", "Pde6c")}
    genes.update({g: dict(state="not_stored") for g in GENES + REFERENCE if g not in genes})
    return dict(key="single_cell_rd10", label="Single-cell rd10 against wild type (D03), shared cone calls, stored aggregates", tissue="cells called cones",
                unit="mouse (4, one library each)", n=dict(case=2, control=2), genes=genes, function=NO_FUNCTION,
                scale="log2 ratio of pooled counts over the shared cone calls",
                confound="two mice per group; the calls of cones use marker genes of the same cascade",
                cone_identification="computational calls from expression", viability="cells that survived dissociation and capture",
                circular=[])


def direction(value):
    return "NOT_COMPUTABLE" if value is None else "LOWER" if value < 0 else "HIGHER" if value > 0 else "ZERO"


def describe(context):
    """Candidates, reference check and values relative to the identity genes, for one context."""
    g = context["genes"]
    d = {name: one.get("difference") for name, one in g.items()}
    both = all(d.get(r) is not None for r in REFERENCE)
    identity = (d["Arr3"] + d["Rxrg"]) / 2 if both else None
    gap = abs(d["Arr3"] - d["Rxrg"]) if both else None
    reference = dict(Arr3=d.get("Arr3"), Rxrg=d.get("Rxrg"), gap=gap, identity_mean=identity,
                     token="NOT_COMPUTABLE" if not both else
                     "REFERENCE_DISCORDANT" if d["Arr3"] * d["Rxrg"] < 0 or gap > GAP else "REFERENCE_CONCORDANT")
    six = [d.get(x) for x in GENES]
    panel = sum(six) / 6 if all(v is not None for v in six) else None
    s = d["Gnat2"] - (d["Cnga3"] + d["Pde6c"]) / 2 if all(d.get(x) is not None for x in ("Gnat2", "Cnga3", "Pde6c")) else None
    candidates = {x: dict(kind="single_gene", difference=d.get(x), relative=None if identity is None or d.get(x) is None else d[x] - identity) for x in GENES}
    candidates["six-gene mean of C5-SORTED/1"] = dict(kind="registered_panel", difference=panel, relative=None if identity is None or panel is None else panel - identity,
                                                     note=None if panel is not None else "not all six genes are usable here: " + ", ".join(x for x, v in zip(GENES, six) if v is None))
    candidates["S = G - (C + P)/2 of the Observatory"] = dict(kind="observatory_contrast", difference=s, relative=s,
                                                              note="a contrast inside the cascade: a common factor of the three genes cancels")
    return reference, candidates


def rivals(gene, ctx, yardstick, carry, second, within):
    """Status of each rival for one gene in the sorted rd1 contrast, by the rules of the plan. Returns {rival: (status, evidence)}."""
    one, d = ctx["genes"][gene], ctx["genes"][gene]["difference"]
    identity = (ctx["genes"]["Arr3"]["difference"] + ctx["genes"]["Rxrg"]["difference"]) / 2
    relative, out = d - identity, {}
    y = yardstick[gene]
    out["strain or batch"] = ("SUFFICIENT_ALONE" if y["reading"] == "WITHIN_WILD_TYPE_RANGE" else "ALIASED",
                              f"Two wild-type groups (C57BL/6J P35 minus BALB/c P21) differ by {y['C57BL6J_P35_minus_BALBc_P21']:+.3f}; rd1 minus BALB/c is {d:+.3f}. "
                              "Genotype, strain and series are one column of the design. No wild-type FVB cone is in these series.")
    out["cone subtype mixture"] = ("ALIASED", "The gene is an opsin, the marker of a cone subtype: its level can be a share of cells.") if gene in OPSINS else \
        ("NOT_EXCLUDED", "The balance of the two opsins differs between the groups (C6-INFLUENCE/1, I7). Whether this gene differs between cone subtypes is not measured here.")
    out["retinal region"] = ("NOT_TESTABLE_HERE", "The region of the sorted cells is not recorded; whole retinas were dissociated.")
    rod = f"Rod transcripts are far more abundant in the wild-type libraries (rod score difference {carry['difference']:+.3f}). Dilution by rod RNA lowers every cone gene in the wild-type libraries, so it can only raise rd1 minus wild type. "
    if d < 0:
        out["rod carry-over in the sorted fraction"] = ("EVIDENCE_AGAINST", rod + "This gene is lower in rd1.")
    else:
        kept = relative > 0 and abs(relative) >= abs(d) / 2
        out["rod carry-over in the sorted fraction"] = ("EVIDENCE_AGAINST" if kept else "NOT_EXCLUDED",
                                                        rod + f"The two identity genes, diluted alike, change by {identity:+.3f} on average; relative to them this gene changes by {relative:+.3f}.")
    out["depth"] = ("EVIDENCE_AGAINST" if one["smallest_cpm"] >= 16 else "NOT_EXCLUDED",
                    f"Smallest level of the gene in any of the 12 libraries: {one['smallest_cpm']:.1f} per million. The scale adds 1 per million before the logarithm.")
    kept = relative * d > 0 and abs(relative) >= abs(d) / 2
    out["compositional effect"] = ("EVIDENCE_AGAINST" if kept else "NOT_EXCLUDED",
                                   f"Relative to the mean of Arr3 and Rxrg the difference is {relative:+.3f} against {d:+.3f}. The two identity genes move in opposite directions in this contrast, so the reference itself is not stable.")
    out["remodelling with disease"] = ("ALIASED", "One age, no intervention: a change caused by degeneration cannot be told from a response to it, nor either of them from strain.")
    other = second["genes"][gene]["difference"]
    same = other * d > 0
    out["compensatory response"] = ("NOT_EXCLUDED",
                                    f"Not needed to explain the data where strain alone suffices. In the second model (Rho-/- against C57BL/6J) the gene changes by {other:+.3f}, "
                                    f"{'the same' if same else 'the opposite'} direction. No measurement links the level of this gene to a better response or to survival.")
    return out, relative, same


def sheet(gene, status, d, relative, same, second, bulk_relative, within):
    strain = status["strain or batch"][0] == "SUFFICIENT_ALONE"
    lower = sum(v < 0 for v in bulk_relative)
    return dict(
        gene=gene, observed=f"{'A rise' if d > 0 else 'A fall'} was observed in sorted rd1 cones against BALB/c cones ({d:+.3f} log2, six retinas against six).",
        favoured=("A difference between strains or ages: two wild-type groups differ in the same direction by at least half as much."
                  if strain else "None can be favoured. Genotype, strain and series are one column of the design."),
        strongest_rival=("An effect of the rd1 mutation on cones, as remodelling or as a response to injury, which this design cannot separate from strain."
                         if strain else "A difference between strains. The wild-type comparison available is C57BL/6J against BALB/c, not FVB."),
        contrary_result=(f"In Rho-/- against C57BL/6J the gene changes by {second:+.3f}, the opposite direction." if not same else
                         f"None in the second sorted model, where the direction is the same ({second:+.3f}).") +
                        f" In whole retina, relative to the identity genes, it is lower in {lower} of {len(bulk_relative)} contrasts where it can be computed.",
        within_group=None if gene == "Pde6c" else
        f"Spearman correlation with Pde6c across six retinas: {within['rd1_P21'][gene]:+.2f} inside rd1 and {within['BALBc_P21'][gene]:+.2f} inside BALB/c (descriptive, n = 6 each).",
        would_change="Wild-type FVB cones sorted by the same protocol; the same gene in the same mutation on a second background; the animal of each retina; "
                     "a light response per living cone measured in the same unit as the RNA.",
        limit="RNA of 1,000 sorted cones per retina. Not protein, not enzyme activity, not a light response, not a cell count. One age.")


def loso(seed, slope, studies=6, units=8):
    """F1. Error on a held-out study with and without one predictor. Pure arithmetic on simulated numbers."""
    rng, data = random.Random(seed), []
    for _ in range(studies):
        offset = rng.gauss(0, 0.5)
        rows = [(x, offset + slope * x + rng.gauss(0, 0.5)) for x in (rng.gauss(0, 1) for _ in range(units))]
        data.append(rows)
    differences = []
    for held in range(studies):
        train = [row for i, rows in enumerate(data) if i != held for row in rows]
        mx, my = sum(x for x, _ in train) / len(train), sum(y for _, y in train) / len(train)
        b = sum((x - mx) * (y - my) for x, y in train) / sum((x - mx) ** 2 for x, _ in train)
        without = sum(abs(y - my) for _, y in data[held]) / units
        with_panel = sum(abs(y - (my + b * (x - mx))) for x, y in data[held]) / units
        differences.append(with_panel - without)
    better = sum(v < 0 for v in differences)
    tail = sum(1 for mask in range(2 ** studies) if abs(bin(mask).count("1") - studies / 2) >= abs(better - studies / 2))
    return dict(seed=seed, true_slope=slope, studies=studies, units_per_study=units, mean_error_with_minus_without=sum(differences) / studies,
                per_held_out_study=differences, studies_where_the_panel_helps=better, sign_test_p=f"{tail}/{2 ** studies}")


def synthetic_example():
    out = dict(id="C6-SIGNALS/1 synthetic example", grade="F1", clinical_n=0,
               what="Leave-one-study-out error with and without a panel. The model is fitted on the other studies only; the unit of uncertainty is the study.",
               says_nothing_about="biology. The numbers are simulated. It shows the evaluation that real data would need: at least two independent studies with one outcome measured outside RNA.",
               informative=loso(601, 0.8), uninformative=loso(602, 0.0))
    write_json(PRODUCTS / "O01" / "synthetic_example_F1.json", out)
    return out


def signals(folder):
    sorted_ctx, within = sorted_contexts(folder)
    contexts = sorted_ctx + bulk_contexts(folder) + [d03_context()]
    known = json.loads((RESULTS / "C6-INFLUENCE-1.json").read_text(encoding="utf-8"))
    rows, evidence, stability, references = [], [], {}, {}
    rd1 = {g: contexts[0]["genes"][g]["difference"] for g in GENES}
    total_abs = sum(abs(v) for v in rd1.values())
    for ctx in contexts:
        reference, candidates = describe(ctx)
        references[ctx["key"]] = dict(label=ctx["label"], **reference)
        for name, one in candidates.items():
            g = ctx["genes"].get(name, {})
            entry = stability.setdefault(name, dict(LOWER=0, HIGHER=0, ZERO=0, NOT_COMPUTABLE=0, relative_LOWER=0, relative_HIGHER=0, relative_NOT_COMPUTABLE=0))
            entry[direction(one["difference"])] += 1
            entry["relative_" + direction(one["relative"]).replace("ZERO", "NOT_COMPUTABLE")] += 1
            rows.append(dict(candidate=name, kind=one["kind"], context=ctx["label"], tissue=ctx["tissue"], unit=ctx["unit"], n_case=ctx["n"]["case"],
                             n_control=ctx["n"]["control"], scale=ctx["scale"], difference_log2=one["difference"], direction=direction(one["difference"]),
                             relative_to_identity_log2=one["relative"], direction_relative=direction(one["relative"]), p=g.get("p"), p_holm=g.get("p_holm"),
                             smallest_p=g.get("smallest_p"), reference_token=reference["token"], circular_in_source=name in ctx["circular"],
                             cone_identification=ctx["cone_identification"], viability_evidence=ctx["viability"], paired_function=ctx["function"],
                             level="DESCRIPTIVE", status="BLOCKED_NO_PAIRED_FUNCTION for the functional level", confound=ctx["confound"],
                             note=one.get("note") or g.get("state", "") if g.get("state", "used") != "used" or one.get("note") else ""))
        six = all(ctx["genes"][x].get("difference") is not None for x in GENES)
        for x in GENES:
            g = ctx["genes"][x]
            if g.get("difference") is None:
                evidence.append(dict(gene=x, context=ctx["label"], state=g["state"]))
                continue
            evidence.append(dict(gene=x, context=ctx["label"], state="used", unit=ctx["unit"], n_case=ctx["n"]["case"], n_control=ctx["n"]["control"],
                                 difference_log2=g["difference"], direction=direction(g["difference"]), sd_case=g["sd_case"], sd_control=g["sd_control"],
                                 interval_low=g["interval"][0] if g["interval"] else None, interval_high=g["interval"][1] if g["interval"] else None,
                                 p=g["p"], p_holm=g["p_holm"], smallest_p=g["smallest_p"], contribution_to_six_gene_mean=g["difference"] / 6 if six else None,
                                 is_opsin=x in OPSINS, relative_to_identity_log2=candidates[x]["relative"], reference_token=reference["token"],
                                 same_direction_as_sorted_rd1=g["difference"] * rd1[x] > 0, confound=ctx["confound"]))
    yardstick = {r["measure"]: r for r in known["I10_wild_type_yardstick"]["rows"]}
    carry = known["I9_rod_carry_over"]["rod_score_contrast"]
    matrix, sheets = [], []
    for x in GENES:
        status, relative, same = rivals(x, contexts[0], yardstick, carry, contexts[1], within)
        for rival in RIVALS:
            matrix.append(dict(gene=x, rival=rival, status=status[rival][0], evidence=status[rival][1], contrast=contexts[0]["label"]))
        bulk_relative = [e["relative_to_identity_log2"] for e in evidence if e["gene"] == x and e["context"].startswith("Bulk") and e.get("relative_to_identity_log2") is not None]
        sheets.append(dict(sheet(x, status, rd1[x], relative, same, contexts[1]["genes"][x]["difference"], bulk_relative, within),
                           share_of_absolute_sum=abs(rd1[x]) / total_abs, statuses={r: status[r][0] for r in RIVALS}))
    f = lambda v: v["exact"] if isinstance(v, dict) and "exact" in v else (round(v, 6) if isinstance(v, float) else v)
    flat = lambda table: [{k: f(v) for k, v in row.items()} for row in table]
    columns_1 = ["candidate", "kind", "context", "tissue", "unit", "n_case", "n_control", "scale", "difference_log2", "direction", "relative_to_identity_log2",
                 "direction_relative", "p", "p_holm", "smallest_p", "reference_token", "circular_in_source", "cone_identification", "viability_evidence",
                 "paired_function", "level", "status", "confound", "note"]
    columns_2 = ["gene", "context", "state", "unit", "n_case", "n_control", "difference_log2", "direction", "sd_case", "sd_control", "interval_low",
                 "interval_high", "p", "p_holm", "smallest_p", "contribution_to_six_gene_mean", "is_opsin", "relative_to_identity_log2", "reference_token",
                 "same_direction_as_sorted_rd1", "confound"]
    write_csv(PRODUCTS / "O01" / "signature_candidates.csv", flat(rows), columns_1)
    write_csv(PRODUCTS / "O02" / "compensation_evidence.csv", flat(evidence), columns_2)
    write_csv(PRODUCTS / "O02" / "rival_explanations.csv", matrix, ["gene", "rival", "status", "evidence", "contrast"])
    out = dict(id="C6-SIGNALS/1", grade="F2", status="exploratory, post hoc, descriptive", verdict="none", clinical_n=0,
               contexts=[dict(key=c["key"], label=c["label"], unit=c["unit"], n=c["n"], confound=c["confound"], function=c["function"],
                              cone_identification=c["cone_identification"], viability=c["viability"]) for c in contexts],
               functional_level="BLOCKED_NO_PAIRED_FUNCTION", out_of_sample_error="NOT_ESTIMABLE: one study per model and no outcome outside RNA",
               reference_genes=references, direction_stability=stability, within_group_spearman_with_Pde6c=within,
               pde6c_gnat2=dict(sorted_rd1=dict(Pde6c=rd1["Pde6c"], Gnat2=rd1["Gnat2"]),
                                sorted_RhoKO={x: contexts[1]["genes"][x]["difference"] for x in ("Pde6c", "Gnat2")},
                                single_cell_rd10={x: contexts[-1]["genes"][x]["difference"] for x in ("Pde6c", "Gnat2")},
                                bulk=[dict(context=c["label"], Pde6c=c["genes"]["Pde6c"].get("difference"), Gnat2=c["genes"]["Gnat2"].get("difference"))
                                      for c in contexts if c["key"].startswith("bulk")]),
               gene_sheets=sheets, rival_matrix=matrix,
               minimal_data_needed=["a light response measured on cones, in the same unit as the RNA", "a count of living cones in that unit",
                                    "at least two independent studies with that outcome", "the animal of every sample"],
               wording="molecular pattern associated with the group; not a signature of function, of recovery, or a validated biomarker")
    write_json(RESULTS / "C6-SIGNALS-1.json", out)
    synthetic_example()
    return out
