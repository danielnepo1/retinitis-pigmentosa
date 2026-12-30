"""Join reviewed public evidence and rerun aggregate analyses for Matrix.

No source supplied by a visitor is read. Stable ID joins keep publications,
data sets, evidence items and overlapping selections distinct.
"""
import csv
from graphlib import TopologicalSorter, CycleError
from hashlib import sha256
import io
import json
import re

from retina_matrix import release
from retina_matrix.validation import check, digest
from . import DATA, ROOT, read, revision, catalog, cycle3
from .observatory_analysis import BASE, report
from .observatory_design import design

ATLAS = "manifests/discovery/atlas.csv"
EXPRESSION = "gene-expression/expression.csv"
CSV_INPUTS = (EXPRESSION, "results/phase5/glia/prox1_acuity.csv",
              "results/phase5_ext/lysosome/contrasts.csv", "results/phase5_ext/rho/pairs.csv")
INDEXES = ("literature/index.csv", "data/publications.csv", "manifests/phase5_ext/pubmed.csv")
CAMPAIGNS = {f"H{i}" for i in range(1, 6)}
NODES = {"cause", "mediator", "molecular", "cellular", "functional", "alternative", "confounders"}
FIELDS = set("""id question refs hypotheses genes anatomy pathway species genotype stage method
              independent_unit n controls result measure uncertainty limits location design
              transforms links level review""".split())
CLASS_LABELS = {"Bipolares": "Bipolar cells", "Horizontais": "Horizontal cells",
                "Ganglionares": "Ganglion cells"}
# These are deliberately not claims of independent validation.
F2 = {"RHO-PAIRS", "D01", "D03", "OBS-D03-1", "OBS-D04-1", "HUMAN-RNA",
      "VHL", "PROX1", "IDUA-RPE"}


def extract_pmids(public_text):
    """Extract URLs or explicit PMID markers only, deduplicated in first appearance order."""
    return list(dict.fromkeys(re.findall(
        r"(?:pubmed\.ncbi\.nlm\.nih\.gov/|\bPMID\s*:?\s*)([1-9]\d{0,8})\b", public_text, re.I)))


def compare_share(public_text, shared):
    """Compare an authorized text or Markdown export without storing its content."""
    ids = extract_pmids(public_text)
    expected = shared["linked_pmids"]
    return dict(matches_in_order=ids == expected, unique_pmids=len(ids),
                missing=[p for p in expected if p not in ids],
                unreviewed=[p for p in ids if p not in expected])


def inventory():
    """The historical English edition pins the extra CSV inputs used below."""
    table = {}
    for line in (ROOT / "migration/edition.sha256").read_text().splitlines():
        checksum, name = line.split("  ", 1)
        table[name] = checksum
    return table | revision.updates()


def checked_bytes(name, pins):
    path = ROOT / name
    check(name in pins and path.resolve() == path and path.is_relative_to(ROOT),
          "Untracked Observatory input")
    payload = path.read_bytes()
    check(sha256(payload).hexdigest() == pins[name], "Observatory input changed: " + name)
    return payload


def table(name, pins):
    return csv.DictReader(io.StringIO(checked_bytes(name, pins).decode("utf-8-sig")))


def unique(rows, field):
    index = {r[field]: r for r in rows}
    check(len(index) == len(rows), f"Duplicate {field}")
    return index


def validate_graph(h):
    check(set(h) == NODES | {"id", "question", "title", "pmids", "sources", "genes", "edges",
          "support", "counter", "identifiable", "prediction", "experiment", "refutation"}
          and all(h.values()), "Incomplete hypothesis")
    dag = TopologicalSorter()
    nodes = set()
    for a, b in h["edges"]:
        nodes.update((a, b))
        dag.add(b, a)
    check(nodes == NODES and len({tuple(e) for e in h["edges"]}) == len(h["edges"]),
          "Unlinked or repeated hypothesis nodes")
    try:
        list(dag.static_order())
    except CycleError as exc:
        raise ValueError("Causal graph contains a cycle") from exc


def validate(shared, sources, hypotheses, evidence, structures):
    papers = sources["papers"]
    refs = unique(papers, "pmid")
    check(sources["summary"] == dict(shared=len(shared["linked_pmids"]), papers=len(papers),
          bodies=sum(bool(p["body_chars"]) for p in papers), findings=len(evidence),
          hypotheses=len(hypotheses)), "Corpus summary differs from rows")
    check(shared["base"] == BASE and [p["pmid"] for p in papers if p["origin"] == "share"]
          == shared["linked_pmids"] and len(shared["linked_pmids"]) == 18,
          "Share inventory mismatch")
    check(len({p["doi"].lower() for p in papers}) == len(papers), "Duplicate DOI")
    pmcids = [p["pmcid"] for p in papers if p["pmcid"]]
    check(len(set(pmcids)) == len(pmcids), "Duplicate PMCID")
    for p in papers:
        check(p["title"] and p["authors"] and p["journal"] and p["publication_date"]
              and p["url"] == f"https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/"
              and re.fullmatch(r"\d+", p["pmid"]) and re.fullmatch(r"10\.\d+/\S+", p["doi"])
              and (not p["pmcid"] or re.fullmatch("PMC[0-9]+", p["pmcid"]))
              and re.fullmatch("[a-f0-9]{64}", p["abstract_utf8_sha256"])
              and p["license"] and p["access"], "Incomplete citation")
    trial = sources["registry"]
    check(trial["nct_id"] == "NCT07408232" and trial["has_posted_results"] is False,
          "Reassess OCT-980 before use")
    check(unique(hypotheses, "id").keys() == CAMPAIGNS, "Campaign mismatch")
    for h in hypotheses:
        validate_graph(h)
        check(set(h["pmids"]) <= refs.keys(), "Unresolved hypothesis reference")
    ids = unique(evidence, "id")
    check(F2 | {"OBS-D02-1", "OCT-980", "TREM-RNA", "TREM-LOSS"} <= ids.keys(),
          "Missing Observatory finding")
    all_refs = {*refs, trial["nct_id"]}
    used = set()
    for row in evidence:
        check(FIELDS <= row.keys() <= FIELDS | {"visits"}
              and all(row[k] for k in FIELDS - {"genes", "links"}), "Incomplete finding")
        check(set(row["anatomy"]) <= structures.keys() and set(row["hypotheses"]) <= CAMPAIGNS
              and set(row["refs"]) <= all_refs, "Unresolved finding")
        expected = ("F2" if row["id"] in F2 else "F1" if row["id"] == "OBS-D02-1"
                    else "Protocol" if row["id"] in {"NAC-PLAN", "OCT-980"}
                    else "Review" if row["id"] == "REVIEW" else "Literature")
        check(row["level"] == expected, "Evidence class mismatch")
        used.update(row["refs"])
        for visit in row.get("visits", []):
            check(visit["ref"] in row["refs"] and "NCT00999609" in row["links"],
                  "Unknown follow-up")
    check(used == all_refs, "Unlinked publication")
    for key in ("D03", "OBS-D03-1", "TREM-RNA", "RD10"):
        check("GSE183206" in ids[key]["links"], "D03 reuse label missing")


def compare_indexes(sources, pins):
    """Audit the frozen titles by identifier, including absences and retraction flags."""
    refs = unique(sources["papers"], "pmid")
    matches = {p: [] for p in refs}
    for name in INDEXES:
        for line, row in enumerate(table(name, pins), 2):
            pmid = row["pmid"]
            if pmid not in refs:
                continue
            p = refs[pmid]
            check(row.get("retracted") != "yes" and
                  (not row.get("doi") or row["doi"].casefold() == p["doi"].casefold()),
                  "Study requires renewed review: " + pmid)
            matches[pmid].append(f"{name}:{line}")
    old = "manifests/discovery/cycle3/papers.json"
    for n, line in enumerate(checked_bytes(old, pins).decode().splitlines(), 1):
        m = re.search(r'"pmid": "(\d+)"', line)
        if m and m[1] in refs:
            matches[m[1]].append(f"{old}:{n}")
    for pmid, p in refs.items():
        check(set(p["matches"]) == set(matches[pmid]), "Library overlap changed for " + pmid)
    for p in read("cycle3/papers")["records"]:
        if p["pmid"] in refs:
            check(all(refs[p["pmid"]][key] == p[key] for key in ("doi", "abstract_utf8_sha256")),
                  "Check changed Cycle 3 article")


def measurements(pins, genes):
    # This is a view of released group summaries. No cell-level data or joins.
    human = []
    for n, row in enumerate(table(EXPRESSION, pins), 2):
        if row["region"] == "Combined" and row["gene"] in genes:
            human.append(dict(geo=row["geo"], gene=row["gene"], line=n,
                              cell=CLASS_LABELS.get(row["cell"], row["cell"]),
                              n=int(row["donors"]), detected=int(row["donors_with_signal"]),
                              median=float(row["median_cpm"]), low=float(row["p25"]),
                              high=float(row["p75"])))
    acuity = [dict(age=int(r["age_measure"]), difference=float(r["difference"]))
              for r in table(CSV_INPUTS[1], pins) if r["dashboard"] == "7i"]
    idua = [dict(floor=int(r["minimum_nuclei"]), pairs=int(r["pairs"]),
                 difference=float(r["median_log2_macula_periphery"]))
            for r in table(CSV_INPUTS[2], pins)
            if r["gene"] == "IDUA" and float(r["pseudocount_cpm"]) == 1]
    variants = [dict(id=r["substitution"], trafficking=float(r["T"]), light=float(r["response"]),
                     dark=float(r["dark_UA"]), position=int(r["position"]))
                for r in table(CSV_INPUTS[3], pins) if r["dashboard"] == "directed"]
    high = [r for r in variants if r["trafficking"] >= .7]
    check((len(variants), len(high), sum(r["light"] < .7 for r in high)) == (34, 23, 9)
          and [r["age"] for r in acuity] == [25, 35, 45, 60]
          and {r["floor"] for r in idua} == {20, 50}, "Unexpected aggregate series")
    calls, overlap = read("cycle3/singlecell"), read("cycle3/discordance")
    cycle3.verify_calls(calls, overlap)
    selections = {k: calls["variants"][k] for k in ("primary", "alternate", "agreement", "strict", "veto")}
    selections.update({k: v for k, v in overlap["variants"].items() if k.startswith("without_")})
    return dict(human=human, prox1=acuity, idua=idua, rho=variants, selections=selections,
                prediction=read("result"), hashes={path: pins[path] for path in CSV_INPUTS})


def compile_atlas(pins):
    shared, sources, evidence, hypotheses = (read("observatory/" + name)
                                             for name in ("import", "sources", "evidence", "hypotheses"))
    structures = unique(list(table(ATLAS, pins)), "id")
    structures["lysosome"] = dict(id="lysosome", scale="subcellular", label="Lysosome",
        description="IDUA activity and storage require enzyme and substrate measurements in each tissue.")
    validate(shared, sources, hypotheses, evidence, structures)
    genes = sorted({g for r in evidence for g in r["genes"]})
    series = measurements(pins, set(genes))
    states = catalog.preregistration()
    return dict(version=1, base=BASE, clinical_n=0, shared=shared, sources=sources, evidence=evidence,
                hypotheses=hypotheses, structures=structures, analysis=report(), measurements=series, design=design(),
                genes=genes, ledger={r["id"]: r["class"] for r in states["ledger"]},
                receipt=sha256((DATA / "observatory.sha256").read_bytes()).hexdigest())


def atlas():
    # Preserve Matrix's integrity gate, including on warm requests.
    release.integrity()
    return compile_atlas(inventory())


def main():
    import argparse
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-share", action="store_true",
                        help="Audit ordered public PMID links on standard input against the receipt.")
    args = parser.parse_args()
    packet = atlas()
    compare_indexes(packet["sources"], inventory())
    if args.check_share:
        comparison = compare_share(sys.stdin.read(), packet["shared"])
        print(json.dumps(comparison, indent=2))
        return 0 if comparison["matches_in_order"] else 1
    print(json.dumps(dict(status="PASS", clinical_n=0, papers=len(packet["sources"]["papers"]),
                          findings=len(packet["evidence"]), hypotheses=len(packet["hypotheses"]),
                          sha256=digest(packet), ledger=packet["ledger"]), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
