"""C6-MODELS/1 (front 6D): benchmark of reading rules on synthetic tables, the decomposition of D02, the didactic mixture (O04),
the evidence matrix of profiles (O06) and the identifiability of survival, function and mechanism pairs (O07).

Everything simulated here is F1, in arbitrary units. The evidence matrix restates published claims and exploratory results.
"""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import sqrt
import csv
import json

from . import CLINICAL_N, DATA, RESULTS, ROOT
from . import sim_evaluator as ev
from . import sim_generator as gen
from .util import write_csv, write_json

PRODUCTS = DATA / "products"
BENCH_COLUMNS = ["design", "scenario", "truth_per_cone_outcome_lower", "rule", "n", "SURVIVES", "ARTIFACT", "INDETERMINATE", "wrong_calls", "wrong_rate",
                 "wrong_low", "wrong_high", "abstention_rate", "abstention_low", "abstention_high", "calls_made", "wrong_among_calls", "correct_calls",
                 "wrong_by_seed", "grade"]


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    centre, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def benchmark(limit=None):
    """Every scenario, design, seed and rule of the plan. The evaluator receives the table only."""
    spec, rule, rows, readings = gen.plan(), ev.registered_rule(), [], 0
    seeds = [gen.allowed(s) for s in spec["seeds"]["development"]]
    for design, settings in spec["designs"].items():
        size, replicates = int(design.split("v")[0]), limit or settings["replicates_per_seed"]
        for name, scenario in spec["scenarios"].items():
            counts = {seed: {r: Counter() for r in ev.RULES} for seed in seeds}
            for seed in seeds:
                for table, one, _ in gen.stream(name, size, seed, replicates, spec):
                    verdicts, _ = ev.judge(table, one, rule)
                    readings += 2
                    for r, verdict in verdicts.items():
                        counts[seed][r][verdict] += 1
            wrong_token = "ARTIFACT" if scenario["truth"] else "SURVIVES"
            right_token = "SURVIVES" if scenario["truth"] else "ARTIFACT"
            for r in ev.RULES:
                total = sum((counts[seed][r] for seed in seeds), Counter())
                n, wrong, silent = sum(total.values()), total[wrong_token], total["INDETERMINATE"]
                low, high = wilson(wrong, n)
                a_low, a_high = wilson(silent, n)
                rows.append(dict(design=design, scenario=name, truth_per_cone_outcome_lower=scenario["truth"], rule=r, n=n, SURVIVES=total["SURVIVES"],
                                 ARTIFACT=total["ARTIFACT"], INDETERMINATE=silent, wrong_calls=wrong, wrong_rate=round(wrong / n, 6),
                                 wrong_low=round(low, 6), wrong_high=round(high, 6), abstention_rate=round(silent / n, 6),
                                 abstention_low=round(a_low, 6), abstention_high=round(a_high, 6), calls_made=n - silent,
                                 wrong_among_calls=f"{wrong}/{n - silent}", correct_calls=total[right_token],
                                 wrong_by_seed="; ".join(f"{seed}: {counts[seed][r][wrong_token]}/{sum(counts[seed][r].values())}" for seed in seeds),
                                 grade="F1"))
    worst = {}
    for row in rows:
        key = (row["design"], row["rule"])
        if key not in worst or row["wrong_rate"] > worst[key]["wrong_rate"]:
            worst[key] = row
    return rows, dict(readings=readings, seeds=seeds, partial=limit is not None,
                      worst=[dict(design=d, rule=r, scenario=w["scenario"], wrong=f"{w['wrong_calls']}/{w['n']}", wrong_rate=w["wrong_rate"],
                                  interval=[w["wrong_low"], w["wrong_high"]]) for (d, r), w in sorted(worst.items())])


# ---------------------------------------------------------------- O04: the didactic mixture

def mixture_mean(counts, recovered, levels):
    """Mean signal of the captured cells: counts by subtype, share recovered by subtype, level per cell by subtype."""
    captured = [F(n) * F(r) for n, r in zip(counts, recovered)]
    return sum(c * F(x) for c, x in zip(captured, levels)) / sum(captured), [c / sum(captured) for c in captured]


def mixture():
    one, _ = mixture_mean([80, 20], [1, 1], [100, 20])
    two, _ = mixture_mean([20, 80], [1, 1], [100, 20])
    fixed, _ = mixture_mean([80, 20], [1, 1], [40, 20])
    other, _ = mixture_mean([20, 80], [1, 1], [20, 40])
    biased, weights = mixture_mean([80, 20], [F(1, 16), 1], [100, 20])
    assert (one, two, fixed, other, biased) == (84, 36, 36, 36, 36)
    return dict(
        id="C6-MODELS/1 O04", grade="F1", units="arbitrary units; two synthetic samples, not one cell that becomes another and not a natural history",
        subtypes=dict(A=100, B=20),
        steps=["sample 1: (80 x 100 + 20 x 20) / 100 = 84", "sample 2: (20 x 100 + 80 x 20) / 100 = 36", "difference: 36 - 84 = -48",
               "relative fall: 48 / 84 = 4/7 = 57.14 per cent, with the level of each subtype unchanged",
               "fixed composition: (80 x 40 + 20 x 20) / 100 = 36, the same mean with the level of A changed"],
        means=dict(sample_1=str(one), sample_2=str(two), difference=str(two - one), relative_fall=str((one - two) / one),
                   relative_fall_per_cent=round(float((one - two) / one * 100), 2), fixed_composition=str(fixed)),
        explanations_of_a_mean_of_36=[
            dict(name="composition only", counts=[20, 80], recovered=[1, 1], levels=[100, 20]),
            dict(name="levels only", counts=[80, 20], recovered=[1, 1], levels=[40, 20]),
            dict(name="composition and levels", counts=[20, 80], recovered=[1, 1], levels=[20, 40]),
            dict(name="capture only", counts=[80, 20], recovered=["1/16", 1], levels=[100, 20],
                 note=f"the tissue did not change; A cells were recovered sixteen times less often; observed shares {weights[0]} and {weights[1]}")],
        observation=[
            dict(observed="the mean only", separates="nothing", why="all four explanations give 36; any shares and levels with the same weighted sum fit"),
            dict(observed="the mean and the shares of the captured cells", separates="levels only (shares 80/20) from the other three (shares 20/80)",
                 why="with the shares known, one equation still holds two unknown levels: 0.2 a + 0.8 b = 36 is met by (100, 20) and by (20, 40); "
                     "and captured shares do not tell a change of the tissue from a change of capture"),
            dict(observed="the mean and the profile of each subtype", separates="composition only, levels only, and composition and levels",
                 why="the levels are read directly; capture only still gives the same table as composition only, and is told apart only by counts "
                     "that do not depend on capture")],
        still_open="With subtype profiles, a change of the tissue and a change of capture remain the same table.", clinical_n=CLINICAL_N)


# ---------------------------------------------------------------- D02: Y = C + U + M + B + e

LATENT = ("C", "U", "M", "B")
CHANNELS = dict(Y=[1, 1, 1, 1], K=[1, 0, 0, 0], X=[0, 1, 1, 1], Z=[0, 0, 0, 1], W=[0, 0, 1, 0], K_shared=[1, 0, 0, 1])
TARGETS = dict(C=[1, 0, 0, 0], U=[0, 1, 0, 0], M=[0, 0, 1, 0], B=[0, 0, 0, 1], R=[0, 1, 1, 0])
TEMPLATES = dict(A_rod_loss=[-1, 0, 0, 0], B_regulation=[0, -1, 0, 0], C_capture=[0, 0, 0, -1], D_mixture=[0, 0, -1, 0],
                 E_combination=[F(-1, 2), F(-1, 4), F(-1, 8), F(-1, 8)], F_cancellation=[-1, 1, 0, 0], G_nothing=[0, 0, 0, 0])
DESIGNS = [("Y",), ("Y", "K"), ("Y", "K", "X"), ("Y", "K", "X", "Z"), ("Y", "K", "X", "Z", "W"), ("Y", "K_shared"), ("Y", "K_shared", "X"),
           ("Y", "K_shared", "Z"), ("Y", "K", "Z")]


def rank(rows):
    rows, r = [[F(v) for v in row] for row in rows], 0
    for column in range(len(rows[0]) if rows else 0):
        pivot = next((i for i in range(r, len(rows)) if rows[i][column] != 0), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        rows[r] = [v / rows[r][column] for v in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][column] != 0:
                rows[i] = [a - rows[i][column] * b for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def d02():
    out = []
    for design in DESIGNS:
        rows = [CHANNELS[c] for c in design]
        base = rank(rows)
        reading = lambda vector: tuple(sum(F(a) * F(b) for a, b in zip(CHANNELS[c], vector)) for c in design)
        seen = {}
        for name, vector in TEMPLATES.items():
            seen.setdefault(reading(vector), []).append(name)
        out.append(dict(channels=list(design), rank=base, of=len(LATENT), identified=[t for t, v in TARGETS.items() if rank(rows + [v]) == base],
                        not_identified=[t for t, v in TARGETS.items() if rank(rows + [v]) != base],
                        collisions=[names for names in seen.values() if len(names) > 1]))
    e, intervals = TEMPLATES["E_combination"], []
    r_true = e[1] + e[2]
    for radius in (F(0), F(1, 8), F(1, 4), F(1, 2)):
        low, high = r_true - 3 * radius, r_true + 3 * radius
        intervals.append(dict(error_radius_per_channel=str(radius), interval_of_R=[str(low), str(high)], contains_zero=low <= 0 <= high,
                              reading="abstain" if low <= 0 <= high else "R is below zero"))
    return dict(id="C6-MODELS/1 D02", grade="F1", equation="Y = C + U + M + B + e",
                reference="Wild type. The interaction between weights and stratum means is assigned to U, as in the protocol of Cycle 3.",
                not_the_marker_index="C is the contrast of log2 rod to cone number ratios. It is not the marker index of Cycle 5.",
                channels={k: dict(zip(LATENT, v)) for k, v in CHANNELS.items()},
                templates={k: dict(zip(LATENT, [str(F(x)) for x in v])) for k, v in TEMPLATES.items()},
                same_Y={str(y): names for y, names in _group(lambda v: sum(F(x) for x in v)).items()},
                designs=out, imperfect_counts=dict(rule="R = U + M = Y - K - Z, each channel within its error radius, so R within three radii",
                                                   template="E_combination", R=str(r_true), intervals=intervals),
                common_support="When a stratum is missing in one group, the reweighting that defines M has no value for it. Channel W is then "
                               "unavailable and only R = U + M is read: see the designs without W.", clinical_n=CLINICAL_N)


def _group(function):
    out = {}
    for name, vector in TEMPLATES.items():
        out.setdefault(function(vector), []).append(name)
    return out


# ---------------------------------------------------------------- O07: survival and function

PRESERVED = F(4, 5)


def quadrant(survival, function):
    if survival is None or function is None:
        return "NOT_EVALUABLE"
    return ("SURVIVAL_PRESERVED" if F(survival) >= PRESERVED else "SURVIVAL_REDUCED") + "+" + \
        ("FUNCTION_PRESERVED" if F(function) >= PRESERVED else "FUNCTION_REDUCED")


def saturating(x, k):
    return (F(x) / (F(x) + k)) / (1 / (1 + k))


def survival_function():
    k, rows = F(1, 10), []
    for name, s, q in (("reference", F(1), F(1)), ("survival only", F(1, 2), F(1)), ("response only", F(1), F(1, 2)), ("both", F(1, 2), F(1, 2))):
        rows.append(dict(condition=name, cohort_count=s, response_per_remaining_cone=q, summed_current=s * q, output_linear=s * q,
                         output_saturating=saturating(s * q, k), quadrant=quadrant(s, q)))
    by = {r["condition"]: r for r in rows}
    loss = lambda name, key: 1 - by[name][key]
    counter = [
        dict(name="selective loss among unequal cones", setup="half of the cones respond at 3/2 and half at 1/2; the weak half dies",
             cohort_count=F(1, 2), response_per_remaining_cone=F(3, 2), summed_current=F(3, 4),
             shows="the response per remaining cone rises by selection while the cohort lost half of its cells"),
        dict(name="rescued cones that do not respond", setup="before: half of the cohort alive, each at 1/2. after: 4/5 alive, the rescued 3/10 at 0",
             cohort_count=F(4, 5), response_per_remaining_cone=F(5, 16), summed_current=F(1, 4),
             shows="survival improves, the response per remaining cone falls from 1/2 to 5/16 and the summed current stays at 1/4"),
        dict(name="saturating output", setup="response only, output = x/(x+K) with K = 1/10, scaled to 1 at the reference",
             cohort_count=F(1), response_per_remaining_cone=F(1, 2), summed_current=F(1, 2),
             shows=f"the current halves and the output stays at {saturating(F(1, 2), k)}, above the line of 4/5")]
    return dict(
        id="C6-MODELS/1 O07 frame", grade="F1", units="arbitrary; no physiological scale",
        denominators=dict(survival="cones alive divided by the cones of the original cohort, not by the cones found at the time of the measure",
                          function="response per remaining cone divided by the response of a reference cone",
                          line=f"preserved means at least {PRESERVED} of the reference; the line is arbitrary"),
        assumptions=["every cone of a condition has the same response", "the output depends only on the summed current",
                     "no link is assumed between survival and response"],
        conditions=rows,
        from_output_alone=dict(linear="survival only and response only give the same output, 1/2: the output cannot tell them apart",
                               saturating=f"survival only and response only both give {by['survival only']['output_saturating']}"),
        additivity=dict(linear=f"losses of output: {loss('survival only', 'output_linear')} and {loss('response only', 'output_linear')} alone, "
                               f"{loss('both', 'output_linear')} together; the sum of the two would be 1",
                        saturating=f"losses of output: {loss('survival only', 'output_saturating')} each alone, {loss('both', 'output_saturating')} "
                                   f"together; the sum of the two would be {2 * loss('survival only', 'output_saturating')}",
                        reading="The two changes do not add in either model. No synergy and no benefit is implied: this is arithmetic of a toy model."),
        counterexamples=counter, clinical_n=CLINICAL_N)


# ---------------------------------------------------------------- O07: pairs of mechanisms

AXES = ("Vr", "Pr", "V", "E", "P", "I", "O", "S", "D", "T")
ANY_ORDER = ("E_first", "P_first", "none")
HYPOTHESES = {
    "C6-MET": dict(must=dict(E=-1, I=-1), may=dict(P=-1, V=-1, O=-1, S=-1, D=1, Vr=-1, Pr=-1), order=("E_first",)),
    "C6-PHOTO": dict(must=dict(P=-1, I=-1), may=dict(E=-1, V=-1, O=-1, S=-1, D=1, Vr=-1, Pr=-1), order=("P_first",)),
    "C6-STRUCT": dict(must=dict(S=-1, I=-1), may=dict(P=-1, E=-1, V=-1, O=-1, D=1, Vr=-1, Pr=-1), order=ANY_ORDER),
    "C6-CIRCUIT": dict(must=dict(O=-1), may=dict(), order=("none",)),
    "C6-MEASURE": dict(must=dict(), may=dict(Vr=-1, Pr=-1), order=("none",)),
    "C6-REDOX": dict(must=dict(D=1, V=-1), may=dict(E=-1, P=-1, I=-1, O=-1, S=-1, Vr=-1, Pr=-1), order=ANY_ORDER),
}
ATTEMPTS = [dict(what="first table of sign patterns", result="13 DISTINGUISHABLE_UNDER_ASSUMPTIONS and 3 INCONCLUSIVE_BY_UNCERTAINTY of 16 pairs",
                 fault="a secondary rise of the damage marker D was allowed for C6-MET only, against the caveat written for that axis: a damage "
                       "marker can follow any of the other mechanisms",
                 change="D is an optional secondary effect of C6-PHOTO and C6-STRUCT as well; made after the first table was seen, so post hoc")]
CAVEAT = dict(
    Vr="marker RNA falls with cell state as well as with cell number", Pr="the cells called cones are chosen with genes of the same cascade",
    V="a count needs a label that does not fade with the disease and a stated region", E="a concentration is not a flux",
    P="protein amount is not activity, and activity in a lysate is not activity in the cell",
    I="recordings are made from cones that survived and could be reached", O="output depends on adaptation, on remodelling and on the stimulus",
    S="the number of discs is not their rate of renewal", D="a damage marker can be a consequence of any of the other mechanisms",
    T="needs both quantities in the same unit at more than one time; ages of different animals do not give an order within a cell")


def patterns(name, permissive):
    h = HYPOTHESES[name]
    free = sorted(h["may"]) if permissive else []
    out = set()
    for chosen in product((0, 1), repeat=len(free)):
        values = {a: 0 for a in AXES[:-1]}
        values.update(h["must"])
        values.update({a: h["may"][a] for a, on in zip(free, chosen) if on})
        for order in h["order"]:
            out.add(tuple(values[a] for a in AXES[:-1]) + (order,))
    return out


def separating(one, two, axes):
    """Smallest sets of axes on which the two pattern sets share nothing."""
    for size in range(1, len(axes) + 1):
        found = []
        for subset in combinations(axes, size):
            index = [AXES.index(a) for a in subset]
            if not {tuple(p[i] for i in index) for p in one} & {tuple(p[i] for i in index) for p in two}:
                found.append(list(subset))
        if found:
            return found
    return []


def pairs():
    spec = gen.plan()["pairs"]
    rows = []
    for a, b in combinations(HYPOTHESES, 2):
        wide = separating(patterns(a, True), patterns(b, True), AXES)
        narrow = separating(patterns(a, False), patterns(b, False), AXES)
        seen = separating(patterns(a, True), patterns(b, True), spec["open_data_axes"])
        status = "DISTINGUISHABLE_UNDER_ASSUMPTIONS" if wide else "INCONCLUSIVE_BY_UNCERTAINTY" if narrow else "INDISTINGUISHABLE_IN_MODEL"
        chosen = wide or narrow
        simple = [s for s in chosen if not set(s) & set(spec["composite_axes"])]
        best = (simple or chosen or [[]])[0]
        rows.append(dict(pair=f"{a} | {b}", status=status, in_open_data="DISTINGUISHABLE" if seen else "INDISTINGUISHABLE_IN_OBSERVED_DATA",
                         smallest_separating_set=" + ".join(best), all_smallest_sets="; ".join(" + ".join(s) for s in chosen),
                         single_isolated_measure_suffices=bool(simple) and len(best) == 1,
                         why_not_single="" if simple and len(best) == 1 else "the only separating observation is the order of two quantities in the "
                         "same unit over time" if chosen else "no set of these axes separates the pair",
                         depends_on="" if wide else "optional secondary effects: separated only if they do not occur" if narrow else "",
                         what_could_still_fail="; ".join(f"{x}: {CAVEAT[x]}" for x in best), grade="F1"))
    mix = mixture()
    rows.append(dict(pair="composition only | composition and levels (O04)", status="DISTINGUISHABLE_UNDER_ASSUMPTIONS",
                     in_open_data="INDISTINGUISHABLE_IN_OBSERVED_DATA", smallest_separating_set="mean + profile of each subtype",
                     all_smallest_sets="mean + profile of each subtype", single_isolated_measure_suffices=False,
                     why_not_single="the mean alone is 36 in both and the shares alone are 20/80 in both (see the mixture of O04: "
                                    + mix["observation"][1]["why"] + ")", depends_on="capture equal for the two subtypes",
                     what_could_still_fail=mix["still_open"], grade="F1"))
    return rows


# ---------------------------------------------------------------- O06: the evidence matrix

PROFILE_AXES = ("RP-A", "RP-B", "RP-C", "RP-D", "RP-E")
MATRIX = [
    dict(model="mouse, P23H heterozygous", genotype="Rho P23H/+", stage="4 and 7 weeks", region="whole retina; cone cluster for RNA", source="PMID 34799683",
         entries={"RP-A": ("INDIRECT", ["TOM-07"], "Pkm transcript lower in the cone cluster; RNA is not flux"),
                  "RP-C": ("INDIRECT", ["TOM-06"], "cone-cluster transcripts of phototransduction lower; RNA only"),
                  "RP-D": ("DIRECT", ["TOM-05", "TOM-03"], "cone segment length and layer thickness lower"),
                  "RP-E": ("NO_DATA", ["TOM-08"], "no electroretinogram in the text")}),
    dict(model="mouse, rd10", genotype="Pde6b rd10", stage="P21", region="whole retina, single cells", source="PMID 35413909",
         entries={"RP-C": ("INDIRECT", ["KAR-06"], "phototransduction transcripts lower in cone cells; RNA only"),
                  "RP-D": ("INDIRECT", ["KAR-04"], "outer retina reflectivity higher; other animals, stage not stated on the line"),
                  "RP-E": ("NO_DATA", ["KAR-11"], "no electroretinogram in the text")}),
    dict(model="mouse, rd10", genotype="Pde6b rd10", stage="P59", region="outer nuclear layer", source="PMID 35413909",
         entries={"RP-D": ("DIRECT", ["KAR-09"], "cones without outer segments, not reported as a number")}),
    dict(model="mouse, rd10", genotype="Pde6b rd10", stage="3 to 9 weeks", region="whole retina", source="PMID 24683495",
         entries={"RP-C": ("NO_DATA", ["ROS-17"], "no transcript measure"),
                  "RP-D": ("INDIRECT", ["ROS-08"], "thickness of the photoreceptor layer, rods and cones together"),
                  "RP-E": ("INDIRECT", ["ROS-06", "ROS-16"], "full-field flash response of the whole retina; no response isolated from cones")}),
    dict(model="mouse, rd10", genotype="Pde6b rd10", stage="P21 and P42", region="cone whole mounts", source="PMID 27551484",
         entries={"RP-C": ("NO_DATA", ["MUR-15"], "no transcript measure"),
                  "RP-D": ("DIRECT", ["MUR-07", "MUR-10"], "cone inner segment width and ultrastructure"),
                  "RP-E": ("NO_DATA", ["MUR-14"], "no functional test of the mice")}),
    dict(model="human retinal organoids", genotype="PRPF31 patient line against an unrelated control line", stage="D85 to D285", region="organoid",
         source="PMID 41595581",
         entries={"RP-C": ("INDIRECT", ["BEL-06"], "no difference of phototransduction pathways stated at D85; one pooled library per line"),
                  "RP-E": ("NO_DATA", ["BEL-08"], "the authors state that photoreceptor activity was not evaluated")}),
    dict(model="human organoids and pigment epithelium", genotype="PRPF31 patient line, gene augmentation", stage="not stated on the line", region="organoid",
         source="PMID 42816512",
         entries={"RP-E": ("NO_DATA", ["ELI-05"], "ganglion cell spiking is in the paper and was not extracted")}),
]
EXCLUDED = [dict(source="PMID 42586989", why="organoids without a disease genotype: not a row of a disease profile")]


def _claims():
    with open(ROOT / "manifests" / "cycle5" / "measures" / "CONE_MEASURES.csv", encoding="utf-8", newline="") as handle:
        return {r["id"]: r for r in csv.DictReader(handle)}


def _own_rows():
    """Exploratory contexts of this repository: only the phototransduction axis, from C6-PANEL/1 and C6-INFLUENCE/1."""
    rows = []
    influence = json.loads((RESULTS / "C6-INFLUENCE-1.json").read_text(encoding="utf-8"))
    rows.append(dict(model="mouse, rd1, sorted cones", genotype="Pde6b rd1 on FVB against BALB/c wild type", stage="P21", region="sorted cones",
                     source="C6-INFLUENCE/1 (F2 exploratory)",
                     entries={"RP-C": ("DISCORDANT", ["C6-INFLUENCE/1"], "genes of the panel move in opposite directions; genotype and strain "
                                       "change together" + ("" if influence else ""))}))
    panel = json.loads((RESULTS / "C6-PANEL-1.json").read_text(encoding="utf-8"))
    found = []

    def walk(node, label=None):
        if isinstance(node, dict):
            label = node.get("label") or node.get("contrast") or node.get("dataset") or label
            if isinstance(node.get("delta"), dict) and {"A", "B", "C"} <= set(node["delta"]) and "token" in node:
                found.append((str(node.get("dataset") or ""), str(node.get("contrast") or node.get("label") or label), node["delta"]))
            for value in node.values():
                walk(value, label)
        elif isinstance(node, list):
            for value in node:
                walk(value, label)

    walk(panel["contrasts"])
    for dataset, label, delta in found:
        signs = {k: (delta[k] > 0) - (delta[k] < 0) for k in "ABC"}
        same = len(set(signs.values())) == 1
        rows.append(dict(model="mouse, bulk retina", genotype=f"{dataset} {label}".strip(), stage="see the contrast", region="whole retina",
                         source="C6-PANEL/1 (F2 exploratory)",
                         entries={"RP-C": ("INDIRECT" if same else "DISCORDANT", ["C6-PANEL/1"],
                                           "adjusted difference by reading A, B, C: " + ", ".join(f"{delta[k]:+.3f}" for k in "ABC")
                                           + ("" if same else "; the sign depends on the reference"))}))
    return rows


def profiles():
    claims, rows = _claims(), []
    for entry in MATRIX + _own_rows():
        line = {k: entry[k] for k in ("model", "genotype", "stage", "region", "source")}
        signal = []
        for axis in PROFILE_AXES:
            kind, ids, note = entry["entries"].get(axis, ("NO_DATA", [], "not measured in the extracted claims"))
            missing = [i for i in ids if not i.startswith("C6-") and i not in claims]
            if missing:
                raise KeyError(f"claims not on record: {missing}")
            line[axis], line[axis + "_claims"], line[axis + "_note"] = kind, " ".join(ids), note
            if kind in ("DIRECT", "INDIRECT"):
                signal.append(axis)
        line["direct_axes"] = sum(line[a] == "DIRECT" for a in PROFILE_AXES)
        line["label"] = "RP-F" if len(signal) > 1 else signal[0] if signal else "INDETERMINATE"
        line["label_note"] = "axes with any signal, direct or indirect; a local research convention with no diagnostic or prognostic validity"
        rows.append(line)
    units = sum(r["direct_axes"] >= 3 for r in rows)
    rd10 = [r for r in rows if r["genotype"] == "Pde6b rd10"]
    stability = dict(
        id="C6-MODELS/1 O06", grade="F2 descriptive", criterion=gen.plan()["profiles"]["clustering_criterion"],
        rows=len(rows), rows_with_three_direct_axes=units, clustering="NOT_RUN: the criterion of the plan is not met",
        stability_tests="NOT_RUN: there are no groups to test", direct_entries=sum(r["direct_axes"] for r in rows),
        axes_never_measured_directly=[a for a in PROFILE_AXES if not any(r[a] == "DIRECT" for r in rows)],
        shared_signals="Cone transcripts of phototransduction are reported lower in P23H mice at 7 weeks (TOM-06) and in rd10 mice at P21 (KAR-06). "
                       "Both are RNA from cells called cones, from two laboratories, at different ages: the contexts are not comparable, and the "
                       "signal is indirect in both.",
        same_genotype_across_stages="rd10: the rows differ by what each source measured (" + "; ".join(f"{r['stage']}: {r['label']}" for r in rd10)
                                    + "). The change of label between rows follows the source, not the stage: no source measured the same axes at two stages.",
        origin_confound="Every row is one laboratory, one model and one technology. Mechanism cannot be separated from the origin of the data.",
        rival="C6-MEASURE stays outside the profiles as a methodological explanation of every INDIRECT entry based on RNA.",
        excluded=EXCLUDED, not_a_subtype="No computed grouping is a clinical subtype. No person is classified.", clinical_n=CLINICAL_N)
    return rows, stability


def not_evaluable():
    """For each published source of C5-MEASURES/3: can survival and cone function be placed in the 2 x 2 frame from the same unit?"""
    rows = []
    claims = _claims().values()
    for pmid in sorted({c["pmid"] for c in claims}):
        mine = [c for c in claims if c["pmid"] == pmid]
        count = [c for c in mine if c["axis"] == "SOMA_COUNT" and c["target"].startswith("cone") and c["direction"] not in ("not reported", "not applicable")]
        function = [c for c in mine if c["axis"] == "FUNCTION" and "cone" in c["target"] and c["direction"] not in
                    ("not reported", "not applicable", "not measured", "not extracted", "not reported in the results")]
        rows.append(dict(pmid=pmid, model=mine[0]["model"], cone_count_claims=" ".join(c["id"] for c in count) or "none",
                         cone_function_claims=" ".join(c["id"] for c in function) or "none", quadrant=quadrant(None, None),
                         why="no cone count and cone response from the same unit" if not (count and function) else
                             "count and response are reported, but not as ratios to a reference in the same unit", grade="F2 descriptive"))
    return rows


def flag_rate(replicates=1000):
    """Post hoc diagnostic, added after the benchmark was read: how often the discordance flag of B_abstain is raised when the
    identity genes did not change. Same seeds and tables as the benchmark; one reading for each table."""
    from . import artifact_audit as aa
    spec, rule, out, readings = gen.plan(), ev.registered_rule(), [], 0
    for design in spec["designs"]:
        size = int(design.split("v")[0])
        for name in ("null", "deficit_outcome_only"):
            n = flagged = 0
            for seed in spec["seeds"]["development"]:
                for table, one, _ in gen.stream(name, size, seed, min(replicates, spec["designs"][design]["replicates_per_seed"]), spec):
                    flagged += ev.discordant(aa.read_contrast(table, one, ev.SETS["B"], rule)["per_gene"])
                    n, readings = n + 1, readings + 1
            low, high = wilson(flagged, n)
            out.append(dict(design=design, scenario=name, identity_genes_changed=False, flagged=f"{flagged}/{n}", rate=round(flagged / n, 6),
                            interval=[round(low, 6), round(high, 6)]))
    return dict(status="post hoc: added after the benchmark was read", readings=readings, rows=out,
                reading="In these two scenarios the identity genes do not change, yet the flag is raised in a large share of the tables: two "
                        "ratios that are both near one often fall on opposite sides of it. The criterion therefore counts noise as disagreement. "
                        "The count of discordant contexts in C6-SIGNALS/1 uses the same criterion and cannot be read as that many real "
                        "disagreements between the two genes.")


def write_v2_profiles():
    """Issue C6-MODELS/2 (superseding C6-MODELS/1) with corrected 15-row O06 profiles without modifying C6-MODELS-1.json."""
    base = json.loads((RESULTS / "C6-MODELS-1.json").read_text(encoding="utf-8"))
    matrix, stability = profiles()
    stability["id"] = "C6-MODELS/2 O06"
    stability["supersedes"] = "C6-MODELS/1 O06"
    write_csv(PRODUCTS / "O06" / "mechanism_profiles.csv", matrix, list(matrix[0]))
    write_json(PRODUCTS / "O06" / "stability_report.json", stability)
    result = dict(base)
    result["id"] = "C6-MODELS/2"
    result["supersedes"] = "C6-MODELS/1"
    result["profiles"] = dict(rows=len(matrix), labels=dict(Counter(r["label"] for r in matrix)), clustering=stability["clustering"])
    write_json(RESULTS / "C6-MODELS-2.json", result)
    return result


def run(limit=None):
    rows, summary = benchmark(limit)
    spec = gen.plan()
    decomposition, frame, pair_rows = d02(), survival_function(), pairs()
    blocked = not_evaluable()
    matrix, stability = profiles()
    stability["id"] = "C6-MODELS/2 O06"
    stability["supersedes"] = "C6-MODELS/1 O06"
    twin = {(r["design"], r["rule"]): r for r in rows if r["scenario"] == "global_proportional"}
    result = dict(
        id="C6-MODELS/2", supersedes="C6-MODELS/1",
        grade="F1 for simulations and identifiability; F2 descriptive for the evidence matrix", plan="manifests/cycle6/plans/C6-MODELS-1.json",
        state="PARTIAL" if limit else "VERIFIED", written_to_repository=not bool(limit), benchmark=dict(
            scenarios=len(spec["scenarios"]), rules=list(ev.RULES), designs=list(spec["designs"]), rows=len(rows), **summary,
            budget_respected=summary["readings"] <= 90000,
            twin_scenarios=dict(note="global_proportional and pure_composition give the same tables by construction, with opposite truths",
                                verdicts={f"{d} {r}": dict(global_proportional_ARTIFACT=f"{twin[(d, r)]['ARTIFACT']}/{twin[(d, r)]['n']}",
                                                           pure_composition_ARTIFACT=next(f"{x['ARTIFACT']}/{x['n']}" for x in rows if x["scenario"] ==
                                                                                          "pure_composition" and (x["design"], x["rule"]) == (d, r)))
                                          for d, r in sorted(twin)})),
        pairs=dict(Counter(r["status"] for r in pair_rows)), pair_attempts=ATTEMPTS, pairs_in_open_data=dict(Counter(r["in_open_data"] for r in pair_rows)),
        pairs_without_a_single_isolated_measure=[r["pair"] for r in pair_rows if not r["single_isolated_measure_suffices"]],
        profiles=dict(rows=len(matrix), labels=dict(Counter(r["label"] for r in matrix)), clustering=stability["clustering"]),
        published_sources_in_the_frame=dict(Counter(r["quadrant"] for r in blocked)), clinical_n=CLINICAL_N)
    if limit:
        return result
    write_csv(PRODUCTS / "O04" / "bias_benchmark.csv", rows, BENCH_COLUMNS)
    write_json(PRODUCTS / "O04" / "mixture_demo.json", mixture())
    write_json(RESULTS / "C6-D02-1.json", decomposition)
    write_json(PRODUCTS / "O07" / "survival_function.json", frame)
    write_csv(PRODUCTS / "O07" / "identifiability.csv", pair_rows, list(pair_rows[0]))
    write_csv(PRODUCTS / "O07" / "published_sources_in_the_frame.csv", blocked, list(blocked[0]))
    write_csv(PRODUCTS / "O06" / "mechanism_profiles.csv", matrix, list(matrix[0]))
    write_json(PRODUCTS / "O06" / "stability_report.json", stability)
    result["discordance_flag"] = flag_rate()
    result["benchmark"]["readings_with_the_post_hoc_diagnostic"] = summary["readings"] + result["discordance_flag"]["readings"]
    result["benchmark"]["budget_respected"] = result["benchmark"]["readings_with_the_post_hoc_diagnostic"] <= 90000
    write_json(RESULTS / "C6-MODELS-2.json", result)
    return result
