"""Cohort eligibility table for an independent test of D03. Design metadata only.

One row per accession. A row never says ELIGIBLE: the registered G6 design asks for litter, sex,
batch and pairing attestations that no public field carries. Nothing here opens a count
matrix, a processed table, a figure or a supplementary result, and nothing here runs the
search or the selection of the cone method, which belong to that protocol.

Inputs, all inside the repository and read as they are:
the Cycle 3 cohort register, the G6 protocol, the snapshot of the cone method's register,
the GEO alias file and the design scan of the public SRA metadata.
"""

from collections import Counter
import hashlib
import json

from . import DATA, ROOT, cohorts

SOURCES = dict(
    cycle3="manifests/discovery/cycle3/cohorts.json", g6="manifests/discovery/cycle4/g6_protocol.json",
    m1="manifests/cycle5/m1_register.json", aliases="manifests/cycle5/geo_aliases.json",
    scan="manifests/cycle5/sra_design_scan.json", leads="manifests/cycle5/leads.json")
TABLE = DATA / "COHORT_ELIGIBILITY.csv"
SUMMARY = DATA / "eligibility_summary.json"


def register(cycle3, g6, m1, aliases):
    """What the repository already holds, keyed by every series, sub-series and project that names it."""
    entries = {}

    def entry(accession):
        if accession not in entries:
            entries[accession] = dict(id=accession, status=None, reason="", g6_excluded=False, m1_excluded=False,
                                      origin=[], projects=[], m1_decision=None)
        return entries[accession]

    for candidate in cycle3["candidates"]:
        e = entry(candidate["id"])
        e.update(status=candidate["decision"], reason=candidate.get("reason", ""), g6_excluded=True)
        e["projects"].append(candidate["project"])
        e["origin"].append("cycle3_candidate")
    for accession in cycle3["excluded_history"]:
        e = entry(accession)
        e["g6_excluded"] = True
        e["origin"].append("cycle3_excluded_history")
    for accession in g6["additional_exclusions"]:
        e = entry(accession)
        e["g6_excluded"] = True
        e["origin"].append("g6_additional_exclusion")
    for accession in m1["excluded"]:
        e = entry(accession)
        e["m1_excluded"] = True
        e["origin"].append("m1_excluded")
    for screened in m1["screened"]:
        e = entry(screened["accession"])
        e["m1_decision"] = (screened["decision"], list(screened["reasons"]))
        e["origin"].append("m1_screened")
    for e in list(entries.values()):
        if any(o.startswith("cycle3") for o in e["origin"]):
            e["m1_excluded"] = True
        known = aliases.get(e["id"], {})
        e["projects"] = sorted(set(e["projects"]) | set(known.get("bioprojects", [])))
        e["aliases"] = sorted(set(known.get("sub_series", [])) | set(known.get("super_series", []))
                              | set(known.get("sra_studies", [])))
    out = dict(entries)
    for e in entries.values():
        for other in e["projects"] + e["aliases"]:
            out.setdefault(other, e)
    return out


def _series_fields(design):
    text = " ".join(value for values in design.get("attributes", {}).values() for value in values)
    return dict(mouse=any(o.startswith("Mus") for o in design.get("organisms", [])), models=cohorts.models(text),
                single_cell=any("single cell" in s.lower() for s in design.get("library_sources", [])))


def _registered(e, scan, aliases):
    """Row of a registered accession: its recorded decision first, public design fields otherwise."""
    project = next((scan["projects"][p] for p in e["projects"] if p in scan["projects"]), None)
    design = aliases.get(e["id"], {}).get("design")
    row = dict(id=e["id"], project=e["projects"], aliases=e["aliases"], origin=e["origin"], reserve="",
               outcomes_opened=False, single_cell="", models=[], arms={}, biosamples="", raw_reads_public="",
               release="", read="register_only", note=e["reason"])
    if project:
        seen = cohorts.classify(e["id"], project, {})
        row.update({k: seen[k] for k in ("single_cell", "models", "arms", "biosamples", "raw_reads_public")},
                   release=seen["release"][0] if seen["release"] else "", read="sra_run_fields")
        g6, m1 = (seen["g6_status"], seen["g6_reasons"]), (seen["m1_status"], seen["m1_reasons"])
    elif design:
        fields = _series_fields(design)
        row.update(single_cell=fields["single_cell"], models=fields["models"], biosamples=design["samples"],
                   read="geo_series_design_fields")
        faults = (["OTHER_ORGANISM"] if not fields["mouse"] else
                  ["NO_RD10_IN_SERIES_DESIGN_FIELDS"] if "rd10" not in fields["models"] else [])
        g6 = ("INELIGIBLE", faults) if faults else ("BLOCKED_BY_DATA", ["SAMPLE_COUNTS_NOT_READ"])
        m1 = ("NOT_SCREENED", ["APPARENTLY_INCOMPATIBLE:OTHER_ORGANISM"] if not fields["mouse"]
              else ["COMPATIBILITY_UNKNOWN:SAMPLE_COUNTS_NOT_READ"])
    else:
        g6, m1 = ("BLOCKED_BY_DATA", ["DESIGN_NOT_READ"]), ("NOT_SCREENED", ["COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ"])
    if e["g6_excluded"]:
        g6 = ("EXCLUDED_BY_G6_RULE", [f"REGISTERED:{e['id']}"])
    if e["m1_decision"]:
        m1 = (e["m1_decision"][0] + "_UNDER_M1", e["m1_decision"][1])
    elif e["m1_excluded"]:
        m1 = ("EXCLUDED_BY_M1_RULE", [f"REGISTERED:{e['id']}"])
    if e["status"]:
        status = {"EXCLUDED": "INELIGIBLE", "EXPLORATORY_REFERENCE": "DEVELOPMENT_ONLY"}.get(e["status"], e["status"])
    else:
        status = "BLOCKED_BY_DATA" if g6[0] == "BLOCKED_BY_DATA" else "INELIGIBLE"
        open_m1 = m1[0] == "NOT_SCREENED" and not m1[1][0].startswith("APPARENTLY_INCOMPATIBLE")
        row["reserve"] = {(True, True): "RESERVED_PENDING_OWNER_DECISION",
                          (True, False): "LEAVE_UNOPENED_FOR_G6_CUSTODIAN",
                          (False, True): "LEAVE_UNOPENED_FOR_M1_SELECTION",
                          (False, False): ""}[g6[0] == "BLOCKED_BY_DATA", open_m1]
    row.update(c5_class=status, g6_status=g6[0], g6_reasons=g6[1], m1_status=m1[0], m1_reasons=m1[1])
    return row


def table(known, scan, aliases, leads):
    """Rows for registered accessions, for scanned projects nobody registered, and for unread leads."""
    rows, done = [], set()
    for e in sorted({id(e): e for e in known.values()}.values(), key=lambda e: e["id"]):
        rows.append(_registered(e, scan, aliases))
        done.update(e["projects"])
    for project_id in sorted(set(scan["projects"]) - done):
        if project_id in known:
            continue
        seen = cohorts.classify(project_id, scan["projects"][project_id], {})
        rows.append(dict(
            id=project_id, project=[project_id], aliases=[], origin=["sra_scan"], c5_class=seen["c5_class"],
            g6_status=seen["g6_status"], g6_reasons=seen["g6_reasons"], m1_status=seen["m1_status"],
            m1_reasons=seen["m1_reasons"], reserve=seen["reserve"], outcomes_opened=False,
            single_cell=seen["single_cell"], models=seen["models"], arms=seen["arms"],
            biosamples=seen["biosamples"], raw_reads_public=seen["raw_reads_public"],
            release=seen["release"][0] if seen["release"] else "", read="sra_run_fields",
            note="Treated samples: " + ";".join(f"{k}={v}" for k, v in seen["arms_treated"].items())
            if seen["arms_treated"] else ""))
    for lead in leads:
        seen = [row for row in rows if set(lead.get("aliases", [])) & (set(row["project"]) | {row["id"]})]
        if seen:
            seen[0]["aliases"] = sorted(set(seen[0]["aliases"]) | {lead["id"]})
            continue
        rows.append(dict(
            id=lead["id"], project=[], aliases=lead.get("aliases", []), origin=["lead"], c5_class="BLOCKED_BY_DATA",
            g6_status="NOT_SCREENED", g6_reasons=["DESIGN_NOT_READ"], m1_status="NOT_SCREENED",
            m1_reasons=["COMPATIBILITY_UNKNOWN:DESIGN_NOT_READ"], reserve="LEAVE_UNOPENED_UNTIL_SCREENED",
            outcomes_opened=False, single_cell="", models=[], arms={}, biosamples="", raw_reads_public="",
            release="", read="identifier_only", note=lead.get("note", "")))
    return rows


def sensitivity(scan):
    """How much of what the repository already holds the scan would have found. Measured, not assumed."""
    held = scan["held"].values()
    kept = [h for h in held if h["runs_kept_by_the_retina_filter"] > 0]
    return dict(held=len(held), kept_by_the_tissue_filter=len(kept),
                with_a_degeneration_label=sum(bool(h["degeneration_label"]) for h in held),
                kept_and_labelled=sum(bool(h["degeneration_label"]) for h in kept),
                declared_or_hinted_single_cell=sum(bool(h["single_cell"]) for h in held))


def counts(rows):
    return {key: dict(sorted(Counter(row[key] for row in rows).items()))
            for key in ("c5_class", "g6_status", "m1_status", "reserve", "read")}


def _load(name):
    return json.loads((ROOT / SOURCES[name]).read_text(encoding="utf-8"))


def build():
    """The table and its summary, from the files named in SOURCES."""
    scan, aliases = _load("scan"), _load("aliases")
    rows = table(register(_load("cycle3"), _load("g6"), _load("m1"), aliases), scan, aliases, _load("leads"))
    summary = dict(
        id="C5-ELIGIBILITY/1", rows=len(rows), counts=counts(rows), eligible=0, outcomes_opened=0,
        scan=dict(totals=scan["totals"], filter=scan["filter"], recall_on_held_cohorts=sensitivity(scan)),
        held_for_a_decision=sorted(r["id"] for r in rows if r["reserve"] == "RESERVED_PENDING_OWNER_DECISION"),
        sources={name: dict(path=path, sha256=hashlib.sha256((ROOT / path).read_bytes()).hexdigest())
                 for name, path in sorted(SOURCES.items())})
    return rows, summary


def write():
    rows, summary = build()
    cohorts.write_table(rows, TABLE)
    SUMMARY.write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return summary
