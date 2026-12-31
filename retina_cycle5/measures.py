"""Published cone measures, read from open-access text.

A row is a statement made by the authors of a paper, with the place where it stands. Nothing
here is reanalysed and a quote is not a result of this repository. An absence row says that the
listed patterns do not occur in the text: a measure worded otherwise would be missed.
"""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

from . import DATA, DOCS

ID = "C5-MEASURES/3"
RECORD = DATA / "measures/measures.json"
TABLE = DATA / "measures/CONE_MEASURES.csv"
PAGE = DOCS / "CONE_MEASURES.md"
AXES = ("RNA", "STRUCTURE", "SOMA_COUNT", "FUNCTION", "DESIGN")
GAP_STATUSES = ("MISSING_BRIDGE", "NOT_MEASURED", "NOT_REPLICATED", "CONFLICT", "BLOCKED")
SOURCE_FIELDS = ("pmid", "pmcid", "doi", "citation", "license", "text_url", "text_sha256")
ROW_FIELDS = ("id", "source", "axis", "target", "model", "stage", "measure", "method", "direction",
              "n", "unit", "linkage", "gap")
COLUMNS = ("id", "pmid", "pmcid", "doi", "citation", "model", "stage", "axis", "target", "measure",
           "method", "direction", "n", "unit", "linkage", "figure", "line", "quote",
           "absent_patterns", "gap")
WORDS_MAX = 60
LINES_MAX = 15
SECTION = "What the community still does not have aggregated"


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _plain(text):
    return " ".join(text.split())


def _filled(value):
    return bool(str(value if value is not None else "").strip())


def load(path=RECORD):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_texts(directory, record):
    """The texts stored as `<directory>/<PMCID>/<PMCID>.txt`, decoded without touching line ends."""
    found = {}
    for name in record["sources"]:
        path = Path(directory) / name / f"{name}.txt"
        if path.is_file():
            found[name] = path.read_bytes().decode("utf-8")
    return found


def problems(record):
    """Every reason why a row could not be cited or checked."""
    out = []
    sources = record.get("sources", {})
    for name, source in sources.items():
        out += [f"source {name}: no {field}" for field in SOURCE_FIELDS if not _filled(source.get(field))]
        if source.get("pmcid") != name:
            out.append(f"source {name}: pmcid differs from its key")
    seen = set()
    for row in record.get("rows", []):
        tag = f"row {row.get('id')}"
        if row.get("id") in seen:
            out.append(f"{tag}: repeated id")
        seen.add(row.get("id"))
        out += [f"{tag}: no {field}" for field in ROW_FIELDS if not _filled(row.get(field))]
        if row.get("source") not in sources:
            out.append(f"{tag}: unknown source")
        if row.get("axis") not in AXES:
            out.append(f"{tag}: unknown axis")
        if not _filled(row.get("figure")):
            out.append(f"{tag}: no locator, the figure or section is missing")
        quote, absent = row.get("quote"), row.get("absent") or {}
        if quote:
            if not isinstance(row.get("line"), int) or row["line"] < 1:
                out.append(f"{tag}: no locator, the line is missing")
            if len(quote.split()) > WORDS_MAX:
                out.append(f"{tag}: quote over {WORDS_MAX} words")
        elif not absent.get("patterns"):
            out.append(f"{tag}: no evidence, neither a quote nor absent patterns")
    for gap in record.get("gaps", []):
        tag = f"gap {gap.get('id')}"
        if gap.get("status") not in GAP_STATUSES:
            out.append(f"{tag}: unknown status")
        if not _filled(gap.get("statement")):
            out.append(f"{tag}: no statement")
        out += [f"{tag}: rests on an unknown row {name}" for name in gap.get("rests_on", []) if name not in seen]
    for item in record.get("blocked", []):
        out += [f"blocked entry: no {field}" for field in ("pmid", "status", "why", "evidence")
                if not _filled(item.get(field))]
    if "supersedes" in record:
        out += [f"supersedes: no {field}" for field in ("id", "commit", "change")
                if not _filled(record["supersedes"].get(field))]
    return out


def verify(record, texts):
    """Every quote on its line and every absence, against the source texts."""
    out, lines = [], {}
    for name, source in record["sources"].items():
        if name not in texts:
            out.append(f"{name}: text not supplied")
            continue
        if digest(texts[name]) != source["text_sha256"]:
            out.append(f"{name}: sha256 of the text differs from the record")
        lines[name] = texts[name].split("\n")
    for row in record["rows"]:
        body = lines.get(row["source"])
        if body is None:
            continue
        if row.get("quote"):
            line = row.get("line")
            inside = isinstance(line, int) and 1 <= line <= len(body)
            if not inside or _plain(row["quote"]) not in _plain(body[line - 1]):
                out.append(f"{row['id']}: quote not found on line {line}")
            continue
        skip = set(row["absent"].get("except_lines", []))
        for pattern in row["absent"]["patterns"]:
            hits = [n for n, text in enumerate(body, 1) if n not in skip and re.search(pattern, text)]
            if hits:
                out.append(f"{row['id']}: pattern {pattern!r} occurs on lines {hits[:5]}")
    return out


def _flat(record):
    for row in record["rows"]:
        source = record["sources"][row["source"]]
        yield dict(
            {key: row.get(key, "") for key in COLUMNS},
            pmid=source["pmid"], pmcid=source["pmcid"], doi=source["doi"], citation=source["citation"],
            line="" if row.get("line") is None else row["line"], quote=row.get("quote", ""),
            absent_patterns=" | ".join((row.get("absent") or {}).get("patterns", [])),
        )


def csv_text(record):
    """One line per row, with the fields needed to cite it."""
    out = io.StringIO()
    writer = csv.DictWriter(out, COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(_flat(record))
    return out.getvalue()


def section(page, title):
    """The non-empty lines of one second-level section of a page."""
    lines, inside = [], False
    for line in page.split("\n"):
        if line.startswith("## "):
            inside = line[3:].strip() == title
        elif inside and line.strip():
            lines.append(line)
    return lines


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def markdown(record):
    """The short page: the rows, what is still missing, what was blocked, and the sources."""
    missing = ["No source read here supplies the following. Row ids point to the lines that show it."]
    for gap in record.get("gaps", []):
        rows = f" ({', '.join(gap['rests_on'])})" if gap.get("rests_on") else ""
        missing.append(f"- **{gap['id']} · {gap['status']}.** {gap['statement']}{rows}")
    if record.get("missing_table"):
        missing.append(record["missing_table"])
    if len(missing) > LINES_MAX:
        raise ValueError(f"the section on what is missing has {len(missing)} lines, over {LINES_MAX}")
    older = record.get("supersedes")
    changed = [f"Supersedes `{older['id']}` of commit `{older['commit']}`. {older['change']}", ""] if older else []
    out = [
        "# Published cone measures by axis", "",
        f"`{record['id']}`. Statements of the authors of open-access papers, read and not reanalysed.",
        "A row is not a result of this repository and changes no evidence grade here. An absence row",
        "says only that the listed patterns do not occur in the text.", "",
        *changed,
        "To cite a row, give its PMID, its PMCID, the figure or section and the line of the PMC text.",
        "The quotes and the search patterns are in `manifests/cycle5/measures/CONE_MEASURES.csv`.",
        record.get("locator", ""), "",
        "## Rows", "",
        "| Row | Axis | Model, stage, target | Measure and direction as stated | n as stated | Where | Explicit gap |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in _flat(record):
        where = f"{row['pmcid']}, {row['figure']}" + (f", line {row['line']}" if row["line"] != "" else "")
        out.append("| " + " | ".join(_cell(x) for x in (
            row["id"], row["axis"], f"{row['model']}; {row['stage']}; {row['target']}",
            f"{row['measure']}: {row['direction']}", f"{row['n']} ({row['unit']})", where, row["gap"])) + " |")
    out += ["", f"## {SECTION}", ""] + missing
    out += ["", "## Blocked", ""]
    out += [f"- **PMID {item['pmid']}** ({item.get('pmcid', 'no PMCID')}) · {item['status']}. {item['why']} "
            f"Evidence: {item['evidence']}" for item in record.get("blocked", [])] or ["- None."]
    out += ["", "## Not extracted in this pass", ""]
    out += [f"- {item}" for item in record.get("not_extracted", [])] or ["- Nothing recorded."]
    out += ["", "## Sources", "", "| PMCID | PMID | DOI | Citation | Licence | sha256 of the PMC text |",
            "|---|---|---|---|---|---|"]
    out += [f"| {s['pmcid']} | {s['pmid']} | {s['doi']} | {_cell(s['citation'])} | {s['license']} | `{s['text_sha256']}` |"
            for s in record["sources"].values()]
    out += ["", "## How to check", "",
            "`python3 -m unittest tests/cycle5/test_measures.py` fails when a row lacks its PMID, its PMCID,",
            "its locator or its explicit gap. With `RETINA_C5_TEXTS` set to a directory that holds the PMC",
            "texts as `<PMCID>/<PMCID>.txt`, it also checks every quote on its line and every absence.", ""]
    return "\n".join(out)
