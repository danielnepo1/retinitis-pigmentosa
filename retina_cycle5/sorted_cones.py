"""C5-SORTED/1. Cone phototransduction transcripts in sorted cones of an RP model and of wild-type retinas.

Exploratory, grade F2: a reading of public counts collected by others (GSE161622 and GSE168503,
PMID 33847261). The two groups differ in strain as well as in genotype, so the result is labelled
"strain-confounded F2" whatever the verdict. Nothing here satisfies a requirement of D02, G4 or G6
or changes a state.

This module and its plan were committed before any count of those files was read. The unit is the
retina. Files are checked against their pinned size and sha256 before they are parsed.
"""

from fractions import Fraction
from hashlib import sha256
from math import log2
from pathlib import Path
import gzip
import json
import re
import sys

from . import DATA, DOCS
from .permutation import Design, exact_test, shift_interval

ID = "C5-SORTED/1"
LABEL = "strain-confounded F2"
PLAN = DATA / "sorted/plan.json"
RESULT = DATA / "sorted/result.json"
NOTES = DATA / "sorted/notes.json"
PAGE = DOCS / "SORTED_CONES.md"
VERDICTS = ("LOWER", "NOT_LOWER", "INDETERMINATE")
COLUMNS = ["Geneid", "Chr", "Start", "End", "Strand", "Length"]
MILLION = 1_000_000
ALPHA = Fraction(1, 20)
SMALLEST_GROUP = 3
SCALES = ("primary", "co_primary")
SIDES = ("case", "control")
LABELS = ("reported before", "unknown")


# One file, one retina.

def table(raw, wanted):
    """The count column of a one-sample featureCounts file: its total and the counts of the wanted genes."""
    lines = gzip.decompress(raw).decode("ascii").split("\n")
    if lines and not lines[-1]:
        lines.pop()
    if len(lines) < 3 or not lines[0].startswith("# Program:featureCounts"):
        raise ValueError("not a featureCounts table")
    header = lines[1].split("\t")
    if len(header) != 7 or header[:6] != COLUMNS:
        raise ValueError("the table does not have the seven columns of a one-sample featureCounts file")
    wanted, seen, counts = set(wanted), set(), {}
    total = detected = 0
    for line in lines[2:]:
        cells = line.split("\t")
        if len(cells) != 7:
            raise ValueError("a row does not have seven columns")
        identifier, value = cells[0], cells[6]
        if identifier in seen:
            raise ValueError(f"{identifier} is listed more than once")
        seen.add(identifier)
        if not value.isdigit():
            raise ValueError(f"the count of {identifier} is not a whole number")
        count = int(value)
        total += count
        detected += count > 0
        if identifier in wanted:
            counts[identifier] = count
    missing = sorted(wanted - seen)
    if missing:
        raise ValueError(f"no row for {', '.join(missing)}")
    return dict(total=total, rows=len(seen), detected=detected, counts=counts)


def level(count, total):
    """log2 of counts per million plus one. The total is every assigned count of the file."""
    return log2(count * MILLION / total + 1)


def scores(sample, sets):
    """The level of each planned gene and the scores of one retina. A score is a mean of levels."""
    genes = {}
    for name, members in sets.items():
        for symbol, identifier in members.items():
            count = sample["counts"][identifier]
            genes[symbol] = dict(set=name, count=count, cpm=count * MILLION / sample["total"],
                                 level=level(count, sample["total"]))

    def mean(name):
        return sum(genes[symbol]["level"] for symbol in sets[name]) / len(sets[name])

    primary, identity, rod = mean("cone_phototransduction"), mean("cone_identity"), mean("rod")
    return dict(genes=genes, primary=primary, identity=identity, co_primary=primary - identity,
                rod=rod, rod_minus_identity=rod - identity)


def excluded(sample, score, rules):
    """Every exclusion rule that a retina breaks. The rules were fixed before any count was read."""
    reasons = []
    if sample["total"] < rules["minimum_assigned_counts"]:
        reasons.append("LIBRARY_BELOW_MINIMUM")
    identity = [gene["count"] for gene in score["genes"].values() if gene["set"] == "cone_identity"]
    if min(identity) < rules["minimum_identity_count"]:
        reasons.append("CONE_IDENTITY_NOT_DETECTED")
    if score["rod_minus_identity"] > rules["maximum_rod_minus_identity"]:
        reasons.append("ROD_ABOVE_CONE_IDENTITY")
    return reasons


# Two groups of retinas.

def _mean(values):
    values = [Fraction(value) for value in values]
    return sum(values) / len(values)


def compare(case, control, alpha=ALPHA, detail=True):
    """Difference of means, case minus control, with its exact test over every assignment of the retinas.

    The two-sided p doubles the smaller tail, the rule the repository already uses for small cohorts.
    The interval is the set of constant shifts that the same test does not reject. Each leave-one-out
    estimate is the difference of means without one retina.
    """
    design, values = Design.unstratified(list(case), list(control)), {**case, **control}
    test = exact_test(design, values)
    out = dict(n=dict(case=len(case), control=len(control)),
               means=dict(case=float(_mean(case.values())), control=float(_mean(control.values()))),
               difference=float(test["observed"]), lower=test["observed"] < 0,
               assignments=test["assignments"], smallest_p=test["minimum_two_sided"],
               feasible=min(len(case), len(control)) >= SMALLEST_GROUP and test["minimum_two_sided"] < alpha,
               p=test["p_two_sided_doubling"], p_lower=test["p_lower"], p_upper=test["p_upper"])
    if not detail:
        return out
    span = shift_interval(design, values, alpha)
    out["interval"] = dict(level=float(1 - alpha), finite=span["finite"], estimate=float(span["estimate"]),
                           low=float(span["low"]) if span["finite"] else None,
                           high=float(span["high"]) if span["finite"] else None)
    estimates = []
    for side, members in (("case", case), ("control", control)):
        for name in members:
            rest = [value for other, value in members.items() if other != name]
            if side == "case":
                estimates.append((name, side, _mean(rest) - _mean(control.values())))
            else:
                estimates.append((name, side, _mean(case.values()) - _mean(rest)))
    out["leave_one_out"] = [dict(left_out=name, group=side, difference=float(value))
                            for name, side, value in estimates]
    out["leave_one_out_all_lower"] = all(value < 0 for _, _, value in estimates)
    return out


def verdict(own, other, alpha=ALPHA):
    """The fixed rule for one scale. `other` is the comparison of the same retinas on the other scale."""
    if not own["feasible"]:
        return dict(verdict="INDETERMINATE", reasons=["INFEASIBLE"])
    if not own["lower"]:
        return dict(verdict="NOT_LOWER", reasons=[])
    reasons = []
    if not own["p"] < alpha:
        reasons.append("P_NOT_BELOW_ALPHA")
    if not own["leave_one_out_all_lower"]:
        reasons.append("LEAVE_ONE_OUT_CHANGES_SIGN")
    if not other["lower"]:
        reasons.append("OTHER_SCALE_NOT_LOWER")
    return dict(verdict="INDETERMINATE" if reasons else "LOWER", reasons=reasons)


def pairings(names):
    """Every way to split an even number of names into pairs."""
    names = list(names)
    if not names:
        yield []
        return
    first, rest = names[0], names[1:]
    for place, partner in enumerate(rest):
        for tail in pairings(rest[:place] + rest[place + 1:]):
            yield [(first, partner), *tail]


def paired(case, control, side, alpha=ALPHA):
    """The test with the retinas of one group taken two by two as one animal, for every way to pair them.

    Which retinas came from the same mouse is not reported. This shows how far the p could move if the
    retinas of one group were the two eyes of half as many mice.
    """
    members = case if side == "case" else control
    if len(members) % 2 or len(members) < 4:
        return None
    found = []
    for way in pairings(sorted(members)):
        merged = {"+".join(pair): (Fraction(members[pair[0]]) + Fraction(members[pair[1]])) / 2 for pair in way}
        found.append(compare(merged, control, alpha, False) if side == "case"
                     else compare(case, merged, alpha, False))
    ps = [one["p"] for one in found]
    return dict(side=side, animals=len(members) // 2, pairings=len(ps), assignments=found[0]["assignments"],
                smallest_p=found[0]["smallest_p"], p_min=min(ps), p_max=max(ps),
                below_alpha=sum(p < alpha for p in ps), all_lower=all(one["lower"] for one in found))


# The plan, the files and the contrasts.

def plan():
    return json.loads(PLAN.read_text(encoding="utf-8"))


def read(folder, spec):
    """Every planned file, kept under folder/<series>/<file name>. All are checked before one is parsed."""
    wanted = [identifier for members in spec["genes"]["sets"].values() for identifier in members.values()]
    kept = {}
    for sample in spec["samples"]:
        raw = (Path(folder) / sample["series"] / sample["file"]).read_bytes()
        if len(raw) != sample["bytes"] or sha256(raw).hexdigest() != sample["sha256"]:
            raise ValueError(f"{sample['file']} is not the pinned file")
        kept[sample["gsm"]] = raw
    return {gsm: table(raw, wanted) for gsm, raw in kept.items()}


def _values(retinas, get, side, every=False):
    return {one["gsm"]: get(one) for one in retinas if one["side"] == side and (every or not one["excluded"])}


def _scales(retinas, alpha, judged, every=False, detail=True, getters=None):
    """Both scales for one choice of retinas. None when a group holds fewer than two."""
    getters = getters or {scale: (lambda one, scale=scale: one[scale]) for scale in SCALES}
    found = {}
    for scale in SCALES:
        case, control = (_values(retinas, getters[scale], side, every) for side in SIDES)
        if min(len(case), len(control)) < 2:
            return None
        found[scale] = compare(case, control, alpha, detail)
    rulings = {scale: verdict(found[scale], found[other], alpha) if judged and detail
               else dict(verdict=None, reasons=[]) for scale, other in zip(SCALES, SCALES[::-1])}
    return {scale: dict(found[scale], **rulings[scale]) for scale in SCALES}


def contrast(one, spec, tables):
    """One contrast: each retina, the exclusions, both scales, and the readings that stay outside the verdict."""
    sets, alpha, judged = spec["genes"]["sets"], Fraction(spec["test"]["alpha"]), one["kind"] == "verdict"
    outcome = list(sets["cone_phototransduction"])
    retinas = []
    for sample in spec["samples"]:
        if sample["group"] in (one["case"], one["control"]):
            counted = tables[sample["gsm"]]
            score = scores(counted, sets)
            retinas.append(dict(gsm=sample["gsm"], group=sample["group"],
                                side="case" if sample["group"] == one["case"] else "control",
                                title=sample["title"], label=sample["label"], well=sample["well"],
                                assigned_counts=counted["total"], genes_detected=counted["detected"],
                                excluded=excluded(counted, score, spec["qc"]["rules"]), **score))
    main = _scales(retinas, alpha, judged)
    out = dict(name=one["name"], kind=one["kind"], case=one["case"], control=one["control"], retinas=retinas,
               kept={side: list(_values(retinas, lambda retina: None, side)) for side in SIDES},
               estimated=main is not None, scales=main)
    if main is None:
        return out

    def between(get):
        return compare(_values(retinas, get, "case"), _values(retinas, get, "control"), alpha, False)

    def without(gene):
        rest = [other for other in outcome if other != gene]

        def primary(retina):
            return sum(retina["genes"][other]["level"] for other in rest) / len(rest)

        return dict(primary=primary, co_primary=lambda retina: primary(retina) - retina["identity"])

    out["quality"] = {key: between(lambda retina, key=key: retina[key])
                      for key in ("identity", "rod", "rod_minus_identity")}
    out["sensitivity"] = dict(
        all_retinas=_scales(retinas, alpha, judged, every=True),
        leave_one_gene_out=[dict(left_out=gene, **_scales(retinas, alpha, False, detail=False, getters=without(gene)))
                            for gene in outcome],
        per_gene=[dict(gene=gene, set=name, **between(lambda retina, gene=gene: retina["genes"][gene]["level"]))
                  for name, members in sets.items() for gene in members],
        pairing={side: {scale: paired(_values(retinas, lambda retina, scale=scale: retina[scale], "case"),
                                      _values(retinas, lambda retina, scale=scale: retina[scale], "control"),
                                      side, alpha) for scale in SCALES} for side in SIDES})
    return out


def analyse(spec, tables):
    """Every contrast of the plan. The verdict of the study is the rule on the primary score of the judged one."""
    contrasts = {one["name"]: contrast(one, spec, tables) for one in spec["contrasts"]}
    judged = next(one for one in contrasts.values() if one["kind"] == "verdict")
    by_scale = {scale: dict(verdict=judged["scales"][scale]["verdict"], reasons=judged["scales"][scale]["reasons"])
                if judged["estimated"] else dict(verdict="INDETERMINATE", reasons=["INFEASIBLE"]) for scale in SCALES}
    return dict(id=ID, grade=spec["grade"], label=LABEL, exploratory=True, contrast=judged["name"],
                verdict=by_scale["primary"]["verdict"], reasons=by_scale["primary"]["reasons"],
                by_scale=by_scale, contrasts=contrasts)


def stored(value):
    """A result as it is written: an exact fraction as text beside its value, other numbers to six decimals."""
    if isinstance(value, Fraction):
        return dict(exact=str(value), value=round(float(value), 6))
    if isinstance(value, dict):
        return {key: stored(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [stored(item) for item in value]
    if isinstance(value, float):
        return round(value, 6) + 0.0
    if value is None or isinstance(value, (bool, int, str)):
        return value
    raise TypeError(f"a result cannot hold {type(value).__name__}")


# What is written after the run.

def checked(notes):
    """Notes written after the run, refused when they claim more than a search can show."""
    for one in notes["deviations"]:
        if not (one.get("text") and re.fullmatch(re.escape(ID) + r"-D\d+", one.get("id", ""))):
            raise ValueError(f"a deviation needs its text and a new identifier such as {ID}-D1")
    novelty = notes["novelty"]
    for one in novelty["labels"]:
        if one.get("label") not in LABELS or not one.get("claim"):
            raise ValueError(f"a label of novelty is one of {', '.join(LABELS)}, beside the claim it is about")
    if not novelty["searches"]:
        raise ValueError("the notes need at least one search")
    for one in novelty["searches"]:
        if not all(one.get(key) for key in ("source", "query", "date")) or one.get("status") not in ("run", "blocked"):
            raise ValueError("a search needs its source, its query, its date and a status of run or blocked")
        if one["status"] == "run" and not all(isinstance(one.get(key), int) for key in ("matched", "returned")):
            raise ValueError("a search that ran needs its counts: records matched and records returned")
        if one["status"] == "blocked" and not one.get("note"):
            raise ValueError("a blocked search needs a note that says why")
    for one in novelty["closest"]:
        if not (one.get("pmid") or one.get("doi")):
            raise ValueError("a close record needs a PMID or a DOI")
    if re.search(r"\bnovel\b", json.dumps(notes), re.IGNORECASE):
        raise ValueError("the notes use the word novel; a few queries cannot support it")
    return notes


# The page.

def _number(value, signed=False):
    if value is None:
        return "not estimated"
    value = round(value, 3) + 0.0
    return f"{value:+.3f}" if signed else f"{value:.3f}"


def _p(p):
    return f"{p['exact']} ({p['value']:.4f})"


def _ruling(one):
    if one["verdict"] is None:
        return "no verdict"
    return f"**{one['verdict']}**" + (f" ({', '.join(one['reasons'])})" if one["reasons"] else "")


def _scale_rows(scales, bold=False):
    rows = []
    for scale, name in zip(SCALES, ("Primary", "Co-primary")):
        one, signed = scales[scale], scale == "co_primary"
        span = one.get("interval")
        if span is None:
            shifts = estimates = None
        else:
            shifts = (f"{_number(span['low'], True)} to {_number(span['high'], True)}" if span["finite"]
                      else "none: the design cannot reject")
            values = [item["difference"] for item in one["leave_one_out"]]
            estimates = (f"{_number(min(values), True)} to {_number(max(values), True)}, "
                         + ("all below zero" if one["leave_one_out_all_lower"] else "not all below zero"))
        ruling = _ruling(one) if bold else _ruling(one).replace("**", "")
        cells = [name, _number(one["means"]["case"], signed), _number(one["means"]["control"], signed),
                 _number(one["difference"], True), _p(one["p"]), str(one["assignments"])]
        rows.append("| " + " | ".join(cells + ([shifts, estimates] if span is not None else []) + [ruling]) + " |")
    return rows


def _contrast_lines(spec, one, names):
    """The tables of one contrast. Every number comes from the result."""
    case, control = names
    kept = {side: sum(not retina["excluded"] for retina in one["retinas"] if retina["side"] == side) for side in SIDES}
    held = {side: sum(retina["side"] == side for retina in one["retinas"]) for side in SIDES}
    out = [f"Retinas kept: {kept['case']} of {held['case']} {case} and {kept['control']} of {held['control']} {control}.",
           "Excluded by the rules fixed in the plan: " + (", ".join(
               f"{retina['gsm']} ({', '.join(retina['excluded'])})" for retina in one["retinas"] if retina["excluded"])
               or "none") + ".", ""]
    if not one["estimated"]:
        return out + ["A group holds fewer than two retinas after the exclusions. Nothing is estimated.", ""]
    out += [f"| Scale | Mean, {case} | Mean, {control} | Difference | Exact two-sided p | Assignments "
            "| Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |",
            "|---|---|---|---|---|---|---|---|---|", *_scale_rows(one["scales"], bold=True), "",
            "Difference: the first mean minus the second. Smallest p that this design can give: "
            f"{_p(one['scales']['primary']['smallest_p'])}.", "",
            "### Each retina", "",
            "| Sample | Group | Label, well | Assigned counts | Genes detected | Primary | Identity | Co-primary "
            "| Rod | Rod minus identity | Excluded |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for retina in one["retinas"]:
        out.append("| " + " | ".join([
            retina["gsm"], retina["group"], f"{retina['label']}, {retina['well']}", str(retina["assigned_counts"]),
            str(retina["genes_detected"]), _number(retina["primary"]), _number(retina["identity"]),
            _number(retina["co_primary"], True), _number(retina["rod"]), _number(retina["rod_minus_identity"], True),
            ", ".join(retina["excluded"]) or "no"]) + " |")
    genes = list(one["retinas"][0]["genes"])
    for title, key, form in (("Level of each gene in each retina, log2(cpm + 1)", "level", _number),
                             ("Count of each gene in each retina", "count", str)):
        out += ["", f"### {title}", "", "| Sample | " + " | ".join(genes) + " |", "|---" * (len(genes) + 1) + "|"]
        out += ["| " + " | ".join([retina["gsm"], *(form(retina["genes"][gene][key]) for gene in genes)]) + " |"
                for retina in one["retinas"]]
    out += ["", "### Without one retina", "",
            "| Left out | Group | Primary difference | Co-primary difference |", "|---|---|---|---|"]
    for first, second in zip(one["scales"]["primary"]["leave_one_out"], one["scales"]["co_primary"]["leave_one_out"]):
        out.append(f"| {first['left_out']} | {first['group']} | {_number(first['difference'], True)} "
                   f"| {_number(second['difference'], True)} |")
    out += ["", "### Each gene between the groups", "", "Twelve tests, no correction, no verdict.", "",
            f"| Gene | Set | Mean level, {case} | Mean level, {control} | Difference | Exact two-sided p |",
            "|---|---|---|---|---|---|"]
    out += [f"| {row['gene']} | {row['set']} | {_number(row['means']['case'])} | {_number(row['means']['control'])} "
            f"| {_number(row['difference'], True)} | {_p(row['p'])} |" for row in one["sensitivity"]["per_gene"]]
    out += ["", "### Quality scores between the groups", "",
            f"| Score | Mean, {case} | Mean, {control} | Difference | Exact two-sided p |", "|---|---|---|---|---|"]
    out += [f"| {key} | {_number(row['means']['case'], True)} | {_number(row['means']['control'], True)} "
            f"| {_number(row['difference'], True)} | {_p(row['p'])} |" for key, row in one["quality"].items()]
    out += ["", "### Readings outside the verdict", "", spec["sensitivity"]["in_the_verdict"], "",
            "Every retina, whatever the exclusion rules say:", "",
            f"| Scale | Mean, {case} | Mean, {control} | Difference | Exact two-sided p | Assignments "
            "| Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |",
            "|---|---|---|---|---|---|---|---|---|", *_scale_rows(one["sensitivity"]["all_retinas"]), "",
            "One outcome gene left out:", "",
            "| Left out | Primary difference | Exact two-sided p | Co-primary difference | Exact two-sided p |",
            "|---|---|---|---|---|"]
    out += [f"| {row['left_out']} | {_number(row['primary']['difference'], True)} | {_p(row['primary']['p'])} "
            f"| {_number(row['co_primary']['difference'], True)} | {_p(row['co_primary']['p'])} |"
            for row in one["sensitivity"]["leave_one_gene_out"]]
    out += ["", "If the retinas of one group were the two eyes of half as many mice, for every way to pair them:", "",
            "| Group paired | Scale | Mice | Pairings | Assignments | Smallest p possible | Smallest p | Largest p "
            "| Pairings with p below 1/20 |", "|---|---|---|---|---|---|---|---|---|"]
    for side, name in zip(SIDES, names):
        for scale in SCALES:
            row = one["sensitivity"]["pairing"][side][scale]
            out.append(f"| {name} | {scale} | not paired: an odd number of retinas | | | | | | |" if row is None else
                       f"| {name} | {scale} | {row['animals']} | {row['pairings']} | {row['assignments']} "
                       f"| {_p(row['smallest_p'])} | {_p(row['p_min'])} | {_p(row['p_max'])} | {row['below_alpha']} |")
    return out + [""]


def _after(notes):
    if notes is None:
        return ["## After the run", "", "Nothing is recorded after the run yet.", "",
                "## Novelty", "", "No search is recorded yet. No claim of novelty is made.", ""]
    novelty = checked(notes)["novelty"]
    out = ["## After the run", "",
           f"Written on {notes['written']}, after the counts were read. It is no part of the plan.", "",
           "Deviations from the plan: " + ("none." if not notes["deviations"] else ""), ""]
    if notes["deviations"]:
        out += [f"- `{one['id']}`: {one['text']}" for one in notes["deviations"]] + [""]
    for one in notes["after_the_run"]:
        out += [f"**{one['about']}.** {one['text']}", ""]
    out += ["## Novelty", "", "No claim of novelty is made.", ""]
    out += [f"- {one['claim']} Label: **{one['label']}**." for one in novelty["labels"]]
    out += ["", novelty["why"], "", "| Source | Query | Date | Status | Matched | Returned |", "|---|---|---|---|---|---|"]
    for one in novelty["searches"]:
        counts = [str(one[key]) if one["status"] == "run" else "not available" for key in ("matched", "returned")]
        out.append(f"| {one['source']} | `{one['query']}` | {one['date']} | {one['status']} | {counts[0]} | {counts[1]} |")
    out += [""] + [f"- {one['source']}, `{one['query']}`: {one['note']}" for one in novelty["searches"] if one.get("note")]
    out += ["", f"Records read: {novelty['records_read']}", "", "Closest records:", ""]
    for one in novelty["closest"]:
        parts = ([f"PMID {one['pmid']}"] if one.get("pmid") else []) + (
            [f"[doi:{one['doi']}](https://doi.org/{one['doi']})"] if one.get("doi") else [])
        out.append(f"- {one['citation']} {', '.join(parts)}. {one['says']}")
    return out + ["", "## Not checked", ""] + [f"- {item}" for item in notes["not_checked"]] + [""]


def markdown(spec, result, notes=None):
    """The reading copy of a result. Every number comes from the result and every rule from the plan."""
    judged = result["contrasts"][result["contrast"]]
    names = {one["name"]: (one["case_name"], one["control_name"]) for one in spec["contrasts"]}
    limits = {one["id"]: one["text"] for one in spec["limits"]}
    paper, rule = spec["source"]["paper"], spec["verdict"]
    lines = [f"# {ID}: cone phototransduction transcripts in sorted cones of rd1 and of wild-type retinas", "",
             f"Exploratory, grade {result['grade']}. Label: **{result['label']}**, whatever the verdict.", "",
             "The plan (`manifests/cycle5/sorted/plan.json`) was committed before any count of these files was read. "
             "This page is printed from the result by the code committed with the plan. It satisfies no requirement "
             "of D02, G4 or G6 and changes no state.", "",
             f"Question: {spec['question']}", "",
             f"Data: {spec['source']['as_the_series_records_say']['cells']} Series "
             f"{' and '.join(one['id'] for one in spec['source']['series'])}, PMID {paper['pmid']}, "
             f"[doi:{paper['doi']}](https://doi.org/{paper['doi']}).", "",
             f"- {names[judged['name']][0]}: {spec['groups'][judged['case']]}",
             f"- {names[judged['name']][1]}: {spec['groups'][judged['control']]}", "",
             "## Verdict", "",
             f"Verdict of the study, by the rule fixed before any count was read: {_ruling(result)}.",
             f"The same rule on the co-primary scale gives: {_ruling(result['by_scale']['co_primary'])}.", "",
             rule["not_evidence_of_absence"], limits["strain"], "",
             f"- Primary: {spec['scores']['primary']}", f"- Co-primary: {spec['scores']['co_primary']} "
             f"Identity: {spec['scores']['identity']}", f"- Level: {spec['scale']['level']}, with cpm = "
             f"{spec['scale']['cpm']}.", f"- {spec['scores']['both_scales']}", "",
             *_contrast_lines(spec, judged, names[judged["name"]])]
    for one in spec["contrasts"]:
        if one["kind"] == "descriptive":
            lines += [f"## Descriptive contrast: {one['case_name']} against {one['control_name']}", "",
                      f"- {one['case_name']}: {spec['groups'][one['case']]}",
                      f"- {one['control_name']}: {spec['groups'][one['control']]}", "",
                      f"{one['why_no_verdict']} No verdict is given.", "",
                      *_contrast_lines(spec, result["contrasts"][one["name"]], names[one["name"]])]
    lines += ["## What each verdict means", "", *(f"- `{token}`: {rule['rule'][token]}" for token in VERDICTS), "",
              f"{rule['of_the_study']} {rule['per_scale']} {rule['label']}", "",
              "Exclusion rules, fixed with the plan:", "",
              *(f"- `{token}`: {text}" for token, text in spec["qc"]["tokens"].items()), "",
              "## Limits", "", *(f"- {one['text']}" for one in spec["limits"]), "", *_after(notes),
              "## Records", "",
              "- Plan: `manifests/cycle5/sorted/plan.json`"
              + (f", sha256 `{result['plan_sha256']}`" if "plan_sha256" in result else ""),
              "- Result: `manifests/cycle5/sorted/result.json`",
              "- Code and tests: `retina_cycle5/sorted_cones.py`, `tests/cycle5/test_sorted_cones.py`",
              "- Inventory: `manifests/cycle5/sorted/sorted.sha256`",
              f"- Files read: {len(spec['samples'])} per-sample count files, each checked against its pinned size "
              "and sha256 before it was parsed. Pins: the `samples` of the plan.", ""]
    return "\n".join(lines)


# The run.

def render(spec, result_path, page_path, notes_path):
    """Print the page from a stored result and, when they exist, the notes written after the run."""
    notes = json.loads(notes_path.read_text(encoding="utf-8")) if notes_path.exists() else None
    page_path.write_text(markdown(spec, json.loads(result_path.read_text(encoding="utf-8")), notes), encoding="utf-8")


def run(folder, spec, plan_sha256, result_path, page_path, notes_path):
    """Run the plan on the pinned files. A stored result is never replaced by a different one."""
    result = stored(dict(analyse(spec, read(folder, spec)), plan_sha256=plan_sha256,
                         files={sample["gsm"]: sample["sha256"] for sample in spec["samples"]}))
    text = json.dumps(result, indent=1) + "\n"
    if result_path.exists() and result_path.read_text(encoding="utf-8") != text:
        raise ValueError("a result is already stored and this run does not reproduce it")
    result_path.write_text(text, encoding="utf-8")
    render(spec, result_path, page_path, notes_path)
    return result


def main(argument):
    """`page` prints the page again from the stored result. Anything else is the folder that holds the files."""
    if argument == "page":
        render(plan(), RESULT, PAGE, NOTES)
        return "page written"
    return run(argument, plan(), sha256(PLAN.read_bytes()).hexdigest(), RESULT, PAGE, NOTES)["verdict"]


if __name__ == "__main__":
    print(main(sys.argv[1]))
