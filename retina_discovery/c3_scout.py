"""Verify the closed Cycle 3 metadata screen. No downloads or expression matrices."""

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

from retina_matrix.validation import check
from . import DATA, ROOT, read

_INDEX = DATA / "cycle3/cohort_sources.csv"
_FIELDS = """id project url pmids species genotype age region modality unit n_confirmed
pools animal_region controls exposure overlap license files cost runs biosamples
archive_bytes decision reason sources""".split()


def verify(record):
    """Validate this metadata edition only. It cannot release a test or accept new rows."""
    check(record["id"] == "C3-COHORTS" and record["version"] == 1
          and record["clinical_n"] == 0 and record["eligible"] is False
          and record["reserved"] == [], "Invalid screen or unauthorized reservation")
    check(hashlib.sha256(_INDEX.read_bytes()).hexdigest() == record["source_index_sha256"],
          "Metadata source index changed")
    with _INDEX.open(encoding="utf-8") as f:
        index = {r["id"]: r for r in csv.DictReader(f)}
    rows = record["candidates"]
    check(len(rows) == len({r["id"] for r in rows}) == len({r["project"] for r in rows}) == 16,
          "Duplicate or missing cohort")
    for r in rows:
        check(set(r) == set(_FIELDS) and all(r[k] for k in _FIELDS if k != "pmids"),
              "Incomplete review")
        check(r["decision"] in {"DEVELOPMENT_ONLY", "EXPLORATORY_REFERENCE",
                               "BLOCKED_BY_DATA", "EXCLUDED"}, "No registered test in this screen")
        check(r["id"] in r["sources"] and r["project"] + ".runs" in r["sources"]
              and all(index.get(k, {}).get("http") == "200" for k in r["sources"]),
              "Missing primary metadata")
    return index


def _table(path):
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def _spatial(folder):
    # Inspect only Table S5 in the authenticated archive. Never infer a missing mapping.
    with ZipFile(folder / "spatial-mdpi.zip") as z:
        sheet = z.read("Supplementary Table S5.xlsx")
    with ZipFile(io.BytesIO(sheet)) as z:
        strings = ["".join(e.itertext()) for e in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]
        root = ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml"))
    items = root.findall(".//{*}row")[2:-1]  # two header lines and an average
    names = {strings[int(row[1].findtext("{*}v"))] for row in items}
    rows = _table(folder / "PRJNA826720.design")
    target = [r for r in rows if r["scientific_name"] == "Mus musculus"]
    matched = len({r["library_name"] for r in target} & names)
    runs = {r["run_accession"] for r in target}
    samples = {r["sample_accession"] for r in _table(folder / "PRJNA826720.runs")
               if r["run_accession"] in runs}
    check(len(items) == len(names) == len(runs) == 72 and len(samples) == 1
          and matched == 69 and len(rows) == 90, "Spatial label crosswalk changed")
    return matched


def _tags(folder, index):
    counts = []
    for sample in ("GSM8842274", "GSM8842275"):
        names = sorted(k for k in index if k.startswith(sample) and k.endswith(".tsv.gz"))
        groups = []
        for name in names:
            with gzip.open(folder / name, "rt") as f:
                tags = f.read().splitlines()
            check(len(set(tags)) == len(tags), "Non-unique list")
            groups.append(set(tags))
        processed, raw = groups
        # Processed identifiers have a sample prefix. The suffix is a compatibility
        # check only. It does not establish which other droplets are empty.
        check(all(len(t) == 18 for t in raw)
              and len({t[-18:] for t in processed} & raw) == len(processed), "Tag mismatch")
        counts.append([len(raw), len(processed)])
    check(counts == [[18005, 11406], [22452, 13928]], "Unexpected list lengths")
    return counts


def replay(record, folder):
    index = verify(record)
    folder = folder.resolve()
    check(not folder.is_relative_to(ROOT.resolve()), "Keep external metadata outside the repository")
    for key, receipt in index.items():
        if receipt["http"] != "200":
            continue
        check(Path(key).name == key and hashlib.sha256((folder / key).read_bytes()).hexdigest()
              == receipt["sha256"], f"Metadata identity failed for {key}")
    for key, ids in record["search"]["geo"].items():
        found = json.loads((folder / key).read_text())["esearchresult"]
        check(ids == ["GSE" + str(int(x) - 200000000) for x in found["idlist"]]
              and len(ids) == int(found["count"]), "GEO search changed")
    spec = record["search"]["cellxgene"]
    collections = json.loads((folder / "cxg").read_text())
    check(spec["collections"] == len(collections)
          and spec["matches"] == [c["collection_id"] for c in collections
                                  if re.search(spec["pattern"], " ".join(c[k] or "" for k in spec["fields"]), re.I)],
          "Collection search changed")
    runs, samples = set(), set()
    for c in record["candidates"]:
        ena = _table(folder / (c["project"] + ".runs"))
        ids = {row["run_accession"] for row in ena}
        bios = {row["sample_accession"] for row in ena}
        size = sum(sum(map(int, (r["fastq_bytes"] or r["submitted_bytes"]).split(";"))) for r in ena)
        check(len(ids) == len(ena) == c["runs"] and len(bios) == c["biosamples"]
              and size == c["archive_bytes"] and not (runs & ids or samples & bios)
              and {r["study_accession"] for r in ena} == {c["project"]}, "Project or ENA overlap mismatch")
        runs.update(ids)
        samples.update(bios)
        if c["id"].startswith("GSE"):
            metadata = (folder / c["id"]).read_text()
            check(c["pmids"] == re.findall(r"Series_pubmed_id = (\d+)", metadata)
                  and "Series_status = Public" in metadata, "Check study citation and availability")
            if c["id"] not in {"GSE203481", "GSE184902"}:
                gsms = re.findall(r"Series_sample_id = (GSM\d+)", metadata)
                linked = {re.search(r"SAMN\d+", (folder / gsm).read_text())[0] for gsm in gsms}
                check(linked == bios, "GEO to BioSample mismatch")
    layout = _table(folder / "PRJNA707351.layout")
    with (folder / "p23h-sra").open() as f:
        sra = list(csv.DictReader(f))
    check(len(layout) == len(sra) == 16
          and {r["sample_alias"] for r in layout} == {f"{g}_{i}_lib{j}" for g in ("Het", "WT")
                                                     for i in range(1, 5) for j in (1, 2)}
          and all(r["library_layout"] == "SINGLE" for r in layout)
          and all(r["LibraryLayout"] == "SINGLE" and r["spots_with_mates"] == "0" for r in sra),
          "P23H grouping or archive layout changed")
    with gzip.open(folder / "GSE255851_MetaData.csv.gz", "rt") as f:
        groups = [(row["sample"], row["group"]) for row in csv.DictReader(f)]
    check(len(groups) == 31089 and len(set(groups)) == len({s for s, _ in groups}) == 9,
          "RPE study group labels changed")
    return dict(runs=len(runs), biosamples=len(samples), rpe_labels=len(set(groups)),
                spatial_names_matched=_spatial(folder), raw_processed_list_sizes=_tags(folder, index))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path)
    args = parser.parse_args()
    data = read("cycle3/cohorts")
    print(json.dumps(replay(data, args.inputs) if args.inputs else {"receipts": len(verify(data))}))
