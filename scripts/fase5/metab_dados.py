"""Entradas experimentais de 5C. Dados-fonte ficam no cache externo."""
import csv
import hashlib
import os
import subprocess
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / "manifests/fase5"
DEFAULT_CACHE = ROOT.parent / "scratch/fase5/metab"
GROUPS = ("RDY+water", "RDY+NMN", "RCS+water", "RCS+NMN")
SOURCE_SIZE = {"woeg.pdf": 2218221, "feng.zip": 10546151, "xue4.jpg": 260406}
BOOK_HASH = "d184d8f1fc73fc1a9d5906fa36a3302032b0a7668fc8b494554d10b0c68bd6aa"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sources(download):
    cache = Path(os.environ.get("METAB_CACHE", DEFAULT_CACHE))
    with (MANIFESTS / "metab_fontes.csv").open(encoding="utf-8") as handle:
        spec = {row["arquivo"]: row for row in csv.DictReader(handle)}
    for name, size in SOURCE_SIZE.items():
        item = spec[name]
        path = cache / name
        if not path.exists() and download:
            cache.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(item["url"], timeout=90) as response:
                data = response.read(size + 1)
            require(len(data) == size and hashlib.sha256(data).hexdigest() == item["sha256"],
                    f"Conteúdo remoto divergente para {name}")
            with tempfile.NamedTemporaryFile(dir=cache, delete=False) as temp:
                temp.write(data)
            Path(temp.name).replace(path)
        if not path.exists():
            raise FileNotFoundError(f"{path} ausente. Para obter, execute metab.py --obter")
        require(path.stat().st_size == size and
                hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"],
                f"Arquivo divergente no cache: {path}")
    return cache


def feng_cells(path):
    """O hash identifica o esquema XLSX fixo. Ler somente a folha Figure 4."""
    with ZipFile(path) as source:
        data = source.read("The relevant raw data.xlsx")
    require(hashlib.sha256(data).hexdigest() == BOOK_HASH, "Versão de planilha inesperada")
    with ZipFile(BytesIO(data)) as book:
        tabs = ET.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
        require(tabs[3].get("name") == "Figure 4", "Figura divergente")
        strings = ["".join(si.itertext()) for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        xml = ET.fromstring(book.read("xl/worksheets/sheet4.xml"))
        cells = {}
        for cell in xml.findall(".//{*}c"):
            key, value = cell.get("r"), cell.findtext("{*}v")
            if value is None:
                continue
            require(key not in cells, f"Célula repetida {key}")
            cells[key] = strings[int(value)] if cell.get("t") == "s" else float(value)
    return cells


def extract_feng(cells):
    """Colunas de ATP, OCR, NAD e ERG não têm identificador biológico para ligação."""
    def read(key):
        if key not in cells:
            raise ValueError(f"Célula ausente {key}")
        return cells[key]

    def values(cols, header, row):
        for i, col in enumerate(cols, start=1):
            require(read(f"{col}{header}") == f"Parameter {i}", f"Coluna inesperada {col}{header}")
        data = np.array([read(f"{col}{row}") for col in cols], float)
        require(np.isfinite(data).all() and (data > 0).all(), "Escala ausente ou incompatível")
        return data

    records = {}
    panels = (
        ("NAD+", "4a", "NAD（ng/ml）", 2, "CDEFGHIJ"),
        ("ATP", "4c", "ATP (nmol/mg protein)", 16, "CDEFGHIJKL"),
        ("OCR", "4d", "OCR (pmol/min/μg protein)", 23, "CDEFGHIJKL"),
    )
    for assay, panel, unit, row, cols in panels:
        require(read(f"A{row}") == f"Figure {panel}" and read(f"B{row}") == unit,
                f"Painel ou unidade divergente em {panel}")
        for line, group in enumerate(GROUPS, row + 2):
            require(read(f"B{line}") == group, f"Ordem de grupos divergente em {panel}")
            records[assay, group] = values(cols, row + 1, line)

    require(read("A117") == "Figure 4r" and read("B117") == "Photopic b-wave"
            and read("B122") == 10, "Identificação do ERG divergente")
    erg_cols = ["CDEFGHIJKLMN", "OPQRSTUVWXYZ", ["A" + c for c in "ABCDEFGHIJKL"],
                ["B" + c for c in "WXYZ"] + ["C" + c for c in "ABCDEFGH"]]
    for group, cols in zip(GROUPS, erg_cols, strict=True):
        label = group + " 4w" if group == "RCS+NMN" else group
        require(read(f"{cols[0]}118") == label, "Grupo divergente no ERG")
        records["ERG", group] = values(cols, 119, 122)
    return records


def load_graphs(path):
    """As médias foram transcritas do JPEG original. Verificar a marca em cada coordenada."""
    with (MANIFESTS / "metab_leituras.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    require(len(rows) == 6, "Leituras incompletas")
    with tempfile.TemporaryDirectory() as folder:
        for page, size in [(4, (2153, 2305)), (8, (2121, 2177))]:
            stem = Path(folder) / f"p{page}"
            subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-j", str(path),
                            str(stem)], check=True)
            with Image.open(f"{stem}-000.jpg") as source:
                require(source.size == size, "Dimensões da figura inesperadas")
                image = np.asarray(source.convert("RGB"))
            for row in rows:
                if int(row["pagina"]) != page:
                    continue
                x, y = int(row["x_centro"]), round(float(row["y_media"]))
                region = image[y-1:y+2, x-36:x+36]
                coverage = np.mean(np.ptp(region, axis=2) > 24, axis=1)
                require(coverage.max() > 0.9, f"Conferir média no painel {row['painel']}")
    return rows


def xue_graph(path):
    with (MANIFESTS / "metab_xue.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    with Image.open(path) as source:
        require(source.size == (695, 710), "Dimensões da figura inesperadas")
        image = np.asarray(source.convert("RGB"))
    for row in rows:
        for group in ("controle", "teste"):
            x = int(row[f"x_{group}"])
            y = round(float(row[f"y_{group}"]))
            bar = image[y-1:y+2, x-10:x+11]
            coverage = (bar.min(axis=2) < 225).mean(axis=1)
            require(coverage.max() > .9, "Rever leitura do painel " + row["painel"])
    return rows
