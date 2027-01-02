"""C6-NOVELTY/1 (O10). Recorded searches for prior work. A search that finds nothing leaves novelty unknown.

Only bibliographic facts, counts and notes written for this project are stored. Raw answers of the services are kept in
a cache outside the repository.
"""

from hashlib import sha256
from pathlib import Path
from urllib.parse import quote
import json
import os
import subprocess
import tempfile
import time

from . import DATA, PLANS, custody
from .util import write_csv, write_json

PLAN, ADDENDUM = PLANS / "C6-NOVELTY-1.json", PLANS / "C6-NOVELTY-1a.json"
FOLDER = DATA / "products" / "O10"
LOG, RECORDS, NOTES, MATRIX = FOLDER / "search_log.json", FOLDER / "records.json", FOLDER / "nearest_studies.json", FOLDER / "novelty_matrix.csv"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
OPEN_TEXT = "https://pmc-oa-opendata.s3.amazonaws.com/{0}.1/{0}.1.txt"
LABELS = ("PRIOR_WORK_FOUND", "CLOSE_PRIOR_WORK", "METHOD_KNOWN", "UNKNOWN")
FORBIDDEN = ("novel", "first to", "unprecedented", "never been", "for the first time")
START = ("35413909", "33847261", "27551484", "36977418", "25957687", "39932789", "41769936", "41578023", "40157442", "42986169", "42842903", "28712537")
COLUMNS = ["id", "proposal", "claim", "source", "stage", "query", "date", "period", "filters", "hits", "nearest_pmid", "nearest_doi", "nearest_title",
           "nearest_year", "reading_extent", "comparison", "label"]


def cache():
    folder = Path(os.environ.get("RETINA_C6_WORK") or tempfile.gettempdir()) / "C6-NOVELTY"
    folder.mkdir(parents=True, exist_ok=True)
    return custody.outside(folder)


def summary_cache_name(part):
    """Deterministic cache filename for an ordered PMID batch across Python processes."""
    digest = sha256(",".join(part).encode("utf-8")).hexdigest()[:16]
    return f"summary_{part[0]}_{len(part)}_{digest}.json"


def query_cache_name(key, query, date):
    """Cache filename bound to the query key, actual query text and retrieval date."""
    digest = sha256(f"{query}\0{date}".encode("utf-8")).hexdigest()[:16]
    return f"{key}_{date}_{digest}.json"


def get(url, name, offline=False, *, refresh=False):
    """One request, kept in the cache outside the repository. Custody applies to the URL."""
    custody.check(url)
    path = cache() / name
    if offline:
        if not path.is_file():
            raise FileNotFoundError(name)
        return path.read_bytes()
    if refresh or not path.is_file():
        done = subprocess.run(["curl", "-sS", "--fail", "--max-time", "90", "-o", str(path), url], capture_output=True, text=True)
        time.sleep(0.4)
        if done.returncode:
            path.unlink(missing_ok=True)
            raise ConnectionError(done.stderr.strip()[:300])
    return path.read_bytes()


def _load_or_fetch_query(url, key, query, date, offline=False):
    """Fetch or replay a query bound to its exact query text and retrieval date."""
    name = query_cache_name(key, query, date)
    meta_path = cache() / (name + ".meta.json")
    raw = get(url, name, offline=offline, refresh=not offline)
    if offline:
        retrieved_on = json.loads(meta_path.read_text(encoding="utf-8"))["retrieved_on"] if meta_path.is_file() else date
    else:
        retrieved_on = date
        meta_path.write_text(json.dumps(dict(key=key, query=query, url=url, retrieved_on=retrieved_on), sort_keys=True), encoding="utf-8")
    return raw, retrieved_on


def summaries(ids, offline=False):
    """Title, journal, date, DOI and publication types of PubMed records, by PMID."""
    out = {}
    ids = sorted(set(ids))
    for start in range(0, len(ids), 100):
        part = ids[start:start + 100]
        raw = get(f"{EUTILS}esummary.fcgi?db=pubmed&retmode=json&id={','.join(part)}", summary_cache_name(part), offline)
        result = json.loads(raw)["result"]
        for uid in result.get("uids", []):
            one = result[uid]
            ids_of = {a["idtype"]: a["value"] for a in one.get("articleids", [])}
            out[uid] = dict(pmid=uid, title=one.get("title", ""), journal=one.get("source", ""), date=one.get("pubdate", ""),
                            year=(one.get("pubdate") or "")[:4], doi=ids_of.get("doi"), pmcid=ids_of.get("pmc"), first_author=one.get("sortfirstauthor", ""),
                            types=one.get("pubtype", []), flagged=[t for t in one.get("pubtype", []) if "Retract" in t or "Erratum" in t or "Expression of Concern" in t])
    return out


def pubmed(term, key, size=8, offline=False, date="unknown"):
    url = f"{EUTILS}esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax={size}&term={quote(term)}"
    raw, retrieved_on = _load_or_fetch_query(url, key, term, date, offline=offline)
    found = json.loads(raw)["esearchresult"]
    return int(found["count"]), found.get("idlist", []), retrieved_on


def europe_pmc(query, key, size=8, offline=False, date="unknown"):
    url = f"{EPMC}?query={quote(query)}&format=json&pageSize={size}&resultType=lite"
    raw, retrieved_on = _load_or_fetch_query(url, key, query, date, offline=offline)
    found = json.loads(raw)
    rows = [dict(pmid=r.get("pmid"), pmcid=r.get("pmcid"), doi=r.get("doi"), title=r.get("title", ""), journal=r.get("journalTitle", ""),
                 year=r.get("pubYear", ""), source=r.get("source")) for r in found.get("resultList", {}).get("result", [])]
    return int(found.get("hitCount", 0)), rows, retrieved_on


def search(date, offline=False):
    """Every query of the plan, in the order of the plan. Writes the log and the confirmed records."""
    plan, log, wanted = json.loads(PLAN.read_text(encoding="utf-8")), [], set(START)
    added = json.loads(ADDENDUM.read_text(encoding="utf-8"))
    rounds = [("planned", key, claim) for key, claim in plan["claims"].items()] + \
             [("added after the first hit lists were read (C6-NOVELTY/1a)", key, claim) for key, claim in added["claims"].items()]
    for stage, key, claim in rounds:
        tag = "" if stage == "planned" else "a"
        for source, queries in (("pubmed", claim["pubmed"]), ("europe_pmc", claim["europe_pmc"])):
            for number, query in enumerate(queries, 1):
                entry = dict(id=key, proposal=plan["claims"][key]["proposal"], source=source, query=query, date=date, period=plan["period"], stage=stage,
                             filters="sorted by relevance; first eight records kept; no date, language or type filter beyond the query")
                try:
                    if source == "pubmed":
                        count, ids, retrieved_on = pubmed(query, f"{key}{tag}_pubmed_{number}", offline=offline, date=date)
                        entry.update(status="DONE", hits=count, pmids=ids, date=retrieved_on)
                        wanted.update(ids)
                    else:
                        count, rows, retrieved_on = europe_pmc(query, f"{key}{tag}_epmc_{number}", offline=offline, date=date)
                        entry.update(status="DONE", hits=count, records=rows, pmids=[r["pmid"] for r in rows if r["pmid"]], date=retrieved_on)
                        wanted.update(r["pmid"] for r in rows if r["pmid"])
                except (ConnectionError, FileNotFoundError) as error:
                    entry.update(status="BLOCKED_BY_NETWORK", hits=None, pmids=[], why=str(error))
                log.append(entry)
    records = summaries(wanted, offline)
    write_json(LOG, dict(id="C6-NOVELTY/1", date=date, queries=len(log), done=sum(e["status"] == "DONE" for e in log), log=log))
    write_json(RECORDS, dict(id="C6-NOVELTY/1", confirmed_on=date, source="NCBI E-utilities esummary", start=list(START),
                             start_confirmed=all(p in records for p in START), records=records))
    return log, records


def terms_in_full_text(pmcid, terms, offline=False):
    """How often each term occurs in the open-access text of one article, with the sentences around it for reading. Not stored."""
    text = get(OPEN_TEXT.format(pmcid), f"text_{pmcid}.txt", offline).decode("utf-8", "replace")
    lower, out = text.lower(), {}
    for term in terms:
        places, at = [], lower.find(term.lower())
        while at >= 0:
            places.append(at)
            at = lower.find(term.lower(), at + 1)
        out[term] = dict(count=len(places), around=[" ".join(text[max(0, p - 160):p + 200].split()) for p in places[:3]])
    return dict(pmcid=pmcid, characters=len(text), terms=out)


def matrix():
    """The novelty matrix: one row per query, with the nearest study and the comparison written after reading."""
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    log, records = json.loads(LOG.read_text(encoding="utf-8"))["log"], json.loads(RECORDS.read_text(encoding="utf-8"))["records"]
    notes = json.loads(NOTES.read_text(encoding="utf-8"))
    rows = []
    for entry in log:
        note = notes["claims"][entry["id"]]
        near = records.get(str(note["nearest_pmid"]), {}) if note.get("nearest_pmid") else {}
        rows.append(dict(id=entry["id"], proposal=entry["proposal"], claim=plan["claims"][entry["id"]]["claim"], source=entry["source"], stage=entry["stage"], query=entry["query"],
                         date=entry["date"], period=entry["period"], filters=entry["filters"], hits=entry["hits"] if entry["status"] == "DONE" else entry["status"],
                         nearest_pmid=note.get("nearest_pmid"), nearest_doi=near.get("doi"), nearest_title=near.get("title"), nearest_year=near.get("year"),
                         reading_extent=note["reading_extent"], comparison=note["comparison"], label=note["label"]))
    faults = validate(rows, notes, records)
    if faults:
        raise ValueError("; ".join(faults))
    write_csv(MATRIX, rows, COLUMNS)
    return rows


def validate(rows, notes, records):
    """T26: a cited PMID must be a confirmed record; a label must be one of the plan; no claim of novelty; reading recorded."""
    faults = []
    for key, note in notes["claims"].items():
        if note["label"] not in LABELS:
            faults.append(f"{key}: unknown label {note['label']}")
        for study in note.get("studies", []):
            if str(study["pmid"]) not in records:
                faults.append(f"{key}: PMID {study['pmid']} is not a confirmed record")
            if study["reading_extent"] not in ("TITLE", "ABSTRACT", "FULL_TEXT_TERMS"):
                faults.append(f"{key}: reading extent of {study['pmid']} is not recorded")
        read = {s["reading_extent"] for s in note.get("studies", [])}
        if note["label"] == "PRIOR_WORK_FOUND" and not read & {"ABSTRACT", "FULL_TEXT_TERMS"}:
            faults.append(f"{key}: PRIOR_WORK_FOUND needs a study read beyond its title")
        text = json.dumps(note).lower()
        faults += [f"{key}: the word '{word}' claims originality" for word in FORBIDDEN if word in text]
    for row in rows:
        if row["nearest_pmid"] and str(row["nearest_pmid"]) not in records:
            faults.append(f"{row['id']}: nearest PMID {row['nearest_pmid']} is not a confirmed record")
    return faults


SHEETS = FOLDER / "article_sheets.json"
TEXT_FIELDS = ("question", "shared_data", "already_published", "difference_of_cycle6", "favourable_finding", "negative_result", "biggest_threat",
               "main_figure", "pending_dependency", "feasibility", "decision")


def start_table():
    """The twelve PMIDs named by the owner, as PubMed returned them on the day of the search."""
    records = json.loads(RECORDS.read_text(encoding="utf-8"))["records"]
    return [dict(pmid=p, first_author=records[p]["first_author"], year=records[p]["year"], journal=records[p]["journal"], doi=records[p]["doi"],
                 pmcid=records[p]["pmcid"], title=records[p]["title"], flagged=", ".join(records[p]["flagged"]) or "none") for p in START]


def validate_sheets(sheets=None, records=None):
    """T26: numbers only with a source, cited studies confirmed, one grade per sheet, no claim of originality, nothing registered as published."""
    import re
    from . import ROOT
    sheets = sheets or json.loads(SHEETS.read_text(encoding="utf-8"))
    records = records or json.loads(RECORDS.read_text(encoding="utf-8"))["records"]
    number, faults = re.compile(r"(?<![A-Za-z0-9/\-])\d+(?:[.,]\d+)?(?![A-Za-z0-9])"), []
    for sheet in sheets["sheets"]:
        key = sheet["id"]
        for name in TEXT_FIELDS:
            if number.search(re.sub(r"Cycle \d", "Cycle", sheet[name])):
                faults.append(f"{key}.{name}: a number without a source")
            faults += [f"{key}.{name}: the word '{word}' claims originality" for word in FORBIDDEN if word in sheet[name].lower()]
        for entry in sheet["numbers"]:
            if not (ROOT / entry["source"]).is_file():
                faults.append(f"{key}: the source {entry['source']} does not exist")
        if not sheet["nearest_studies"]:
            faults.append(f"{key}: no study is cited")
        faults += [f"{key}: PMID {p} is not a confirmed record" for p in sheet["nearest_studies"] if str(p) not in records]
        if sheet["grade"] not in ("F1", "F2"):
            faults.append(f"{key}: the grade must be F1 or F2, not a mixture")
        if sheet["grade"] == "F1" and any("manifests/cycle5" in e["source"] or "C6-PANEL" in e["source"] for e in sheet["numbers"]):
            faults.append(f"{key}: an F1 sheet cites an F2 result")
    text = json.dumps(sheets).lower()
    faults += [f"the sheets say '{word}'" for word in ("submitted to", "accepted by", "published in", "in press") if word in text]
    if "internal" not in sheets["status"].lower():
        faults.append("the sheets are not marked internal")
    return faults
