"""Segunda implementação local das comparações de RHO e IDUA.

Executar com python -m scripts.fase5.auditoria, após gerar as tabelas e preencher
os caches. Não importa módulos do projeto, não baixa nem grava dados.
"""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "resultados/fase5"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t" if path.suffix == ".tsv" else ","))


def check_hash(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Fonte divergente em {path.name}")


def compare(record, fields, values):
    # As tabelas são arredondadas a nove casas decimais.
    observed = [float(record[key]) for key in fields.split()]
    np.testing.assert_allclose(observed, values, rtol=0, atol=5.1e-10, equal_nan=False,
                               err_msg=str(record))


def rho_inputs():
    cache = ROOT.parent / "rhocache"
    manifest = read(ROOT / "padroes-matematicos/proteinas/fontes.tsv")
    hashes = {row["arquivo"]: row["sha256"] for row in manifest}
    for filename in ("McKee.pdf", "Roushar.pdf", "supplementary-table-1.csv"):
        check_hash(cache / filename, hashes[filename])
    ref, = (r for r in read(ROOT / "atlas-mutacional/uniprot.csv") if r["gene"] == "RHO")
    check_hash(cache / "P08100.json", ref["sha256"])
    doc = json.loads((cache / "P08100.json").read_bytes())
    sequence = doc["sequence"]["value"]
    ends = sorted(f["location"]["end"]["value"] for f in doc["features"]
                  if f["type"] in ("Topological domain", "Transmembrane"))

    def pdf(name):
        return subprocess.check_output(["pdftotext", "-raw", str(cache / name), "-"], text=True)

    # Ler os dois suplementos diretamente na ordem de conteúdo do PDF.
    m = re.findall(r"^([A-Z]) (\d+) ([A-Z]) ([.0-9]+) ([.0-9]+) ", pdf("McKee.pdf"), re.M)
    r = re.findall(r"^([A-Z]\d+[A-Z]) [^\n]+?(?:\n[^\n]*?)? (\d+) ± \d+ (\d+) ± \d+",
                   pdf("Roushar.pdf"), re.M)
    blocked = {int(i) for a, i, b, u, v in m}
    mckee = {a+i+b: (float(u), float(v)) for a, i, b, u, v in m if a != b}
    roushar = {k: float(b)/float(a) for k, a, b in r if k[0] != k[-1]}
    if (len(m), len(mckee), len(r), len(roushar)) != (700, 660, 120, 119):
        raise ValueError("Rever extração das tabelas S1 dos PDFs")
    x = {}
    for row in read(cache / "supplementary-table-1.csv"):
        k = row["protein"]
        fields = ("MEE_mean", "Octant_mean", "Octant_mean_YC-001 30uM")
        if row["consequence"] == "missense" and all(row[c] not in ("", "NA") for c in fields):
            mee, vehicle, treated = (float(row[c]) for c in fields)
            if k in x or k[0] != sequence[int(k[1:-1])-1]:
                raise ValueError(f"Troca inválida ou repetida em Manian, {k}")
            x[k] = [mee, mee**2, vehicle, vehicle**2, treated-vehicle]
    ids = sorted(x.keys() & (mckee.keys() | roushar.keys()))
    pos = np.array([int(k[1:-1]) for k in ids])
    ret, temp = np.log2([mckee.get(k, (np.nan, np.nan)) for k in ids]).T
    response = np.log2([roushar.get(k, np.nan) for k in ids])
    external = np.isfinite(response) & ~np.isin(pos, list(blocked))
    train = np.isfinite(ret)
    if set(pos[train]) & set(pos[external]) or len(set(pos[external])) < 20:
        raise ValueError("Posições compartilhadas ou cobertura externa insuficiente")
    segment = np.digitize(pos, ends, right=True) + 1
    return np.array(ids), np.array([x[k] for k in ids]), pos, segment, ret, temp, response, external


def ridge(x, y, train, test):
    # Problema aumentado na escala original. A penalidade da inclinação bruta
    # é o quadrado de seu desvio-padrão de treino vezes o quadrado do coeficiente.
    inputs = x[train]
    mean = inputs.mean(axis=0)
    design = np.vstack((inputs-mean, np.diag(inputs.std(axis=0))))
    reference = y[train].mean()
    target = np.pad(y[train]-reference, (0, x.shape[1]))
    beta = np.linalg.lstsq(design, target, rcond=None)[0]
    return reference + (x[test]-mean) @ beta


def block_errors(pos, truth, predictions):
    _, code, n = np.unique(pos, return_inverse=True, return_counts=True)
    return np.array([np.bincount(code, abs(truth-p))/n for p in predictions])


def refit(x, y, pos, train, test):
    blocks = [np.where(train & (pos == site))[0] for site in sorted(set(pos[train]))]
    rng = np.random.Generator(np.random.PCG64(5105))
    gains = []
    for _ in range(2000):
        sample = np.hstack([blocks[j] for j in rng.choice(len(blocks), len(blocks))])
        fits = [ridge(mat, y, sample, test) for mat in (x[:, :-1], x)]
        b, a = block_errors(pos[test], y[test], fits)
        gains.append((b-a)[rng.integers(len(a), size=len(a))].mean())
    return np.percentile(gains, [2.5, 50, 97.5])


def rho():
    ids, x, pos, segment, ret, temp, response, external = rho_inputs()
    train = np.isfinite(ret)
    expected = read(OUT / "rho/predicoes.csv")
    contrasts = read(OUT / "rho/contrastes.csv")
    metrics = read(OUT / "rho/desempenho.csv")
    panels = [("McKee", ret, pos), ("McKee_segmento", ret, segment),
              ("Roushar", response, pos), ("Temperatura", temp, pos),
              ("Transporte", np.where(train, ret, response), None)]
    reviewed = 0
    for panel, y, group in panels:
        test = external if group is None else np.isfinite(y)
        for model, features in (("dois_basais", x), ("somente_MEE", x[:, [0, 1, 4]])):
            predictions = np.full((3, len(y)), np.nan)
            folds = [(train, test)] if group is None else [
                (test & (group != g), test & (group == g)) for g in sorted(set(group[test]))]
            for learn, hold in folds:
                predictions[0, hold] = y[learn].mean()
                for j, matrix in enumerate((features[:, :-1], features), start=1):
                    predictions[j, hold] = ridge(matrix, y, learn, hold)
            mask = (panel, model)
            rows = [r for r in expected if (r["painel"], r["ajuste"]) == mask]
            if sorted(r["troca"] for r in rows) != list(ids[test]):
                raise ValueError(f"Cobertura divergente em {mask}")
            for row, i in zip(sorted(rows, key=lambda r: r["troca"]), np.where(test)[0]):
                if row["grupo"] != ("externo" if group is None else str(group[i])):
                    raise ValueError("Partição incorreta")
                compare(row, "posicao observado M0 B A", [pos[i], y[i], *predictions[:, i]])
            reviewed += len(rows)
            c, = (r for r in contrasts if (r["painel"], r["ajuste"]) == mask)
            errors = block_errors(pos[test], y[test], predictions[:, test])
            m, b, a = errors
            for name, prediction, loss in zip(("M0", "B", "A"), predictions, errors):
                metric, = (r for r in metrics if (r["painel"], r["ajuste"]) == mask and r["modelo"] == name)
                _, inverse, sizes = np.unique(pos[test], return_inverse=True, return_counts=True)
                rmse = np.sqrt(np.average((prediction[test]-y[test])**2, weights=1/sizes[inverse]))
                compare(metric, "mae rmse", [loss.mean(), rmse])
            rng = np.random.Generator(np.random.PCG64(4701))
            limits = np.percentile(rng.choice(b-a, (10000, len(a))).mean(axis=1), [2.5, 97.5])
            compare(c, "n posicoes particoes ganho_mae li95 ls95 M0_menos_A",
                    [len(rows), len(a), len(folds), (b-a).mean(), *limits, (m-a).mean()])
            if group is None:
                if model == "dois_basais":
                    print(f"Log2 <0 • treino {sum(ret[train] < 0)}/{sum(train)}, "
                          f"teste {sum(y[test] < 0)}/{sum(test)}, previsto em teste "
                          f"B {sum(predictions[1, test] < 0)}, A {sum(predictions[2, test] < 0)}")
                compare(c, "re_li re_med re_ls", refit(features, y, pos, train, test))
                print(f"RHO {model} • {train.sum()} treino, {len(rows)} teste em {len(a)} posições, "
                      f"ganho {(b-a).mean():.9f}, IC nominal [{limits[0]:.9f}, {limits[1]:.9f}]")
            if panel == "McKee_segmento" and model == "dois_basais":
                for _, hold in folds:
                    _, base, added = block_errors(pos[hold], y[hold], predictions[:, hold])
                    print(f"Segmento {segment[hold][0]} • {sum(hold)} trocas, posições={len(base)}, "
                          f"ganho {(base-added).mean():.9f}")
    if reviewed != len(expected) or len(contrasts) != len(panels)*2 or len(metrics) != len(contrasts)*3:
        raise ValueError("Linhas de RHO excedentes")
    print(f"RHO • {reviewed} linhas de predições, {len(metrics)} MAE/RMSE e {len(contrasts)} contrastes reproduzidos")


GENES = "IDUA RHO ARR3 GUSB HEXA CLN3 PPT1 TPP1".split()
LABELS = {
    "Bastonetes": ("retinal rod cell",), "Cones": ("retinal cone cell",),
    "Bipolares": ("retinal bipolar neuron", "ON-bipolar cell", "OFF-bipolar cell"),
    "Amácrinas": ("amacrine cell", "GABAergic amacrine cell", "glycinergic amacrine cell"),
    "Astrócitos": ("astrocyte",), "Endotélio": ("endothelial cell", "retinal blood vessel endothelial cell"),
    "Ganglionares": ("retinal ganglion cell",), "Glia de Müller": ("Mueller cell",),
    "Horizontais": ("retina horizontal cell",), "Macroglia": ("macroglial cell",),
    "Micróglia": ("microglial cell",),
}


def categorical(column):
    codes = column["codes"][:]
    if np.any(codes < 0):
        raise ValueError("Categoria ausente")
    return column["categories"].asstr()[:][codes]


def cell_counts(data):
    # Selecionar por símbolo, localizar as entradas comprimidas em blocos
    # e somar UMI em inteiros. Independente do mapeamento por Ensembl e do SciPy.
    symbols = categorical(data["var/feature_name"])
    x = data["X"]
    ptr = x["indptr"][:]
    if x.attrs["encoding-type"] != "csr_matrix" or np.any(np.diff(ptr) <= 0):
        raise ValueError("Formato ou biblioteca vazia")
    lookup = np.full(len(symbols), -1, dtype=np.int8)
    for i, gene in enumerate(GENES):
        col, = np.where(symbols == gene)[0]
        lookup[col] = i
    result = np.zeros((len(ptr)-1, 1+len(GENES)), dtype=np.int64)
    for start in range(0, len(result), 512):
        q = ptr[start:start+513]
        s = slice(q[0], q[-1])
        counts = x["data"][s]
        values = counts.astype(np.int64)
        if (values < 0).any() or not np.array_equal(values, counts):
            raise ValueError("Contagem UMI incompatível")
        result[start:start+len(q)-1, -1] = np.add.reduceat(values, q[:-1]-q[0])
        genes = lookup[x["indices"][s]]
        hits = np.where(genes >= 0)[0]
        cells = start + np.searchsorted(q[1:], hits + q[0], side="right")
        np.add.at(result, (cells, genes[hits]), values[hits])
    return result


def pools():
    cache = Path(os.getenv("IDUA_CACHE", ROOT.parent / "scratch/fase5/atlas"))
    groups = {}
    for m in read(ROOT / "expressao-genica/matrizes.csv"):
        path = cache / m["arquivo"]
        check_hash(path, m["sha256"])
        with h5py.File(path) as h:
            obs = h["obs"]
            if not obs["is_primary_data"][:].all() or set(categorical(obs["disease"])) != {"normal"}:
                raise ValueError("Dados secundários ou patológicos")
            donor = categorical(obs["donor_id"])
            area = categorical(obs["tissue"])
            types = categorical(obs["cell_type"])
            x = cell_counts(h.get("raw", h))
        if not (len(x) == len(types) == len(donor) == len(area) == int(m["celulas"])):
            raise ValueError("Dimensão incompatível")
        for name, labels in LABELS.items():
            eligible = np.isin(types, labels)
            for d in set(donor[eligible]):
                selected = eligible & (donor == d)
                for region in ("conjunto", "periferia"):
                    if region == "periferia":
                        selected &= area == "peripheral region of retina"
                    if selected.any():
                        groups.setdefault((m["geo"], region, name, d), []).append(x[selected])
    return {key: np.concatenate(blocks) for key, blocks in groups.items()}


def idua():
    groups = pools()
    results = {}
    for kind in ("classes", "contrastes"):
        rows = read(OUT / f"idua/{kind}.csv")
        results[kind] = {(r["estudo"], r["regiao"], r["classe"], int(r["minimo"]), r["gene"]): r
                         for r in rows}
        if len(results[kind]) != len(rows):
            raise ValueError(f"Duplicatas na tabela {kind}")
    counts = [len(t) for t in results.values()]
    for n in (20, 50):
        tables = {}
        for (study, region, name, donor), values in groups.items():
            if len(values) >= n:
                cpm = values[:, :-1].sum(axis=0) / values[:, -1].sum() * 1e6
                detected = (values[:, :-1] > 0).mean(axis=0) * 100
                tables.setdefault((study, region, name), {})[donor] = len(values), cpm, detected
        for (study, region, name), records in sorted(tables.items()):
            if len(records) < 2:
                continue
            size, concentrations, detections = zip(*records.values())
            ctrl = tables.get((study, region, "Bipolares"), {})
            matched = records.keys() & ctrl.keys()
            for i, gene in enumerate(GENES):
                key = study, region, name, n, gene
                values = np.array(concentrations)[:, i]
                compare(results["classes"].pop(key),
                        "celulas doadores com_sinal q25 cpm q75 pct_detectado",
                        [sum(size), len(values), np.count_nonzero(values),
                         *np.quantile(values, [.25, .5, .75]), np.median(np.array(detections)[:, i])])
                if name not in ("Cones", "Bastonetes") or len(matched) < 2:
                    continue
                pairs = np.array([(records[d][1][i], ctrl[d][1][i]) for d in matched])
                effects = np.log2(1 + pairs[:, 0]) - np.log2(1 + pairs[:, 1])
                compare(results["contrastes"].pop(key), "pares acima ambos_zero menor mediana maior",
                        [len(effects), sum(effects > 0), sum(~pairs.any(axis=1)),
                         min(effects), np.median(effects), max(effects)])
                if gene == "IDUA":
                    print(f"{study} {region} {name} ≥{n} • mediana {np.median(effects):.9f}, "
                          f"{sum(effects > 0)}/{len(effects)} positivos")
    if any(results.values()):
        raise ValueError("Linhas excedentes no atlas")
    print(f"Atlas • {counts[0]} resumos de classes e {counts[1]} contrastes reproduzidos")


if __name__ == "__main__":
    rho()
    idua()
