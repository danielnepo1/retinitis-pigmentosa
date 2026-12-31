"""Acquisition of public design metadata. Deterministic scripts, no model in the loop.

This step runs outside ``verify``. The archive table is Parquet and needs ``pyarrow``, which
the reference environment does not pin, so it is used from a separate tools environment.
What it writes under ``manifests/cycle5`` holds design fields and identifiers only. The
tested screen in ``cohorts`` then reads those files with the standard library.

    python -m retina_cycle5.acquire sra  WORK_DIRECTORY
    python -m retina_cycle5.acquire geo  WORK_DIRECTORY [extra GSE ...]

``WORK_DIRECTORY`` must be outside the repository. Downloads are deleted after reading.
"""

import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

from . import DATA, ROOT, cohorts

BUCKET = "https://sra-pub-metadata-us-east-1.s3.amazonaws.com"
PREFIX = "sra/metadata/"
GEO = "https://ftp.ncbi.nlm.nih.gov/geo/series/{stem}nnn/{gse}/soft/{gse}_family.soft.gz"
ORGANISM = r"^Mus( musculus.*)?$"
TISSUE = r"retin|photoreceptor|(^|[^a-z])eye"
COLUMNS = ["acc", "organism", "librarysource", "platform", "instrument", "bioproject", "sra_study", "biosample",
           "sample_name", "library_name", "experiment", "releasedate", "datastore_filetype", "jattr"]


def _fetch(url, target=None):
    command = ["curl", "-sS", "--fail", "--retry", "3", "--max-time", "1200", url]
    if target is None:
        return subprocess.run(command, check=True, capture_output=True).stdout
    subprocess.run(command + ["-o", str(target)], check=True)
    return target


def _outside(work):
    work = Path(work).resolve()
    if work == ROOT or ROOT in work.parents:
        raise SystemExit("the work directory must be outside the repository")
    work.mkdir(parents=True, exist_ok=True)
    return work


def snapshot():
    root = ET.fromstring(_fetch(f"{BUCKET}/?list-type=2&prefix={PREFIX}"))
    space = {"s": root.tag.split("}")[0].strip("{")}
    parts = [dict(key=c.find("s:Key", space).text, size=int(c.find("s:Size", space).text),
                  etag=c.find("s:ETag", space).text.strip('"'), modified=c.find("s:LastModified", space).text)
             for c in root.findall("s:Contents", space)]
    if root.find("s:IsTruncated", space).text != "false":
        raise SystemExit("the listing is truncated")
    return [p for p in parts if p["size"]]


def watched():
    """Projects the repository already holds. They measure what the scan would have found."""
    register = json.loads((ROOT / "manifests/discovery/cycle3/cohorts.json").read_text(encoding="utf-8"))
    return sorted({c["project"] for c in register["candidates"]})


def scan_part(path, watch):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    table = pq.read_table(path, columns=COLUMNS)
    rows = table.num_rows
    known = table.filter(pc.is_in(table["bioproject"], value_set=pa.array(watch))).to_pylist()
    table = table.filter(pc.match_substring_regex(pc.fill_null(table["organism"], ""), ORGANISM))
    mask = None
    for name in ("jattr", "library_name", "sample_name"):
        hit = pc.match_substring_regex(pc.utf8_lower(pc.fill_null(table[name], "")), TISSUE)
        mask = hit if mask is None else pc.or_(mask, hit)
    records = [cohorts.design_row(r) for r in table.filter(mask).to_pylist()]
    known = [dict(cohorts.design_row(r), organism=r["organism"]) for r in known]
    return rows, table.num_rows, [r for r in records if cohorts.is_retina(r)], known


def _recall(watch, known, found):
    """For each project already held: what the archive shows and whether the filter kept it."""
    out = {}
    for project in watch:
        rows = [r for r in known if r["project"] == project]
        summary = cohorts.aggregate(rows).get(project, {})
        out[project] = dict(
            runs_in_archive=len(rows), organisms=sorted({r["organism"] for r in rows}),
            runs_kept_by_the_retina_filter=found.get(project, {}).get("runs", 0),
            declared_sources=summary.get("sources", {}), single_cell=summary.get("single_cell", False),
            degeneration_label=bool(set(summary.get("models", [])) - {"WT"}),
            models=summary.get("models", []), arms=summary.get("arms", {}),
            arms_treated=summary.get("arms_treated", {}), design_keys=sorted(summary.get("attributes", {})),
            other_keys=summary.get("dropped_keys", []))
    return out


def sra(work):
    work, parts, watch = _outside(work), snapshot(), watched()
    records, known, rows, mouse = [], [], 0, 0
    for i, part in enumerate(parts, 1):
        local = _fetch(f"{BUCKET}/{part['key']}", work / "part.parquet")
        n, m, found, seen = scan_part(local, watch)
        local.unlink()
        rows, mouse = rows + n, mouse + m
        records += found
        known += seen
        print(f"{i}/{len(parts)} rows={n} mouse={m} retina={len(found)} held={len(seen)}", flush=True)
    projects = cohorts.aggregate(records)
    single = {k: v for k, v in projects.items() if v["single_cell"]}
    labelled = {k: v for k, v in projects.items() if set(v["models"]) - {"WT"}}
    out = dict(
        id="C5-SRA-SCAN/1",
        source=dict(bucket=BUCKET, prefix=PREFIX, objects=parts),
        filter=f"organism matches {ORGANISM!r} and the run attributes, library name or sample name match {TISSUE!r}. "
               "Only the design keys of retina_cycle5.cohorts.DESIGN_KEYS are kept. A project is stored "
               "when a degeneration model label is read in those fields, whatever its declared assay.",
        totals=dict(rows=rows, mouse_rows=mouse, retina_runs=len(records), retina_projects=len(projects),
                    single_cell_projects=len(single), projects_with_a_degeneration_label=len(labelled),
                    single_cell_with_a_degeneration_label=len(set(single) & set(labelled))),
        projects=labelled,
        held=_recall(watch, known, projects),
        single_cell_without_a_degeneration_label=sorted(
            [k, v["biosamples"], v["release"][-1] if v["release"] else ""] for k, v in single.items()
            if k not in labelled))
    (DATA / "sra_design_scan.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out["totals"]))


def series_named(*paths):
    """Every GEO series named in the given register files, in order of first appearance."""
    found = []
    for path in paths:
        for gse in re.findall(r"GSE\d+", Path(path).read_text(encoding="utf-8")):
            if gse not in found:
                found.append(gse)
    return found


def geo(work, extra=()):
    work, out = _outside(work), {}
    named = series_named(ROOT / "manifests/discovery/cycle3/cohorts.json",
                         ROOT / "manifests/discovery/cycle4/g6_protocol.json", DATA / "m1_register.json")
    for gse in dict.fromkeys(list(named) + list(extra)):
        try:
            raw = _fetch(GEO.format(stem=gse[:-3], gse=gse))
        except subprocess.CalledProcessError as error:
            out[gse] = dict(error=f"curl exit {error.returncode}")
            continue
        text = gzip.decompress(raw).decode("utf-8", "replace")
        out[gse] = dict(cohorts.series_aliases(text), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw),
                        design=_design_summary(cohorts.series_design(text)))
        print(gse, out[gse]["bioprojects"], out[gse]["samples"], flush=True)
    (DATA / "geo_aliases.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def _design_summary(samples):
    """Distinct design values of a series, without sample identifiers."""
    values = {}
    for sample in samples.values():
        for key, items in sample["attributes"].items():
            values.setdefault(key, [])
            values[key] += [v for v in items if v not in values[key]]
    organisms = sorted({s.get("organism", "") for s in samples.values()} - {""})
    sources = sorted({s.get("library_source", "") for s in samples.values()} - {""})
    return dict(samples=len(samples), organisms=organisms, library_sources=sources,
                attributes={k: v[:12] for k, v in sorted(values.items())})


if __name__ == "__main__":
    {"sra": sra, "geo": lambda work, *extra: geo(work, extra)}[sys.argv[1]](*sys.argv[2:])
