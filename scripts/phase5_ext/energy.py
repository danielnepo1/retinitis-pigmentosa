"""Conditional test NAD–ATP. See docs/phase5/continuity/PROTOCOLS/ENERGY.md."""
import argparse
import csv
import hashlib
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path.insert(0, str(ROOT))
from scripts.phase4 import metabolism as f4
from scripts.phase5.metab_data import require

OUT = ROOT / 'results/phase5_ext/energy'
MANIFEST = ROOT / 'manifests/phase5_ext/energy_sources.csv'
CACHE = Path(os.environ.get("ENERGIA_CACHE", ROOT.parent / "scratch/energia"))
ANALYTES = ("NAD+", "NADH", "ATP", "ADP", "Glucose", "Lactate")
GROUPS = ("Control", "no RPE", "1,9-DDF", "Shikonin", "FCCP")
N_BOOT = 10_000
COMMON = ("Persistence", "Proportional to NAD+", "RCS line")


def sources(cache, obtain):
    """Use versioned files. Offline mode never consults the provider."""
    with MANIFEST.open(encoding="utf-8") as stream:
        specs = {row["id"]: row for row in csv.DictReader(stream)}
    paths = {}
    for name in ("fig5-data2", "fig5-data1", "fig2-data1", "PMID38739438", "feng_razoes"):
        row = specs[name]
        path = (ROOT if name == "feng_razoes" else cache) / row['file']
        if not path.exists() and obtain and name != "feng_razoes":
            with urllib.request.urlopen(row["url"], timeout=60) as r:
                payload = r.read(1_000_000)
            check_sha(payload, row)
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(payload)
        if not path.exists():
            raise FileNotFoundError(f"{path} away. Use energy.py --get for external inputs.")
        check_sha(path.read_bytes(), row)
        paths[name] = path
    return paths


def check_sha(payload, row):
    require(hashlib.sha256(payload).hexdigest() == row["sha256"],
            f"Arquivo divergente em {row['file']}")


def cells(path):
    """Just read the first sheet of the two spreadsheets frozen by SHA."""
    with ZipFile(path) as f:
        strings = ["".join(s.itertext()).strip() for s in ET.fromstring(f.read("xl/sharedStrings.xml"))]
        root = ET.fromstring(f.read("xl/worksheets/sheet1.xml"))
    table = {}
    for cell in root.findall(".//{*}c"):
        key, val = cell.get("r"), cell.findtext("{*}v")
        if val is None:
            continue
        require(key not in table, f"Duplicata {key}")
        table[key] = strings[int(val)] if cell.get("t") == "s" else float(val)
    return table


def positive(values):
    x = np.asarray(values, dtype=float)
    require(x.size > 0 and np.isfinite(x).all() and (x > 0).all(),
            "Ausência, censura ou valor não positivo no painel fixo")
    return x


def blocks(table):
    """The lines of an analyte can change position between ages."""
    stages = {}
    seen = set()
    for age, key, cols, counts in (("E18.5", "A", "BCDEFGH", (3, 4)),
                                    ("P4", "K", "LMNOPQRSTUVW", (6, 6))):
        require(table[key+"5"] == age+" Dataset", "Estágio incompatível")
        labels = [table[c+"6"] for c in cols]
        require(all(labels) and len(set(labels)) == len(cols) and seen.isdisjoint(labels),
                "Identificadores ausentes ou repetidos")
        seen.update(labels)
        groups = np.array([table[c+"7"] for c in cols])
        require(tuple((groups == g).sum() for g in ("WT", "KO")) == counts, "Tamanho de braço")
        analytes = [a for a in ANALYTES if age == "P4" or a != "Glucose"]
        data = {}
        for analyte in analytes:
            name = "NAD" if analyte == "NAD+" else analyte
            rows = [str(i) for i in range(8, 118) if table.get(key+str(i)) == name]
            require(len(rows) == 1, f"Chave inválida em {age} {name}")
            data[analyte] = positive([table.get(c+rows[0]) for c in cols])
        stages[age] = {g: {a: x[groups == g] for a, x in data.items()} for g in ("WT", "KO")}
    return stages


def published_p4(table):
    """Later audit of the relative abundance scale. No connecting columns to IDs."""
    require(table["I5"] == "KO", "Braço divergente")
    result = {}
    for num, name in ((7, "NAD"), (8, "NADH"), (26, "glucose"), (33, "ATP")):
        require(table[f"H{num}"] == name, "Metabólito divergente")
        key = {"NAD": "NAD+", "glucose": "Glucose"}.get(name, name)
        result[key] = positive([table[f"{c}{num}"] for c in "IJKLMN"]).mean()
    return result


def nmr(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        header, stats, *rows = list(csv.reader(f, delimiter=";"))
    require(tuple(header[1::2]) == GROUPS and stats[1:] == ["mean", "stdev"] * 5,
            "Ordem de grupos ou estatísticas divergente")
    require(len(rows) == len(set(r[0] for r in rows)) == 50, "Linhas de RMN ausentes ou repetidas")
    by_name = {r[0]: r[1:] for r in rows}
    raw = {a: positive(by_name[a]).reshape(5, 2) for a in ("NAD+", "ATP", "ADP", "Lactate")}
    return {g: {a: v[i] for a, v in raw.items()} for i, g in enumerate(GROUPS)}


def histology(path, explants):
    """The two frozen paragraphs describe the five arms in the same order."""
    section, = [s for s in ET.parse(path).findall(".//sec") if s.findtext("title") ==
                "Challenging energy metabolism reduces rod and cone photoreceptor viability"]
    text = ["".join(p.itertext()) for p in section.findall("p")[:2]]
    require("TUNEL" in text[0] and "Arr3" in text[1], "Ordem das medidas histológicas")
    markers = []
    for paragraph in text:
        matches = re.findall(r"(\d+\.\d+)(?:%| \()?±(\d+\.\d+), n=(\d+)", paragraph)
        require(len(matches) == 5, "Número de braços histológicos incompatível")
        markers.append([(float(m), float(sd), int(n)) for m, sd, n in matches])
    tunel, arr = markers
    rows = []
    for i, condition in enumerate(GROUPS):
        rt = explants[condition]["ATP"][0] / explants["Control"]["ATP"][0]
        ra = arr[i][0] / arr[0][0]
        rows.append(dict(group=condition, arr3_by_100um=arr[i][0], dp_arr3=arr[i][1],
                         n_arr3_text=arr[i][2], tunel_onl_pct=tunel[i][0], dp_tunel=tunel[i][1],
                         n_tunel_text=tunel[i][2], delta_tunel_pp=tunel[i][0]-tunel[0][0],
                         ratio_arr3=ra, ratio_atp=rt, error_abs_atp=abs(rt-ra) if i else "",
                         error_abs_constant=abs(1-ra) if i else ""))
    return rows


def slope(path):
    """Feng RCS only. The slope is fixed on every test and each draw."""
    with path.open(encoding="utf-8") as f:
        r = {x['assay']: float(x['ratio_RCS_NMN_water']) for x in csv.DictReader(f)}
    require(r["NAD+"] != 1, "Calibração indeterminada")
    return (r["ATP"] - 1) / (r["NAD+"] - 1)


def paired_means(arm, rng):
    """The other ones are animal samples, never analytes."""
    n = len(next(iter(arm.values())))
    require(all(len(v) == n for v in arm.values()), "Unidades desalinhadas")
    index = rng.integers(n, size=(N_BOOT, n))
    return {a: np.r_[x.mean(), x[index].mean(axis=1)] for a, x in arm.items()}


def rules(beta, nad, glucose=None, lactate=None):
    """Only observed covariates enter."""
    positive(nad)
    result = dict(zip(COMMON, (np.ones_like(nad), nad, 1 + beta * (nad - 1)), strict=True))
    if glucose is not None and lactate is not None:
        positive(glucose)
        positive(lactate)
        mix = (glucose + lactate) / 2
        result.update({"Glicose": glucose, "Lactato": lactate, "Alternativas": mix,
                       "Conjunta": np.minimum(glucose, lactate), "Estado": mix * nad})
    return result


def scenarios(glucose, lactate, nad, nadh):
    """Terminal ratios impose hypothetical initial states, without adjustment or unit conversion."""
    positive([glucose, lactate, nad, nadh])
    p = f4.sample(256)
    n = p["Ntotal"] * p["oxidized"] * nad
    h = p["Ntotal"] * (1 - p["oxidized"]) * nadh
    q = dict(p, G=p["G"] * glucose, L=p["L"] * lactate, Ntotal=n+h, oxidized=n/(n+h))
    result = {}
    for m in f4.MODELS:
        scenario = "capacidade" if m == "M4" else "nulo"
        base = f4.simulate(p, m, scenario)["A"]
        effect = f4.simulate(q, m, scenario)["A"]
        result[m] = np.quantile(effect / base, [.025, .5, .975])
    return result


def bounds(values):
    return np.quantile(values[1:], [.025, .975]) if len(values) > 1 else ("", "")


def evaluate(series, r, beta, ratios, preds):
    """A set of contrasts per domain, no synthesis between studies."""
    rr = dict(r)
    for a, b in (("ATP", "ADP"), ("NAD+", "NADH")):
        if a in rr and b in rr:
            rr[f"{a}/{b}"] = rr[a] / rr[b]
    for a, vector in rr.items():
        low, high = bounds(vector)
        ratios.append(dict(contrast=series, analyte=a, ratio=vector[0],
                           q025_animals=low, q975_animals=high))
    target = r["ATP"]

    def append(model, predicted, p025="", p975=""):
        error = abs(predicted - target[:len(predicted)])
        gain = abs(1-target[:len(predicted)]) - error
        low, high = bounds(gain)
        preds.append(dict(contrast=series, model=model, observed=target[0],
                          predicted=predicted[0], error_abs=error[0], gain=gain[0],
                          gain_q025_animals=low, gain_q975_animals=high,
                          forecast_q025_assumptions=p025, forecast_q975_assumptions=p975))

    for label, pred in rules(beta, r["NAD+"], r.get("Glucose"), r.get("Lactate")).items():
        append(label, pred)
    if series == "P4":
        inputs = [r[key][0] for key in ("Glucose", "Lactate", "NAD+", "NADH")]
        for label, (low, median, high) in scenarios(*inputs).items():
            append(label, np.array([median]), low, high)


def write(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: f"{v:.10g}" if isinstance(v, (float, np.floating)) else v
                        for k, v in row.items()})


def main(obtain):
    paths = sources(CACHE, obtain)
    beta = slope(paths["feng_razoes"])
    rng = np.random.default_rng(51024)
    groups, ratios, predictions = [], [], []
    for age, arms in blocks(cells(paths["fig5-data2"])).items():
        for genotype, arm in arms.items():
            for a, x in arm.items():
                groups.append(dict(series=age, group=genotype, analyte=a, n=len(x),
                                   unit="pico LC-MS/MS", mean=x.mean(), dp=x.std(ddof=1)))
        ctrl = paired_means(arms["WT"], rng)
        test = paired_means(arms["KO"], rng)
        evaluate(age, {a: test[a]/ctrl[a] for a in test}, beta, ratios, predictions)

    rel = published_p4(cells(paths["fig5-data1"]))
    evaluate("P4 relativo", {a: np.array([v]) for a, v in rel.items()}, beta, ratios, predictions)
    explants = nmr(paths["fig2-data1"])
    for condition, group in explants.items():
        for a, (mean, sd) in group.items():
            groups.append(dict(series="P15", group=condition, analyte=a, n=5,
                               unit="RMN, escala µM da publicação", mean=mean, dp=sd))
        if condition != "Control":
            rr = {a: np.array([group[a][0] / explants["Control"][a][0]]) for a in group}
            evaluate(condition, rr, beta, ratios, predictions)

    scores = []
    for model in COMMON:
        errors = [p['error_abs'] for p in predictions
                  if p['contrast'] in GROUPS[1:] and p['model'] == model]
        require(len(errors) == 4, "MAE de RMN exige todos os braços")
        scores.append(dict(model=model, n_arms=4, mae=np.mean(errors),
                           slope_RCS=beta if model == COMMON[2] else ""))
    OUT.mkdir(exist_ok=True, parents=True)
    write('groups.csv', groups)
    write('ratios.csv', ratios)
    write('predictions.csv', predictions)
    write('rmn_mae.csv', scores)
    hist = histology(paths["PMID38739438"], explants)
    write('markers.csv', hist)
    write('arr3_mae.csv', [
        dict(rule=key, n_arms=4, mae=np.mean([row["error_abs_"+key] for row in hist[1:]]))
        for key in ("atp", "constante")
    ])
    figure(ratios, hist)
    print('Energy · 19 animals, 5 groups of NMR, two scale verification on P4.')


def figure(ratios, hist):
    ink, blue, orange = "#153247", "#006E79", "#BC5005"
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.3, 5.2))
    fig.subplots_adjust(left=.106, right=.964, wspace=.40, top=.71, bottom=.23)
    fig.text(.035, .90, 'Retinal energy and cone labeling', fontsize=19,
             color=ink, weight="bold")
    fig.text(.035, .835, 'Group means relative to the corresponding control. The dotted line marks a ratio of 1.',
             color=ink, fontsize=11)
    for plot in (ax, bx):
        plot.spines[:].set_visible(False)
        plot.tick_params(length=0, labelsize=10, pad=6, colors=ink)
        plot.axvline(1, ls=(0, (3, 3)), color="#586D78", lw=1.15, zorder=1)
        plot.set_xlim(0, 1.7)
        plot.set_xticks([0, .5, 1, 1.5], ["0", "0.5", "1", "1.5"])
        plot.set_axisbelow(True)
        plot.grid(axis="y", color="#E8ECEF")
    ax.set_title("A    Nmnat1  ·  P4  ·  KO / WT", loc="left", pad=12,
                 fontsize=13, color=ink, weight="bold")
    ax.set_ylim(-.5, 5.5)
    ax.set_yticks(range(6), ['Lactate', 'Glucose', "ADP", "ATP", "NADH", "NAD+"])
    by_key = {(r['contrast'], r['analyte']): r for r in ratios}
    for y, key in enumerate(reversed(ANALYTES)):
        r = by_key["P4", key]
        ax.hlines(y, r['q025_animals'], r['q975_animals'], color=blue, lw=2.0)
        ax.scatter(r['ratio'], y, color=blue, s=48, zorder=3, label='Peaks' if y == 0 else None)
        if ("P4 relativo", key) in by_key:
            ax.scatter(by_key["P4 relativo", key]['ratio'], y, marker="D", s=50,
                       edgecolors=orange, facecolors="white", lw=1.8, zorder=4,
                       label='Relative table' if key == "Glucose" else None)
    bx.set_title('B    WT explants  ·  P15', loc="left", pad=12,
                 fontsize=13, color=ink, weight="bold")
    bx.set_ylim(-.5, 3.5)
    bx.set_yticks(range(4), ["FCCP", "Shikonin", "1,9-DDF", 'No RPE'])
    for y, row in enumerate(reversed(hist[1:])):
        bx.hlines(y, row['ratio_arr3'], row['ratio_atp'], lw=2, color="#B4C1C8")
        bx.scatter(row['ratio_atp'], y, color=blue, s=52, zorder=3, label='Tissue ATP' if y == 0 else None)
        bx.scatter(row['ratio_arr3'], y, color=orange, s=50, marker="s",
                   zorder=3, label='Arr3+ cells' if y == 0 else None)
    for plot in (ax, bx):
        plot.legend(loc="upper left", bbox_to_anchor=(-.05, -.105), ncol=2,
                    frameon=False, fontsize=10, handletextpad=.3, labelcolor=ink)
    fig.text(.035, .050, 'A  ·  Sokolov, Fig. 5. 95% range by resampling 6 animals per group. Relative table audited after inspection.',
             color=ink, fontsize=9)
    fig.text(.035, .012, 'B  ·  Chen (2024), Figs. 1–2. Condition means without animal pairing. Arr3 per 100 µm is a histological marker.',
             color=ink, fontsize=9)
    fig.savefig(OUT / 'transfer.png', dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", "--obter", dest="obter", action="store_true", help="Search only the three missing spreadsheets and XML")
    main(parser.parse_args().obter)
