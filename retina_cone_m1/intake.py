"""Reproducible intake of a public cohort. It loads whole matrices and computes no outcome."""

from collections import Counter
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile
import urllib.error
import urllib.request

import numpy as np

from retina_discovery import c4_inputs
from retina_discovery.c4_common import Invalid
from retina_matrix.validation import parse

from . import DATA, PLAN, ROOT, model

GEO = "https://ftp.ncbi.nlm.nih.gov/geo/series/{stub}/{accession}/"
ACCESSION = re.compile(r"GSE\d{3,8}")
# Design fields only. Titles of series, summaries and overall designs can carry results.
DESIGN = ("!Series_type", "!Series_sample_id", "!Sample_geo_accession", "!Sample_title", "!Sample_organism_ch1",
          "!Sample_characteristics_ch1", "!Sample_molecule_ch1", "!Sample_library_strategy",
          "!Sample_library_source", "!Sample_supplementary_file")


def admit(accession, aliases=(), post_hoc=False):
    """Refuse cohorts that the protocol excludes. A post hoc run is allowed only under that label."""
    model.require(ACCESSION.fullmatch(accession), "ACCESSION")
    model.require(any(re.fullmatch(r"PRJ[A-Z]{2}\d+", a) for a in aliases), "ALIAS_NOT_RESOLVED")
    record = parse((DATA / "cohorts.json").read_bytes())
    model.require(accession not in {x["accession"] for x in record["screened"]}, "NOT_ELIGIBLE")
    exposed = set(record["excluded"]) | set(re.findall(r"\w+", (ROOT / record["exposed_before"]).read_text()))
    if exposed & {accession, *aliases}:
        model.require(post_hoc, "EXPOSED_COHORT")
        return "post_hoc"
    return "confirmatory"


def _address(accession, name):
    model.require(ACCESSION.fullmatch(accession), "ACCESSION")
    return GEO.format(stub=accession[:-3] + "nnn", accession=accession) + name


def _open(url):
    model.require(url.startswith("https://ftp.ncbi.nlm.nih.gov/geo/"), "SOURCE")
    return urllib.request.urlopen(url, timeout=60)


def design(text):
    """Keep the design lines of a SOFT family file. Everything else is dropped unread."""
    rows = {}
    for line in text.splitlines():
        key, _, value = line.partition(" = ")
        if key in DESIGN:
            rows.setdefault(key[1:], []).append(value.strip())
    return rows


def screen(accession):
    """Design metadata of one series, or the exact reason why it could not be read."""
    url = _address(accession, f"soft/{accession}_family.soft.gz")
    try:
        with _open(url) as answer:
            text = gzip.decompress(answer.read()).decode("utf-8", "replace")
    except (urllib.error.URLError, OSError) as error:
        return dict(accession=accession, status="BLOCKED", url=url, error=str(error))
    return dict(accession=accession, status="READ", url=url, design=design(text))


def fetch(accession, project, directory):
    """Download the supplementary archives of an admitted series, with a receipt for each file."""
    kind, target = admit(accession, [project]), Path(directory).resolve()
    model.require(not target.is_relative_to(ROOT), "OUTSIDE_REPOSITORY_ONLY")
    model.require(not target.exists() or not any(target.iterdir()), "DIRECTORY_NOT_EMPTY")
    target.mkdir(parents=True, exist_ok=True)
    with _open(_address(accession, "suppl/filelist.txt")) as answer:
        listing = [row.split("\t") for row in answer.read().decode().splitlines() if not row.startswith("#")]
    names = [row[1] for row in listing if row[0] == "Archive"]
    model.require(names and all(re.fullmatch(r"[\w.-]+", n) for n in names), "FILELIST")
    for name in names:
        with _open(_address(accession, "suppl/" + name)) as answer, (target / name).open("xb") as out:
            while block := answer.read(1 << 20):
                out.write(block)
        if tarfile.is_tarfile(target / name):
            with tarfile.open(target / name) as archive:
                archive.extractall(target / "files", filter="data")
    receipt = dict(accession=accession, aliases=[project], kind=kind, files={
        str(p.relative_to(target)): _sha256(p) for p in sorted(target.rglob("*")) if p.is_file()})
    (target / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return receipt


def _sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _files(root, name):
    """One H5 file, or a directory with a 10x matrix, its features and its barcodes."""
    path = (root / name).resolve()
    model.require(path.is_relative_to(root) and path.exists(), "FILE_MISSING")
    if path.is_file():
        return [path]
    found = []
    for stems in (("matrix.mtx",), ("features.tsv", "genes.tsv"), ("barcodes.tsv",)):
        hits = [path / (s + end) for s in stems for end in (".gz", "") if (path / (s + end)).is_file()]
        model.require(len(hits) == 1, "FILE_MISSING")
        found += hits
    return found


def matrix(files):
    """Gene symbols, barcodes and integer counts. A repeated symbol keeps its stable identifier."""
    try:
        rows, barcodes, counts = (c4_inputs._h5 if len(files) == 1 else c4_inputs._mtx)(*files)
    except (Invalid, OSError, KeyError) as error:
        raise model.Blocked("MATRIX_" + (str(error) if isinstance(error, Invalid) else "UNREADABLE")) from error
    model.require(counts.shape == (len(rows), len(barcodes)) and len(set(barcodes)) == len(barcodes), "DIMENSIONS")
    keep = [i for i, r in enumerate(rows) if len(r) == 2 or r[2] == "Gene Expression"]
    copies = Counter(rows[i][1] for i in keep)
    wanted = model.OUTCOMES | set(model.ROD) | set(model.VETO) | {g for f in model.CONE for g in f}
    # A repeated or missing outcome symbol would slip through the firewall under another name.
    model.require(all(copies[g] == 1 for g in wanted), "GENE_IDENTITY")
    names = tuple(rows[i][1] if copies[rows[i][1]] == 1 else f"{rows[i][1]}|{rows[i][0]}" for i in keep)
    return names, barcodes, counts.tocsr()[keep].tocsc()


def library(root, row):
    """Join the called and the uncalled barcodes of one library."""
    genes, barcodes, raw = matrix(_files(root, row["unfiltered"]))
    if row.get("filtered"):
        names, called, _ = matrix(_files(root, row["filtered"]))
        index = {b: i for i, b in enumerate(barcodes)}
        model.require(names == genes and all(b in index for b in called), "FILTERED_NOT_IN_UNFILTERED")
        chosen = np.isin(np.arange(len(barcodes)), [index[b] for b in called])
    else:
        size = np.asarray(raw.tocsr()[model.without_outcomes(genes)].sum(axis=0)).ravel()
        chosen = size >= PLAN["eligibility"]["cell_umi_min_without_filtered_matrix"]
    model.require(chosen.any() and not chosen.all(), "EMPTY_DROPLETS")
    return model.Library(row["animal"], row["arm"], genes, raw[:, np.flatnonzero(chosen)],
                         raw[:, np.flatnonzero(~chosen)])


def load(path, post_hoc=False):
    """Read a cohort sheet and its libraries. Every input file must match its recorded hash."""
    path = Path(path).resolve()
    sheet, root = parse(path.read_bytes()), path.parent
    model.require(set(sheet) == {"accession", "aliases", "disease_genes", "libraries", "sha256"}, "COHORT_SHEET")
    kind = admit(sheet["accession"], sheet["aliases"], post_hoc)
    files = [f for row in sheet["libraries"] for k in ("filtered", "unfiltered") if row.get(k)
             for f in _files(root, row[k])]
    model.require({str(f.relative_to(root)): _sha256(f) for f in files} == sheet["sha256"], "CHECKSUM")
    return kind, sheet, [library(root, row) for row in sheet["libraries"]]


def write_mtx(directory, genes, barcodes, counts):
    """Write a 10x style matrix. Used by the tests to exercise the readers end to end."""
    from scipy import io as spio

    directory.mkdir(parents=True)
    buffer = io.BytesIO()
    spio.mmwrite(buffer, counts.tocoo(), field="integer")
    texts = {"matrix.mtx": buffer.getvalue(), "barcodes.tsv": "\n".join(barcodes).encode() + b"\n",
             "features.tsv": "".join(f"ID{i}\t{g}\tGene Expression\n" for i, g in enumerate(genes)).encode()}
    for name, data in texts.items():
        (directory / (name + ".gz")).write_bytes(gzip.compress(data, mtime=0))
