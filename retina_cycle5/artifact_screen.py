"""Screen of public bulk expression data of the mouse retina in models of retinitis pigmentosa.

Step 1 of C5-ARTIFACT/1. Two public sources are read, both on the NCBI file server: the BioProject
catalogue, which lists every GEO series with its organism and description, and the header of each GEO
series matrix. The table of values under a header is not read: decompression goes block by block and
stops at the line that opens the table.

Rules settle what design fields can settle. Every other series goes to a review whose decision and
reason are written beside it. A series is opened by nobody here: the screen ends before any value.
"""

from codecs import getincrementaldecoder
from collections import defaultdict
from html import unescape
import csv
import json
import re
import zlib

from . import DATA
from .cohorts import GENETIC_RP, _SINGLE, models, normal_key

ID = "C5-ARTIFACT-SCREEN/1"
SCREEN = DATA / "artifact/screen.json"
TABLE = DATA / "artifact/SCREEN.csv"
MOUSE = "10090"
MARKER = "!series_matrix_table_begin"
EXPRESSION = ("Expression profiling by array", "Expression profiling by high throughput sequencing")
RETINA = re.compile(r"retin|photoreceptor", re.I)
NAMED = re.compile(r"retinitis pigmentosa", re.I)
DISEASE = re.compile(r"retinitis pigmentosa|retinal degeneration|photoreceptor degeneration|retinal dystroph", re.I)
MINIMUM = 3
STATUSES = ("ELIGIBLE", "EXCLUDED", "BLOCKED")
REASONS = {
    "NOT_IN_GEO": "The project has no GEO series, so no processed table on the allowed host. Raw reads are out of scope.",
    "SERIES_NOT_FOUND": "The series folder holds no series matrix on the file server.",
    "NOT_EXPRESSION": "The series is not expression profiling by array or by sequencing.",
    "NOT_MOUSE": "No sample is from the mouse.",
    "SINGLE_CELL": "Single-cell or single-nucleus libraries. Not bulk, and left unopened for the cone gates.",
    "FEWER_THAN_3_PER_GROUP": "No model group and control group of 3 or more samples each at one age.",
    "NO_RP_MODEL_ARM": "No listed genetic model of retinitis pigmentosa in the design fields, and the record does not name the disease.",
    "NOT_WHOLE_RETINA": "Sorted or enriched cells, a retinal layer, pigment epithelium, whole eye, culture or organoid.",
    "NO_CONTROL_AT_SAME_AGE": "No non-degenerating control group at the age of the model group.",
    "CONTROL_AGE_NOT_STATED": "Neither the record nor the publication read states the age of the control group.",
    "TREATED_ONLY": "The model group or the control group exists only under an active treatment. "
                    "A vehicle or sham group counts as untreated and the vehicle is written as a limit.",
    "PLATFORM_NOT_GENOME_WIDE": "The array carries a focused gene panel without the cone genes.",
    "HELD_FOR_OWNER": "The series meets the criteria, but an earlier cycle of this repository kept its outcomes "
                      "closed for a separate study. Releasing it is the owner's decision.",
    "NOT_MRNA": "Small RNA, non-coding RNA or another molecule than messenger RNA.",
    "NO_PROCESSED_TABLE": "The series offers raw files only.",
    "UNIT_NOT_AN_ANIMAL": "The samples of a group are repeats of one pool or one animal.",
    "STAGE_NOT_DOCUMENTED": "No admissible source reports lower cone transcripts for this model at this age.",
    "MODEL_IS_NOT_RP": "The degeneration model is not a genetic model of retinitis pigmentosa.",
    "RESERVED": "The cohort carries a reserve mark of the Cycle 5 eligibility table.",
    "BLOCKED_HOST": "The archive host is outside the network policy of this session.",
}


def _first(pattern, text):
    found = re.search(pattern, text, re.S)
    return re.sub(r"\s+", " ", unescape(found.group(1))).strip() if found else ""


def package(block):
    """Design fields of one BioProject package, or None when the project is not a mouse project."""
    if MOUSE not in re.findall(r'<Organism[^>]*taxID="(\d+)"', block):
        return None
    described = _first(r"<ProjectDescr>(.*?)</ProjectDescr>", block) and re.search(
        r"<ProjectDescr>(.*?)</ProjectDescr>", block, re.S).group(1)
    series = re.search(r'<dbXREF db="GEO">\s*<ID>\s*(GSE\d+)', block) or \
        re.search(r'<CenterID center="GEO">\s*(GSE\d+)', block)
    return dict(
        project=_first(r'<ArchiveID[^>]*accession="(PRJ[A-Z]{2}\d+)"', block),
        series=series.group(1) if series else "",
        method=_first(r'<Method[^>]*method_type="(\w+)"', block),
        data=sorted(set(re.findall(r"<DataType>(.*?)</DataType>", block))),
        release=_first(r"<ProjectReleaseDate>(\d{4}-\d{2}-\d{2})", block)
        or _first(r'<Submission[^>]*\bsubmitted="(\d{4}-\d{2}-\d{2})"', block),
        pubmed=sorted(set(re.findall(r'<Publication[^>]*\bid="(\d+)"', block))),
        text=" ".join(filter(None, (_first(rf"<{tag}>(.*?)</{tag}>", described or "")
                                    for tag in ("Name", "Title", "Description")))))


def wanted(record):
    """A project of the retina that names a genetic model or the disease."""
    text = record["text"]
    return bool(RETINA.search(text) and (models(text) & GENETIC_RP or DISEASE.search(text)))


def lines(data, step=4096):
    """Complete text lines of a gzip file that may be cut short, decompressed one block at a time."""
    unzip, decode, rest = zlib.decompressobj(31), getincrementaldecoder("utf-8")("replace"), ""
    for start in range(0, len(data), step):
        *whole, rest = (rest + decode.decode(unzip.decompress(data[start:start + step]))).split("\n")
        yield from whole


def _cells(line):
    key, *cells = line.rstrip("\r\n").split("\t")
    return key, [cell.strip().strip('"').strip() for cell in cells]


def header(rows):
    """Series fields and per-sample design fields of a GEO series matrix. Nothing after the table marker."""
    series, columns, table = defaultdict(list), [], False
    for line in rows:
        if line.startswith(MARKER):
            table = True
            break
        key, cells = _cells(line)
        if key.startswith("!Series_"):
            series[key[8:]] += cells
        elif key.startswith("!Sample_"):
            columns.append((key[8:], cells))
    width = max((len(cells) for _, cells in columns), default=0)
    samples = [dict(gsm="", title="", source="", organism="", characteristics=defaultdict(list),
                    fields=defaultdict(list)) for _ in range(width)]
    names = dict(geo_accession="gsm", title="title", source_name_ch1="source", organism_ch1="organism")
    for field, cells in columns:
        for sample, cell in zip(samples, cells):
            if field.startswith("characteristics"):
                key, colon, value = cell.partition(":")
                if colon and value.strip():
                    sample["characteristics"][normal_key(key)].append(value.strip())
                elif cell:
                    sample["characteristics"]["unlabelled"].append(cell)
            elif field in names:
                sample[names[field]] = cell
            elif cell:
                sample["fields"][field].append(cell)
    for sample in samples:
        sample["characteristics"], sample["fields"] = dict(sample["characteristics"]), dict(sample["fields"])
    return dict(series=dict(series), samples=samples, table=table,
                projects=sorted(set(re.findall(r"PRJ[A-Z]{2}\d+", " ".join(series.get("relation", []))))))


def design_text(sample):
    """The fields of a sample that state what it is: title, source and characteristics."""
    return " | ".join([sample["title"], sample["source"],
                       *(f"{k}: {v}" for k, values in sorted(sample["characteristics"].items()) for v in values)])


def _library(sample):
    return " | ".join(v for key in ("library_source", "library_strategy", "molecule_ch1")
                      for v in sample["fields"].get(key, []))


def first_pass(parsed):
    """The exclusion that design fields alone settle, as a list of one reason. Empty: the series goes to review."""
    series, samples = parsed["series"], parsed["samples"]
    if not set(series.get("type", [])) & set(EXPRESSION):
        return ["NOT_EXPRESSION"]
    mouse = [s for s in samples if s["organism"] == "Mus musculus"]
    if not mouse:
        return ["NOT_MOUSE"]
    stated = " | ".join(series.get("title", []) + series.get("overall_design", []))
    if _SINGLE.search(stated) or any(_SINGLE.search(design_text(s) + " | " + _library(s)) for s in mouse):
        return ["SINGLE_CELL"]
    whole = " | ".join([stated, *series.get("summary", [])])
    retina = [s for s in mouse if RETINA.search(design_text(s))]
    if not retina and RETINA.search(whole):
        retina = mouse  # The tissue is stated once for the series, not per sample.
    if len(retina) < 2 * MINIMUM:
        return ["FEWER_THAN_3_PER_GROUP"]
    named = " | ".join([whole, *map(design_text, retina)])
    if not (models(named) & GENETIC_RP or NAMED.search(named)):
        return ["NO_RP_MODEL_ARM"]
    return []


def problems(screen):
    """Every way in which a screen manifest breaks its own rules."""
    out, seen, reserved = [], set(), set(screen.get("reserved", []))
    for row in screen["rows"]:
        name = row["id"]
        if name in seen:
            out.append(f"{name}: listed twice")
        seen.add(name)
        if row["status"] not in STATUSES:
            out.append(f"{name}: unknown status {row['status']}")
        out += [f"{name}: unknown reason {r}" for r in row["reasons"] if r not in REASONS]
        if {name, row.get("project")} & reserved and (row["status"] != "EXCLUDED" or "RESERVED" not in row["reasons"]):
            out.append(f"{name}: reserved cohort is not excluded as RESERVED")
        held = "HELD_FOR_OWNER" in row["reasons"]
        if held and row["status"] != "BLOCKED":
            out.append(f"{name}: held for the owner but not BLOCKED")
        if row["status"] != "ELIGIBLE" and not row["reasons"]:
            out.append(f"{name}: excluded without a reason")
        if row["status"] != "ELIGIBLE" and not held:
            continue
        if row["status"] == "ELIGIBLE" and row["reasons"]:
            out.append(f"{name}: eligible with a reason for exclusion")
        table = row.get("table") or {}
        if not (table.get("url") and table.get("bytes") and re.fullmatch(r"[0-9a-f]{64}", table.get("sha256") or "")):
            out.append(f"{name}: table is not pinned")
        if not row.get("contrasts"):
            out.append(f"{name}: eligible without a contrast")
        for contrast in row.get("contrasts", []):
            label = f"{name}: {contrast['name']}"
            if min(len(contrast["case"]), len(contrast["control"])) < MINIMUM:
                out.append(f"{label} has a group below {MINIMUM}")
            if set(contrast["case"]) & set(contrast["control"]) or \
                    len(set(contrast["case"] + contrast["control"])) < len(contrast["case"] + contrast["control"]):
                out.append(f"{label} repeats a sample")
            if not (contrast.get("stage", {}).get("source") and contrast["stage"].get("tier")):
                out.append(f"{label} has no stage source")
    return out


COLUMNS = ("id", "project", "status", "reasons", "decided_by", "assay", "samples", "models", "note")


def write_table(screen, path):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in screen["rows"]:
            writer.writerow({**{c: row.get(c, "") for c in COLUMNS}, "reasons": ";".join(row["reasons"]),
                             "models": ";".join(row.get("models", []))})


def dump(screen, path):
    path.write_text(json.dumps(screen, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
