"""C3-A2 v1. Check local receipts, run links and the authors' supplemental summaries."""

import argparse
import csv
import gzip
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

DATA = Path(__file__).resolve().parents[1] / "manifests/discovery"
SOURCES = {"ena.tsv", "ncbi.csv", "geo.txt", "directory.html", "rd10.xml",
           "reference.html", "s3.xlsx", "s11.xlsx"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def authenticate(folder, receipt, history):
    require(receipt["id"] == "C3-A2" and receipt["version"] == 1
            and receipt["correction"] == "BLOCKED", "Unexpected ambient record")
    files = receipt["files"]
    require(files.keys() == SOURCES, "Missing or unexpected source")
    name = "GSE183206_series_matrix.txt.gz"
    metadata = history["metadata"]
    require(metadata["url"].endswith("/" + name), "Wrong historical metadata")
    for filename, entry in (files | {name: metadata}).items():
        raw = (folder / filename).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == entry["sha256"]
                and len(raw) == entry.get("bytes", len(raw)), f"Unexpected bytes for {filename}")
    return folder / name


def metadata_links(folder, matrix, history):
    fields = defaultdict(list)
    with gzip.open(matrix, "rt", newline="") as source:
        for row in csv.reader(source, delimiter="\t"):
            if row:
                fields[row[0]].append(row[1:])
    geo = defaultdict(list)
    for line in (folder / "geo.txt").read_text().splitlines():
        key, _, value = line.partition(" = ")
        geo[key].append(value)
    for key, value in (("!Series_geo_accession", history["series"]),
                       ("!Series_pubmed_id", history["pmid"])):
        require(geo[key] == [value] and fields[key] == [[value]], "Study mismatch")
    require(fields["!Series_relation"] == [[value] for value in geo["!Series_relation"]]
            and any(v.endswith("/" + history["bioproject"]) for v in geo["!Series_relation"]),
            "Study links disagree")
    sra, = [v.split("=")[-1] for v in geo["!Series_relation"] if v.startswith("SRA: ")]
    h5 = history["matrix"]["url"].split("/")[-1]
    listing = (folder / "directory.html").read_text()
    require(geo["!Series_supplementary_file"] == [history["matrix"]["url"].replace("https:", "ftp:")]
            and fields["!Series_supplementary_file"] == [geo["!Series_supplementary_file"]]
            and re.findall(r'href="([^"/]+)"', listing) == [h5], "Recheck GEO supplement scope")
    gsms, = fields["!Sample_geo_accession"]
    titles, = fields["!Sample_title"]
    require(gsms == geo["!Series_sample_id"] == fields["!Series_sample_id"][0][0].split()
            and len(set(gsms)) == 4 and titles == ["rd10_m", "rd10_f", "wt_m", "wt_f"],
            "Sample joins disagree")
    biosamples, experiments = fields["!Sample_relation"]
    samples = {}
    for gsm, title, bio, experiment in zip(gsms, titles, biosamples, experiments, strict=True):
        require(bio.startswith("BioSample: ") and experiment.startswith("SRA: "), "Unlinked GSM")
        samples[gsm] = (title, bio.split("/")[-1], experiment.split("=")[-1])
    for values in zip(*samples.values()):
        require(len(set(values)) == 4, "Ambiguous sample mapping")
    return samples, sra


def run_links(folder, samples, sra, project, receipt):
    with (folder / "ena.tsv").open(newline="") as stream:
        ena = list(csv.DictReader(stream, delimiter="\t"))
    with (folder / "ncbi.csv").open(newline="") as stream:
        ncbi = list(csv.DictReader(stream))
    by_run = {r["Run"]: r for r in ncbi}
    require(len(ncbi) == len(by_run) == len(ena) == 8
            and set(by_run) == {r["run_accession"] for r in ena}, "Run inventory mismatch")
    require(Counter(r["sample_alias"] for r in ena) == {gsm: 2 for gsm in samples},
            "Expected two technical runs per sample")
    for row in ena:
        other = by_run[row["run_accession"]]
        gsm = row["sample_alias"]
        require(row["study_accession"] == project == other["BioProject"]
                and other["SRAStudy"] == sra and other["SampleName"] == gsm,
                "Project or sample mismatch")
        require((row["sample_title"], row["sample_accession"], row["experiment_accession"])
                == samples[gsm] and samples[gsm][1:] == (other["BioSample"], other["Experiment"]),
                "Experiment, sample or title mismatch")
    fastq = sum(int(x) for row in ena for x in row["fastq_bytes"].split(";"))
    archive = sum(int(r["size_MB"]) for r in ncbi)
    require(fastq == receipt["fastq_bytes"] and archive == receipt["archive_size_MB"],
            "Run size discrepancy")
    return dict(sample_count=len(samples), run_count=len(by_run), runs_per_sample=2,
                archive_size_MB=archive, fastq_bytes=fastq)


def sheet_rows(book):
    """Read the single worksheet in these two authenticated workbooks."""
    strings = ["".join(node.itertext()) for node in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    sheets = [s for s in book.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+.xml", s)]
    sheet, = sheets
    with book.open(sheet) as stream:
        for _, element in ET.iterparse(stream):
            if not element.tag.endswith("}row"):
                continue
            fields = {}
            for cell in element.findall("{*}c"):
                column = re.sub(r"\d+$", "", cell.get("r"))
                value = cell.findtext("{*}v")
                fields[column] = strings[int(value)] if cell.get("t") == "s" else value
            yield fields
            element.clear()


def supplements(folder, receipt, history):
    article = ET.parse(folder / "rd10.xml")
    require(article.findtext(".//article-id[@pub-id-type='pmid']") == history["pmid"],
            "Article mismatch")
    for filename, caption in [("s3.xlsx", "Marker gene analysis"),
                              ("s11.xlsx", "rd10 and wild-type cones in cluster C04")]:
        original = receipt["files"][filename]["url"].split("/")[-1]
        require(any(caption in "".join(block.itertext())
                    and any(node.get("{http://www.w3.org/1999/xlink}href") == original
                            for node in block.findall(".//media"))
                    for block in article.findall(".//supplementary-material")),
                "Unlinked supplement")
    with ZipFile(folder / "s3.xlsx") as book:
        header = next(sheet_rows(book))
        require([header[c] for c in "ABCDEFGI"] == ["p_val", "avg_logFC", "pct.1", "pct.2",
                                                    "p_val_adj", "cluster", "gene", "Columns"]
                and len(header) == 8, "Review marker table header")
    with ZipFile(folder / "s11.xlsx") as book:
        header, *rows = sheet_rows(book)
    require(header["A"] == "gene" and header["C"] == "avg_logFC"
            and any(r.get("I") == "avg_logFC" and r["J"].startswith("Natural log") for r in rows),
            "Review cone table scale")
    require(all(r["A"] and r["A"] not in ("Cnga3", "Pde6c") for r in rows),
            "Review cone table gene coverage")
    value, = [float(row["C"]) for row in rows if row["A"] == "Gnat2"]
    require(value == receipt["Gnat2_author_avg_logFC"], "Author value mismatch")
    return dict(s3_header="cluster and gene", s11_rows=len(rows), Gnat2_author_avg_logFC=value,
                absent_from_s11=["Cnga3", "Pde6c"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    receipt = json.loads((DATA / "cycle3/ambient.json").read_text())
    history = json.loads((DATA / "d03_sources.json").read_text())
    matrix = authenticate(folder, receipt, history)
    samples, sra = metadata_links(folder, matrix, history)
    runs = run_links(folder, samples, sra, history["bioproject"], receipt)
    tables = supplements(folder, receipt, history)
    print(json.dumps(dict(check="PASS", study=receipt["id"], files_checked=len(SOURCES) + 1,
                          correction=receipt["correction"], **runs, **tables), indent=2))


if __name__ == "__main__":
    main()
