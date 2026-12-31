"""Cohort screening from public design metadata. No count, table, figure or summary is read.

Two public sources are parsed: the run table of the Sequence Read Archive and the relation
and sample-characteristic lines of a GEO series file. Titles, summaries, overall designs
and free-text attributes are never returned, because they can carry results.

The screen cannot make a cohort eligible. Gate G6 needs thirteen attestations and a
litter, sex and batch pairing that public metadata does not hold. The strongest outcome
here is a candidate for custodian review, reported as BLOCKED_BY_DATA. Cycle 5 issues no
decision under the cone method protocol (CONE-M1/1) either. It only records whether the
public design looks compatible, so that a cohort fit for both contracts is held for the
owner before anything is opened.
"""

from collections import Counter, defaultdict
import csv
import json
import re

DESIGN_KEYS = frozenset("""
age dev_stage developmental_stage development_stage genotype genotype/variation strain strain_background
background sex gender tissue source_name cell_type cell_subtype treatment agent compound drug injection
vector time timepoint time_point condition replicate batch litter model mouse_model animal sample_type
selection sorting region organism_part
""".split())
AGE_KEYS = ("age", "dev_stage", "developmental_stage", "development_stage", "time", "timepoint", "time_point")
MODEL_KEYS = ("genotype", "genotype/variation", "strain", "strain_background", "background", "model",
              "mouse_model", "condition", "source_name", "treatment")
SORT_KEYS = ("cell_type", "cell_subtype", "selection", "sorting", "source_name", "sample_type")
TREATMENT_KEYS = ("treatment", "agent", "compound", "drug", "injection", "vector")

_EDGE = r"(?<![a-z0-9]){}(?![a-z0-9])"
MODELS = {
    "rd10": r"rd[\s-]?10(?!\d)",
    "rd1": r"rd[\s-]?1(?!\d)",
    "P23H": r"p23h",
    "RhoKO": r"rho(?:dopsin)?[\s_-]*(?:-/-|ko(?![a-z])|knock[\s-]?out|null)",
    "Rpgr": r"rpgr",
    "Prph2": r"prph2|" + _EDGE.format("rds"),
    "Cngb1": r"cngb1",
    "Pde6a": r"pde6a",
    "Rpe65": r"rpe65",
    "Mertk": r"mertk|" + _EDGE.format("rcs"),
    "Tulp1": r"tulp1",
    "Prpf31": r"prpf31",
    "Cep290": r"cep290|rd16",
    "Crb1": r"crb1|" + _EDGE.format("rd8"),
    "Nr2e3": r"nr2e3|" + _EDGE.format("rd7"),
    "Aipl1": r"aipl1",
    "Usher": r"usher|ush\d|myo7a",
    "Bbs": r"bbs\d+",
    "light_damage": r"light[\s-]?(?:damage|induced)",
    "MNU": _EDGE.format("mnu") + r"|nitrosourea",
    "NaIO3": r"naio3|sodium iodate",
    "WT": r"wild[\s-]?type|\+/\+|" + _EDGE.format("wt"),
}
GENETIC_RP = frozenset(MODELS) - {"WT", "light_damage", "MNU", "NaIO3"}
_MODELS = {k: re.compile(v, re.I) for k, v in MODELS.items()}
_SINGLE = re.compile(r"single[\s-]?cell|scrna|sc-rna|10x|chromium|drop-?seq|indrop|single[\s-]?nucle|snrna", re.I)
_SORTED = re.compile(r"facs|sort|enrich|purif|cd73|cd11b|cd45|microglia|m[uü]ller|bipolar|ganglion|organoid|explant",
                     re.I)
_UNTREATED = re.compile(r"^(none|no|not treated|untreated|na|n/a|naive|naïve|-|)$", re.I)
_RETINA = re.compile(r"retin|photoreceptor|(?<![a-z])eye(?:s|[\s-]?cups?)?(?![a-z])", re.I)
_SUFFIX = re.compile(r"(_sam(_ss_dpl\d+)?|_exp|_run)$")
_AGES = (
    (re.compile(_EDGE.format(r"p(?:nd)?[\s-]?(\d{1,3})"), re.I), "P"),
    (re.compile(r"postnatal\s+day\s*(\d{1,3})", re.I), "P"),
    (re.compile(r"(?<![a-z0-9])(\d{1,3})[\s-]*(?:days?|d)(?![a-z0-9])", re.I), "P"),
    (re.compile(r"(?<![a-z0-9])(\d{1,3})[\s-]*(?:weeks?|wks?|w)(?![a-z0-9])", re.I), "W"),
    (re.compile(r"(?<![a-z0-9])(\d{1,3})[\s-]*(?:months?|mo)(?![a-z0-9])", re.I), "M"),
)
G6_MINIMUM = 6
M1_MINIMUM = 4
ATTESTATIONS = ["ATTESTATIONS_NOT_IN_PUBLIC_METADATA", "LITTER_SEX_BATCH_PAIRING_NOT_IN_PUBLIC_METADATA"]


def normal_key(key):
    return _SUFFIX.sub("", key.strip().lower()).replace(" ", "_")


def models(text):
    return {label for label, pattern in _MODELS.items() if pattern.search(text)}


def ages(text):
    return {f"{unit}{int(m.group(1))}" for pattern, unit in _AGES for m in pattern.finditer(text)}


def _values(value):
    items = value if isinstance(value, list) else [value]
    return [str(v).strip()[:80] for v in items if v is not None and str(v).strip()]


def design_row(row):
    """One archive run reduced to its design fields. Other attributes survive only as key names."""
    raw = json.loads(row.get("jattr") or "{}")
    attributes, dropped = defaultdict(list), set()
    for key, value in raw.items():
        name = normal_key(key)
        if name in DESIGN_KEYS:
            attributes[name] += [v for v in _values(value) if v not in attributes[name]]
        else:
            dropped.add(name)
    sample = str(row.get("sample_name") or "")
    names = [str(row.get(k))[:60] for k in ("library_name", "sample_name") if row.get(k) and row.get(k) != "None"]
    return dict(
        project=row.get("bioproject") or "", study=row.get("sra_study") or "", run=row.get("acc") or "",
        experiment=row.get("experiment") or "", biosample=row.get("biosample") or row.get("experiment") or "",
        gsm=sample if sample.startswith("GSM") else "", source=row.get("librarysource") or "",
        platform=row.get("platform") or "", instrument=row.get("instrument") or "",
        release=str(row.get("releasedate") or "")[:10], filetypes=sorted(row.get("datastore_filetype") or []),
        names=names, attributes=dict(sorted((k, v) for k, v in attributes.items() if v)),
        dropped_keys=sorted(dropped), sc_hint=bool(_SINGLE.search(row.get("jattr") or "")))


def is_retina(record):
    return any(_RETINA.search(v) for values in record["attributes"].values() for v in values) or \
        any(_RETINA.search(n) for n in record["names"])


def _text(record, keys):
    return [v for k in keys for v in record["attributes"].get(k, [])]


def _treated(record):
    return any(not _UNTREATED.match(v) for v in _text(record, TREATMENT_KEYS))


def aggregate(records):
    """Design summary per BioProject. A biosample is counted once, whatever its number of runs."""
    by_project = defaultdict(list)
    for r in records:
        by_project[r["project"]].append(r)
    out = {}
    for project, rows in sorted(by_project.items()):
        samples = defaultdict(lambda: dict(models=set(), ages=set(), treated=False))
        attributes, dropped = defaultdict(list), set()
        for r in rows:
            s = samples[r["biosample"]]
            for text in _text(r, MODEL_KEYS) + r["names"]:
                s["models"] |= models(text)
            found = set().union(*[ages(t) for t in _text(r, AGE_KEYS)] or [set()])
            s["ages"] |= found or set().union(*[ages(n) for n in r["names"]] or [set()])
            s["treated"] |= _treated(r)
            dropped |= set(r["dropped_keys"])
            for k, values in r["attributes"].items():
                attributes[k] += [v for v in values if v not in attributes[k]]
        arms, arms_treated = Counter(), Counter()
        for s in samples.values():
            mutants = sorted(s["models"] - {"WT"})
            label = "+".join(mutants) if mutants else ("WT" if "WT" in s["models"] else "unlabelled")
            key = f"{label}|{'/'.join(sorted(s['ages'])) or 'unknown'}"
            (arms_treated if s["treated"] else arms)[key] += 1
        everything = [v for r in rows for values in r["attributes"].values() for v in values] + \
                     [n for r in rows for n in r["names"]]
        releases = sorted(r["release"] for r in rows if r["release"])
        out[project] = dict(
            runs=len({r["run"] for r in rows}), experiments=len({r["experiment"] for r in rows}),
            biosamples=len(samples), gsm=len({r["gsm"] for r in rows if r["gsm"]}),
            studies=sorted({r["study"] for r in rows if r["study"]}),
            sources=dict(sorted(Counter(r["source"] for r in rows).items())),
            instruments=sorted({r["instrument"] for r in rows if r["instrument"]}),
            release=[releases[0], releases[-1]] if releases else [],
            filetypes=sorted({f for r in rows for f in r["filetypes"]}),
            single_cell=any(r["source"] == "TRANSCRIPTOMIC SINGLE CELL" or r.get("sc_hint") for r in rows) or
            any(_SINGLE.search(v) for v in everything),
            models=sorted(set().union(*[s["models"] for s in samples.values()])),
            arms=dict(sorted(arms.items())), arms_treated=dict(sorted(arms_treated.items())),
            sorted=any(_SORTED.search(v) for r in rows for v in _text(r, SORT_KEYS) + r["names"]),
            attributes={k: v[:12] for k, v in sorted(attributes.items())},
            attribute_values={k: len(v) for k, v in sorted(attributes.items())},
            dropped_keys=sorted(dropped))
    return out


def _total(arms, label):
    return sum(n for key, n in arms.items() if key.split("|")[0] == label)


def _at(arms, label, ages):
    return sum(arms.get(f"{label}|{age}", 0) for age in ages)


def _controls(arms, ages):
    """Samples labelled wild type, and samples with no model label, which may be the controls."""
    return _at(arms, "WT", ages), _at(arms, "unlabelled", ages)


def screen_g6(project):
    """Public-design screen against the registered G6 design: whole retina, P21, rd10 and WT, no intervention.

    A biosample is at most one independent animal, so a count below the registered minimum settles the
    question. A count at or above it settles nothing: litter, sex, batch and pairing are not public fields.
    """
    undeclared = [] if project["single_cell"] else ["ASSAY_NOT_DECLARED_SINGLE_CELL"]
    reasons = [code for code, bad in (("NO_RD10", "rd10" not in project["models"]),
                                      ("SORTED_OR_ENRICHED", project["sorted"])) if bad]
    status, reasons = _g6_design(project) if not reasons else ("INELIGIBLE", reasons)
    if status == "INELIGIBLE":
        return status, reasons + undeclared
    if undeclared:
        reasons = [r for r in reasons if r != "CANDIDATE_FOR_CUSTODIAN_REVIEW"]
    return status, undeclared + reasons


def _g6_design(project):
    arms, treated = project["arms"], project["arms_treated"]
    every = sorted({key.split("|")[1] for key in arms})
    wild, blank = _controls(arms, every)
    if not arms and treated:
        return "INELIGIBLE", ["INTERVENTION_PRESENT"]
    if wild + blank == 0:
        return "INELIGIBLE", ["NO_WT_ARM"]
    at_age = min(_at(arms, "rd10", ["P21"]), sum(_controls(arms, ["P21"])))
    if min(_total(arms, "rd10"), wild + blank) < G6_MINIMUM:
        return "INELIGIBLE", ["FEWER_THAN_6_SAMPLES_PER_GENOTYPE" + ("_AT_P21" if at_age else "")]
    possible = ("P21", "W3", "unknown")
    if min(_at(arms, "rd10", possible), sum(_controls(arms, possible))) < G6_MINIMUM:
        if at_age:
            return "INELIGIBLE", ["FEWER_THAN_6_SAMPLES_PER_GENOTYPE_AT_P21"]
        seen = any(key.endswith("|P21") for key in list(arms) + list(treated))
        return "INELIGIBLE", ["NO_RD10_WT_PAIR_AT_P21" if seen else "NO_P21_SAMPLES"]
    reasons = []
    if at_age >= G6_MINIMUM:
        reasons.append("CANDIDATE_FOR_CUSTODIAN_REVIEW")
    else:
        for age, code in (("W3", "AGE_GIVEN_IN_WEEKS"), ("unknown", "AGE_NOT_IN_PUBLIC_FIELDS")):
            if _at(arms, "rd10", [age]) + sum(_controls(arms, [age])):
                reasons.append(code)
    if _controls(arms, possible)[0] < G6_MINIMUM:
        reasons.append("CONTROL_ARM_NOT_LABELLED")
    return "BLOCKED_BY_DATA", reasons + ATTESTATIONS


def screen_m1(project):
    """Whether the public design looks compatible with CONE-M1/1. Never a decision under that protocol.

    Three answers: apparently incompatible, apparently compatible, or unknown because a public field is
    silent. An assay that is not declared single cell is unknown: one held single-cell cohort is declared
    plain transcriptomic.
    """
    arms = project["arms"]
    mutants = sorted(set(project["models"]) & GENETIC_RP)
    every = sorted({key.split("|")[1] for key in arms})
    wild, blank = _controls(arms, every)
    most = max((_total(arms, m) for m in mutants), default=0)
    faults = [code for code, bad in (
        ("NO_GENETIC_RP_MODEL", not mutants),
        ("SORTED_NOT_DROPLET", project["sorted"]),
        ("NO_WT_ARM", bool(mutants) and wild + blank == 0),
        ("FEWER_THAN_4_SAMPLES_PER_ARM", bool(mutants) and wild + blank > 0
         and min(most, wild + blank) < M1_MINIMUM)) if bad]
    best = lambda controls: max((min(_at(arms, m, [age]), controls(age)) for m in mutants for age in every),
                                default=0)
    if not faults and best(lambda age: sum(_controls(arms, [age]))) < M1_MINIMUM:
        faults = ["FEWER_THAN_4_SAMPLES_PER_ARM_AT_ONE_AGE"]
    if faults:
        return "NOT_SCREENED", ["APPARENTLY_INCOMPATIBLE:" + ",".join(faults)]
    unknown = [code for code, bad in (
        ("ASSAY_NOT_DECLARED_SINGLE_CELL", not project["single_cell"]),
        ("CONTROL_ARM_NOT_LABELLED", best(lambda age: _controls(arms, [age])[0]) < M1_MINIMUM)) if bad]
    first = "COMPATIBILITY_UNKNOWN:" + ",".join(unknown) if unknown else "APPARENTLY_COMPATIBLE_DESIGN"
    return "NOT_SCREENED", [first, "RAW_MATRICES_AND_EMPTY_DROPLETS_UNVERIFIED", "M1_INTAKE_NOT_RUN_BY_CYCLE_5"]


def classify(project_id, project, register):
    """One row of the eligibility table. ``register`` maps a BioProject to what the repository already holds."""
    known = register.get(project_id)
    g6, m1 = screen_g6(project), screen_m1(project)
    reserve = ""
    if known and known.get("g6_excluded", True):
        g6 = ("EXCLUDED_BY_G6_RULE", [f"REGISTERED:{known['id']}"])
    if known and known.get("m1_excluded", True):
        m1 = ("EXCLUDED_BY_M1_RULE", [f"REGISTERED:{known['id']}"])
    if known and known.get("status"):
        status = {"EXCLUDED": "INELIGIBLE", "EXPLORATORY_REFERENCE": "DEVELOPMENT_ONLY"}.get(
            known["status"], known["status"])
    else:
        status = "BLOCKED_BY_DATA" if g6[0] == "BLOCKED_BY_DATA" else "INELIGIBLE"
        open_g6 = g6[0] == "BLOCKED_BY_DATA"
        open_m1 = not m1[1][0].startswith("APPARENTLY_INCOMPATIBLE")
        reserve = {(True, True): "RESERVED_PENDING_OWNER_DECISION", (True, False): "LEAVE_UNOPENED_FOR_G6_CUSTODIAN",
                   (False, True): "LEAVE_UNOPENED_FOR_M1_SELECTION", (False, False): ""}[open_g6, open_m1]
    return dict(
        project=project_id, registered=known["id"] if known else "", c5_class=status,
        g6_status=g6[0], g6_reasons=g6[1], m1_status=m1[0], m1_reasons=m1[1], reserve=reserve,
        outcomes_opened=False, single_cell=project["single_cell"], models=project["models"],
        arms=project["arms"], arms_treated=project["arms_treated"], biosamples=project["biosamples"],
        runs=project["runs"], gsm=project["gsm"], release=project["release"],
        raw_reads_public=bool(set(project["filetypes"]) & {"fastq", "sra", "bam", "cram"}))


def series_aliases(soft):
    """Project, study and series relations of one GEO series file. Nothing else is read."""
    out = dict(series="", bioprojects=[], sra_studies=[], super_series=[], sub_series=[], samples=0)
    for line in soft.splitlines():
        if line.startswith("^SERIES = "):
            out["series"] = line.split("= ", 1)[1].strip()
        elif line.startswith("!Series_sample_id"):
            out["samples"] += 1
        elif line.startswith("!Series_relation"):
            value = line.split("= ", 1)[1]
            if value.startswith("BioProject"):
                out["bioprojects"] += re.findall(r"PRJ[A-Z]{2}\d+", value)
            elif value.startswith("SRA"):
                out["sra_studies"] += re.findall(r"[SED]RP\d+", value)
            elif value.startswith("SubSeries of"):
                out["super_series"] += re.findall(r"GSE\d+", value)
            elif value.startswith("SuperSeries of"):
                out["sub_series"] += re.findall(r"GSE\d+", value)
    return out


def series_design(soft):
    """Listed sample characteristics per GEO sample. Titles, summaries and unlisted keys are skipped."""
    out, current = {}, None
    for line in soft.splitlines():
        if line.startswith("^SAMPLE = "):
            current = out.setdefault(line.split("= ", 1)[1].strip(), dict(attributes={}))
        elif current is None or " = " not in line:
            continue
        elif line.startswith("!Sample_characteristics_ch1"):
            key, _, value = line.split("= ", 1)[1].partition(":")
            if normal_key(key) in DESIGN_KEYS and value.strip():
                current["attributes"].setdefault(normal_key(key), []).append(value.strip()[:80])
        elif line.startswith(("!Sample_library_source", "!Sample_organism_ch1", "!Sample_library_strategy")):
            field = line.split(" = ", 1)[0].removeprefix("!Sample_").removesuffix("_ch1")
            current[field] = line.split("= ", 1)[1].strip()[:80]
    return out


COLUMNS = ("id", "project", "aliases", "origin", "c5_class", "g6_status", "g6_reasons", "m1_status", "m1_reasons",
           "reserve", "outcomes_opened", "single_cell", "models", "arms", "biosamples", "raw_reads_public",
           "release", "read", "note")


def write_table(rows, path):
    """Write the eligibility table. Lists are joined with semicolons so that the file stays one row per cohort."""
    def cell(value):
        if isinstance(value, dict):
            return ";".join(f"{k}={v}" for k, v in value.items())
        if isinstance(value, (list, tuple)):
            return ";".join(str(v) for v in value)
        return {True: "yes", False: "no"}.get(value, value) if isinstance(value, bool) else value
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(COLUMNS)
        for row in rows:
            writer.writerow([cell(row.get(c, "")) for c in COLUMNS])
