"""Searches that the notes of C5-SORTED/1 record as blocked, run later as the addendum C5-SORTED/1-A1.

Three public services are asked for records of sorted or purified cone transcriptomes that compare a mouse model
of retinitis pigmentosa with wild type: GEO DataSets and PMC through the NCBI E-utilities, and Europe PMC. The
open texts of the articles returned are then read from the PMC open-access store, and the sentences that name
sorted, purified or isolated cones beside such a model are kept. Nothing here reads a count, and no number,
verdict or gate of the study is changed.

The series held for the owner and every row of the cohort table with a reserve mark stay closed. A closed series
is never summarised and a closed paper is never read. Both are listed by identifier only. A request carries the
query and nothing else: no address and no name of this repository.

    python3 -m retina_cycle5.addendum_search run    # asks the services and writes the record
    python3 -m retina_cycle5.addendum_search page   # prints the page from the stored record and notes
"""
import csv
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import sorted_cones

ROOT = Path(__file__).resolve().parents[1]
ID = sorted_cones.ID + "-A1"
COHORTS = ROOT / "manifests/cycle5/COHORT_ELIGIBILITY.csv"
FOLDER = ROOT / "manifests/cycle5/sorted"
SEARCHES = FOLDER / "addendum_searches.json"
NOTES = FOLDER / "addendum_notes.json"
INVENTORY = FOLDER / "addendum.sha256"
PAGE = ROOT / "docs/cycle5/SORTED_CONES_ADDENDUM.md"
HELD = ("GSE281959", "PRJNA1186154", "PRJNA1565336", "GSE355465")

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
EUROPE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
STORE = "https://pmc-oa-opendata.s3.amazonaws.com/{pmcid}.1/{pmcid}.1.txt"
SOURCES = {"gds": "GEO DataSets, NCBI E-utilities (esearch, db=gds)",
           "pmc": "PMC full text, NCBI E-utilities (esearch, db=pmc)",
           "epmc": "Europe PMC full text (REST search)"}

# The queries, fixed here. The first of each service is the query that the notes of the run record as blocked.
_RECORDED = "sorted cones retinitis pigmentosa transcriptome"
_MOUSE = '"Mus musculus"[Organism] AND gse[Entry Type]'
_SORTED = '(sorted OR FACS OR "flow cytometry" OR purified)'
_MODELS = '(rd1 OR rd10 OR "retinitis pigmentosa" OR "retinal degeneration" OR P23H)'
_SEQUENCED = '("RNA-seq" OR "RNA sequencing" OR microarray OR transcriptome OR transcriptomic)'
_SORTED_CONES = ('("sorted cones" OR "sorted cone photoreceptors" OR "FACS-sorted cones" OR "flow-sorted cones" OR '
                 '"purified cones" OR "purified cone photoreceptors" OR "isolated cones")')
_CONE_RNA = ('("cone transcriptome" OR "cone transcriptomes" OR "transcriptome of cones" OR "cones were sorted" OR '
             '"cones were isolated" OR "cones were purified" OR "cone photoreceptors were sorted" OR '
             '"cone photoreceptors were isolated" OR "FACS-purified cones" OR "FACS-isolated cones" OR '
             '"RNA-seq of cones" OR "isolated cone photoreceptors")')
_BY_PHRASE = f'{_SORTED_CONES} AND (rd1 OR rd10 OR "retinitis pigmentosa") AND {_SEQUENCED}'
_BY_RNA = f'{_CONE_RNA} AND (rd1 OR rd10 OR P23H OR "retinitis pigmentosa") AND (mouse OR mice)'
QUERIES = (
    {"label": "G1", "service": "gds", "limit": 500, "phrases": False, "query": _RECORDED},
    {"label": "G2", "service": "gds", "limit": 500, "phrases": False,
     "query": f"(cone OR cones) AND {_SORTED} AND {_MODELS} AND {_MOUSE}"},
    {"label": "G3", "service": "gds", "limit": 500, "phrases": False,
     "query": f'("cone photoreceptors" OR cones) AND (rd1 OR rd10 OR "retinitis pigmentosa") AND {_MOUSE}'},
    {"label": "G4", "service": "gds", "limit": 500, "phrases": False,
     "query": f'(cone OR cones) AND {_SORTED} AND (FVB OR "BALB/c") AND {_MOUSE}'},
    {"label": "P1", "service": "pmc", "limit": 1000, "phrases": False, "query": _RECORDED},
    {"label": "P2", "service": "pmc", "limit": 1000, "phrases": True, "query": _BY_PHRASE},
    {"label": "P3", "service": "pmc", "limit": 1000, "phrases": True, "query": _BY_RNA},
    {"label": "E1", "service": "epmc", "limit": 1000, "phrases": False, "query": _RECORDED},
    {"label": "E2", "service": "epmc", "limit": 1000, "phrases": True, "query": _BY_PHRASE},
    {"label": "E3", "service": "epmc", "limit": 1000, "phrases": True,
     "query": f'{_SORTED_CONES} AND (rd1 OR rd10) AND ("wild-type" OR "wild type") AND '
              '("RNA-seq" OR "RNA sequencing" OR microarray)'},
    {"label": "E4", "service": "epmc", "limit": 1000, "phrases": True, "query": _BY_RNA},
)

ADDRESS = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
SORTING = re.compile(r"\b(?:sort(?:ed|ing)?|FACS|flow[- ]cytometr\w*|purif\w+|isolat\w+|enrich\w+|laser[- ]captur\w+)\b",
                     re.IGNORECASE)
CONES = re.compile(r"\bcones?\b", re.IGNORECASE)
MODEL = re.compile(r"\b(?:rd ?1|rd ?10|P23H)\b|\bPde6b\w*|\bRho ?[-\u2212\u2013]/[-\u2212\u2013]|\bRho[- ]KO\b|retinitis pigmentosa|"
                   r"\bRP (?:mice|mouse|cones?|models?|retinas?)\b", re.IGNORECASE)
WILD = re.compile(r"\b(?:wild[- ]?type|WT)\b", re.IGNORECASE)


# What stays closed.

def closed(table=COHORTS):
    """Identifiers that stay closed: the series held for the owner and every row with a reserve mark."""
    with Path(table).open(encoding="utf-8") as handle:
        marked = {value for row in csv.DictReader(handle) if row["reserve"].strip()
                  for value in (row["id"], row["project"]) if value}
    return frozenset(marked) | frozenset(HELD)


def uid(accession):
    """The number GEO DataSets gives a series."""
    return "2" + accession[3:].zfill(8)


# What is kept of an answer.

def _clean(value, limit):
    text = " ".join(re.sub(r"<[^>]+>", "", html.unescape(str(value or ""))).split())
    return ADDRESS.sub("[address removed]", text)[:limit]


def series(one, shut):
    """The design fields of one GEO record, or its accession alone when it is closed."""
    accession = one.get("accession", "")
    if accession in shut or one.get("bioproject", "") in shut:
        return {"accession": accession, "closed": True}
    return {"accession": accession, "title": _clean(one.get("title"), 200), "summary": _clean(one.get("summary"), 400),
            "type": _clean(one.get("gdstype"), 80), "n_samples": one.get("n_samples"),
            "pubmed": [str(number) for number in one.get("pubmedids", [])], "date": _clean(one.get("pdat"), 10),
            "samples": [_clean(sample.get("title"), 80) for sample in one.get("samples", [])[:12]]}


def article(number, one):
    """The identifiers and the title of one PMC record."""
    ids = {entry.get("idtype"): entry.get("value") for entry in one.get("articleids", [])}
    return {"pmcid": "PMC" + str(number), "pmid": ids.get("pmid"), "doi": ids.get("doi"),
            "title": _clean(one.get("title"), 220), "journal": _clean(one.get("source"), 60),
            "year": str(one.get("pubdate", ""))[:4],
            "authors": ", ".join(_clean(author.get("name"), 40) for author in one.get("authors", [])[:3])}


def _hit(one):
    return {"pmcid": one.get("pmcid"), "pmid": one.get("pmid"), "doi": one.get("doi"), "title": _clean(one.get("title"), 220),
            "journal": _clean(one.get("journalTitle"), 60), "year": str(one.get("pubYear", ""))[:4],
            "authors": _clean(", ".join(str(one.get("authorString", "")).split(", ")[:3]), 120)}


_LIST_STARTS = re.compile(r"^\s*(?:(?i:references?|literature cited|bibliography)\s*:?\s*$|REFERENCES\b|Reference information:)",
                          re.MULTILINE)
_ENTRY_ENDS = re.compile(r"(?:\b\d+|\b10\.\d{4,9}/\S*[^\s.)]|\bPMC\d+)\s*$")


def body(text):
    """A text without its list of references: nothing after the last heading of one, and no line that ends as a citation."""
    found = None
    for found in _LIST_STARTS.finditer(text):
        pass
    kept = text[:found.start()] if found else text
    return "\n".join(line for line in kept.split("\n") if not _ENTRY_ENDS.search(line))


def evidence(text):
    """Sentences on sorted, purified or isolated cones. A model or wild type counts within one sentence of them."""
    sentences = [part for part in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", " ".join(text.split())) if part]
    found, ranked = {"cone": 0, "model": 0, "wild": 0}, []
    for index, sentence in enumerate(sentences):
        if not (SORTING.search(sentence) and CONES.search(sentence)):
            continue
        around = " ".join(sentences[max(0, index - 1):index + 2])
        model = bool(MODEL.search(around))
        wild = model and bool(WILD.search(around))
        found["cone"] += 1
        found["model"] += model
        found["wild"] += wild
        if model:
            ranked.append((not wild, index, sentence))
    return dict(found, quotes=[_clean(sentence, 300) for _, _, sentence in sorted(ranked)[:3]])


# The searches.

def _stamp(clock):
    now = clock()
    return now.strftime("%Y-%m-%d"), now.strftime("%H:%M UTC")


def _summaries(fetch, database, numbers):
    kept = {}
    for start in range(0, len(numbers), 150):
        part = numbers[start:start + 150]
        reply = fetch(EUTILS + "esummary.fcgi", {"db": database, "id": ",".join(part), "retmode": "json", "version": "2.0"})
        result = json.loads(reply).get("result", {})
        kept.update({number: result[number] for number in result.get("uids", [])})
    return kept


def search(fetch, shut, clock=None):
    """Ask every query of QUERIES. `fetch(url, data)` returns the bytes of an answer, or None for a missing text."""
    clock = clock or (lambda: datetime.now(timezone.utc))
    held = {uid(accession): accession for accession in shut if accession.startswith("GSE")}
    record = {"id": ID, "closed": sorted(shut), "searches": [], "series": {}, "articles": {}, "without_pmcid": [],
              "texts": {"closed": []}}
    numbers, found = {"gds": [], "pmc": []}, {}
    for one in QUERIES:
        date, hour = _stamp(clock)
        entry = {"label": one["label"], "service": one["service"], "source": SOURCES[one["service"]],
                 "query": one["query"], "date": date, "time": hour}
        if one["service"] == "epmc":
            url = EUROPE + "?" + urllib.parse.urlencode({"query": one["query"], "format": "json",
                                                          "pageSize": str(one["limit"]), "resultType": "lite"})
            reply = json.loads(fetch(url))
            hits = reply.get("resultList", {}).get("result", [])
            entry.update(matched=int(reply.get("hitCount", 0)), returned=len(hits))
            found[one["label"]] = hits
        else:
            fields = {"db": one["service"], "term": one["query"], "retmode": "json", "retmax": str(one["limit"])}
            if one["service"] == "pmc":
                fields["sort"] = "relevance"
            reply = json.loads(fetch(EUTILS + "esearch.fcgi", fields))["esearchresult"]
            ids = list(reply.get("idlist", []))
            entry.update(matched=int(reply.get("count", 0)), returned=len(ids), translation=reply.get("querytranslation", ""))
            if one["service"] == "gds":
                entry["closed_in_hits"] = [held[number] for number in ids if number in held]
            numbers[one["service"]] += [number for number in ids if number not in held and number not in numbers[one["service"]]]
            found[one["label"]] = ids
        record["searches"].append(entry)

    summaries = _summaries(fetch, "gds", numbers["gds"])
    named = {number: series(one, shut) for number, one in summaries.items()}
    papers = {number: article(number, one) for number, one in _summaries(fetch, "pmc", numbers["pmc"]).items()}
    articles, loose = {}, {}
    for entry in record["searches"]:
        hits = found[entry["label"]]
        if entry["service"] == "gds":
            entry["ids"] = [held.get(number) or named.get(number, {}).get("accession") or number for number in hits]
            for number in hits:
                one = {"accession": held[number], "closed": True} if number in held else named.get(number)
                if one:
                    record["series"][one["accession"]] = one
        elif entry["service"] == "pmc":
            entry["ids"] = ["PMC" + number for number in hits]
            for number in hits:
                one = papers.get(number) or article(number, {})
                articles.setdefault(one["pmcid"], dict(one, found_by=[]))["found_by"].append(entry["label"])
        else:
            entry["ids"] = []
            for raw in hits:
                one, name = _hit(raw), f"{raw.get('source')}:{raw.get('id')}"
                entry["ids"].append(one["pmcid"] or name)
                if one["pmcid"]:
                    kept = articles.setdefault(one["pmcid"], dict(one, found_by=[]))
                    kept.update({key: value for key, value in one.items() if value and not kept.get(key)})
                    kept["found_by"].append(entry["label"])
                else:
                    loose.setdefault(name, {"id": name, "pmid": one["pmid"], "title": one["title"], "year": one["year"],
                                            "found_by": []})["found_by"].append(entry["label"])
    for pmcid, one in sorted(articles.items()):
        if "PMID:" + str(one.get("pmid")) in shut:
            record["texts"]["closed"].append(pmcid)
        else:
            record["articles"][pmcid] = one
    record["without_pmcid"] = [dict(one, title="") if "PMID:" + str(one["pmid"]) in shut else one
                               for _, one in sorted(loose.items())]
    return record


def read(fetch, record, shut, workers=8):
    """Read the open text of every article. An open text with no model beside sorted cones is only listed, unless a
    query of phrases returned it. An article outside the store keeps its title, to be judged by."""
    phrased = {one["label"] for one in QUERIES if one["phrases"]}
    asked = sorted(pmcid for pmcid, one in record["articles"].items() if "PMID:" + str(one.get("pmid")) not in shut)

    def one(pmcid):
        raw = fetch(STORE.format(pmcid=pmcid))
        return pmcid, None if raw is None else evidence(body(raw.decode("utf-8", errors="replace")))

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = dict(pool.map(one, asked))
    kept, texts = {}, record["texts"]
    texts.update(asked=len(asked), open=0, with_a_cone_sentence=0, with_a_model_sentence=0, with_wild_type_beside=0,
                 not_open=[], open_without_a_model_sentence=[])
    for pmcid in asked:
        entry, found = record["articles"][pmcid], results[pmcid]
        if found is None:
            entry["text"] = "not open"
            texts["not_open"].append(pmcid)
        else:
            entry.update(found, text="open")
            texts["open"] += 1
            texts["with_a_cone_sentence"] += found["cone"] > 0
            texts["with_a_model_sentence"] += found["model"] > 0
            texts["with_wild_type_beside"] += found["wild"] > 0
        if found is None or found["model"] or phrased & set(entry["found_by"]):
            kept[pmcid] = entry
        elif found:
            texts["open_without_a_model_sentence"].append(pmcid)
    record["articles"] = kept
    return record


# The page.

def markdown(notes, record):
    """The reading copy. Counts come from the record, and notes that differ from it are refused."""
    sorted_cones.checked(notes)
    stored = {(one["source"], one["query"]): (one["matched"], one["returned"]) for one in record["searches"]}
    written = {(one["source"], one["query"]): (one.get("matched"), one.get("returned"))
               for one in notes["novelty"]["searches"] if one["status"] == "run"}
    if stored != written:
        raise ValueError("the searches of the notes are not the searches of the record, with their counts")
    texts = record["texts"]
    out = [f"# The searches that were refused at first (`{ID}`)", "",
           "**Grade.** Exploratory F2, like the study this belongs to ([`SORTED_CONES.md`](SORTED_CONES.md), labelled "
           "'strain-confounded F2'). It reads public catalogues and open texts written by others. It reads no count and "
           "changes no number, no verdict and no gate: G4, G6 and D02 stay blocked and D03 stays F2.", "",
           "**Why it exists.** The notes of the run record three searches as blocked, because the network policy of the "
           "session refused two hosts. The owner allowed the hosts later the same day and the searches were run. The page "
           "of the run is not edited. This page stands beside it.", "",
           "## What was read", "",
           f"- GEO DataSets: {len(record['series'])} records returned by four queries. Title, summary and sample titles "
           "of each were read, except for closed series, which are listed by accession only.",
           f"- PMC and Europe PMC: {texts['asked'] + len(texts['closed'])} articles with a PMC identifier returned by seven "
           f"queries. The open text of {texts['open']} was read by pattern from the PMC open-access store, up to its list of "
           f"references. {len(texts['not_open'])} are not in that store, and {len(texts['closed'])} carry a reserve mark and "
           "were not read.",
           f"- {texts['with_a_cone_sentence']} open texts have a sentence on sorted, purified or isolated cones. In "
           f"{texts['with_a_model_sentence']} of them a model of retinitis pigmentosa is named in that sentence or in the "
           f"one before or after, and in {texts['with_wild_type_beside']} wild type is named there too. Those are the rows "
           "below. A row is a text to read, not a finding.",
           f"- {len(record['without_pmcid'])} records of Europe PMC have no PMC identifier. Their titles were read.", "",
           "| Article | PMID | Year | Found by | Sentences on sorted cones | With a model | With wild type | Title |",
           "|---|---|---|---|---|---|---|---|"]
    rows = sorted((one for one in record["articles"].values() if one.get("model")),
                  key=lambda one: (-one["wild"], -one["model"], one["pmcid"]))
    out += [f"| {one['pmcid']} | {one.get('pmid') or 'none'} | {one['year']} | {', '.join(one['found_by'])} | {one['cone']} | "
            f"{one['model']} | {one['wild']} | {one['title'].replace('|', '/')} |" for one in rows]
    out += [""] + sorted_cones._after(notes)
    out += ["## Records", "",
            f"- [`addendum_searches.json`](../../manifests/cycle5/sorted/addendum_searches.json): every query with its date, "
            "its counts and the records returned, and the sentences kept from the open texts.",
            "- [`addendum_notes.json`](../../manifests/cycle5/sorted/addendum_notes.json): the notes printed above.",
            "- [`addendum.sha256`](../../manifests/cycle5/sorted/addendum.sha256): the hashes of these files, of this page, "
            "of the module and of its tests.",
            "- `python3 -m retina_cycle5.addendum_search run` asks the services again and rewrites the record. The services "
            "change, so a later run can return other counts.", ""]
    return "\n".join(out)


# The network and the command line.

def online(pause=0.34):
    """A fetch through the proxy of the environment. None stands for a text that is not in the store."""
    context = ssl.create_default_context()
    bundle = os.environ.get("SSL_CERT_FILE", "")
    if bundle and os.path.exists(bundle):
        context.load_verify_locations(bundle)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler(), urllib.request.HTTPSHandler(context=context))
    opener.addheaders = [("User-Agent", "literature-check/1.0")]

    def fetch(url, data=None):
        sent = urllib.parse.urlencode(data).encode() if data else None
        for attempt in range(4):
            try:
                with opener.open(url, sent, timeout=90) as reply:
                    raw = reply.read()
                if url.startswith(EUTILS):
                    time.sleep(pause)
                return raw
            except urllib.error.HTTPError as error:
                if error.code == 404:
                    return None
                if attempt == 3:
                    raise
            except OSError:
                if attempt == 3:
                    raise
            time.sleep(2 * (attempt + 1))
        return None

    return fetch


def main(arguments):
    if arguments == ["run"]:
        shut, fetch = closed(), online()
        record = read(fetch, search(fetch, shut), shut)
        SEARCHES.write_text(json.dumps(record, indent=1, ensure_ascii=True) + "\n", encoding="utf-8")
        for one in record["searches"]:
            print(one["label"], "matched", one["matched"], "returned", one["returned"])
        print({key: value if isinstance(value, int) else len(value) for key, value in record["texts"].items()})
        return 0
    if arguments == ["page"]:
        record = json.loads(SEARCHES.read_text(encoding="utf-8"))
        PAGE.write_text(markdown(json.loads(NOTES.read_text(encoding="utf-8")), record), encoding="utf-8")
        print("page written")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
