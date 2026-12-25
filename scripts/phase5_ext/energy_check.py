"""Second reading of energy estimates, no matter what predictors or analytical readers."""
import csv
import hashlib
import os
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(os.environ.get("ENERGIA_CACHE", ROOT.parent / "scratch/energia"))
DST = ROOT / 'results/phase5_ext/energy'


def report(name):
    with (DST / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(actual, expected):
    if not abs(float(actual)-float(expected)) < 5.1e-9:
        raise ValueError(f"Divergência no valor {actual}expected {expected}")


def workbook(name):
    with zipfile.ZipFile(SRC / name) as book:
        root = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        return {c.get("r"): c.findtext("{*}v") for c in root.iter() if c.tag.endswith("}c")}


def values(cells, cols, row):
    return [D(cells[f"{col}{row}"]) for col in cols]


def resample(data, indices):
    return np.array([sum(float(data[i]) for i in sample) / len(data) for sample in indices])


def verify_lcms():
    raw = workbook("71185-fig5-data2.xlsx")
    relative = workbook("71185-fig5-data1.xlsx")
    ratios = {(x['contrast'], x['analyte']): x for x in report('ratios.csv')}
    predictions = {(x['contrast'], x['model']): x for x in report('predictions.csv')}
    rng = np.random.Generator(np.random.PCG64(51024))
    # Reading by transcribed indexes of the table, instead of searching by name of the original program.
    blocks = (
        ("E18.5", "FGH", "BCDE", {"NAD+": 8, "NADH": 12, "ATP": 18, "ADP": 101, "Lactate": 106}),
        ("P4", "LMNOPQ", "RSTUVW", {"NAD+": 8, "NADH": 76, "ATP": 17,
                                   "ADP": 96, "Lactate": 102, "Glucose": 79}),
    )
    for label, ref, test, spec in blocks:
        idx_ref = rng.choice(len(ref), size=(10000, len(ref)))
        idx_test = rng.choice(len(test), size=(10000, len(test)))
        boot = {}
        for a, row in spec.items():
            reference = values(raw, ref, row)
            target = values(raw, test, row)
            out = ratios[label, a]
            check(out['ratio'], mean(target)/mean(reference))
            boot[a] = resample(target, idx_test) / resample(reference, idx_ref)
            check(out['q025_animals'], np.percentile(boot[a], 2.5))
            check(out['q975_animals'], np.percentile(boot[a], 97.5))
        gains = np.abs(boot["ATP"]-1) - np.abs(boot["ATP"]-boot["NAD+"])
        y = predictions[label, "Proporcional a NAD+"]
        check(y['gain_q025_animals'], np.percentile(gains, 2.5))
        check(y['gain_q975_animals'], np.percentile(gains, 97.5))
    for a, row in {"ATP": 33, "NAD+": 7, "NADH": 8, "Glucose": 26}.items():
        check(ratios["P4 relativo", a]['ratio'], mean(values(relative, "IJKLMN", row)))


def verify_explants():
    # Feng, reasons for edition 84d64f3. Arr3 transcribed Chen, results of figure 1.
    beta = D("0.48773886") / D("1.22546104")
    with (SRC / '91141-fig2-data1.csv').open(encoding="utf-8-sig") as stream:
        table = list(csv.reader(stream, delimiter=";"))

    def ratios(a):
        row, = [row for row in table if row[0] == a]
        return [D(v)/D(row[1]) for v in row[3::2]]

    nad, atp = ratios("NAD+"), ratios("ATP")
    expected = [[D(1)]*4, nad, [1+beta*(n-1) for n in nad]]
    for p, row in zip(expected, report('rmn_mae.csv'), strict=True):
        check(mean(abs(x-y) for x, y in zip(p, atp, strict=True)), row["mae"])
    arr = [D(k)/D("11.47") for k in ("4.62", "1.02", "7.78", "12.84")]
    for p, row in zip([atp, [D(1)]*4], report('arr3_mae.csv'), strict=True):
        check(mean(abs(x-y) for x, y in zip(p, arr, strict=True)), row["mae"])


if __name__ == "__main__":
    with (ROOT / 'manifests/phase5_ext/energy_sources.csv').open(encoding="utf-8") as sources:
        for row in csv.DictReader(sources):
            name = row['file']
            if name.endswith((".xlsx", ".csv")) and not name.startswith('results/'):
                if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != row["sha256"]:
                    raise ValueError(f"Planilha divergente em {name}")
    verify_lcms()
    verify_explants()
    print('OK · energy, two scales, main gain interval and five MAE.')
