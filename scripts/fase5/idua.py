"""RNA lisossomal em retina humana saudável, sem saídas individuais."""
import argparse
import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np

from scripts.fase4.rho_dados import BASE, read, write

# Os módulos históricos importam seus vizinhos como módulos de primeiro nível.
sys.path.insert(0, str(BASE/"scripts"))
from expressao import CLASSES, count_matrix, labels
import matrizes

OUT = BASE/"resultados/fase5/idua"
CACHE = Path(os.getenv("IDUA_CACHE", BASE.parent/"scratch/fase5/atlas"))
GENES = dict(IDUA="ENSG00000127415", GUSB="ENSG00000169919", HEXA="ENSG00000213614",
             CLN3="ENSG00000188603", PPT1="ENSG00000131238", TPP1="ENSG00000166340",
             RHO="ENSG00000163914", ARR3="ENSG00000120500")


def summaries(file, meta):
    with h5py.File(file) as h:
        obs = h["obs"]
        if set(labels(obs["disease"])) != {"normal"} or not obs["is_primary_data"][:].all():
            raise ValueError("Células fora do escopo")
        donor = labels(obs["donor_id"])
        area = labels(obs["tissue"])
        cells = np.array([CLASSES[c] for c in labels(obs["cell_type"])])
        mat, mapping = count_matrix(h)
        symbols = labels(h.get("raw", h)["var"]["feature_name"])
        if mat.shape != (int(meta["celulas"]), len(mapping)):
            raise ValueError("Dimensões incompatíveis")
        cols = [mapping[key] for key in GENES.values()]
        if list(symbols[cols]) != list(GENES):
            raise ValueError("Símbolo ou referência incompatível")
        total = np.asarray(mat.sum(axis=1, dtype=np.float64)).ravel()
        counts = mat[:, cols].toarray().astype(float)
    for name, mask in [("conjunto", np.ones(len(cells), bool)),
                       ("periferia", area == "peripheral region of retina")]:
        for cell in sorted(set(cells)):
            for d in sorted(set(donor)):
                idx = (cells == cell) & (donor == d) & mask
                if idx.any():
                    yield (meta["geo"], name, cell, d), (int(idx.sum()), total[idx].sum(),
                        counts[idx].sum(axis=0), (counts[idx] > 0).sum(axis=0))


def aggregate(groups, cutoff):
    levels, comparisons = [], []
    eligible = defaultdict(dict)
    for (geo, region, cell, donor), (n, total, counts, positive) in groups.items():
        if n >= cutoff and total > 0:
            eligible[geo, region, cell][donor] = (n, counts * 1e6/total, 100*positive/n)
    for (geo, region, cell), group in sorted(eligible.items()):
        if len(group) < 2:
            continue
        meta = dict(estudo=geo, regiao=region, classe=cell, minimo=cutoff)
        n, cpm, detected = zip(*group.values())
        quartiles = np.percentile(cpm, [25,50,75], axis=0)
        for j, gene in enumerate(GENES):
            levels.append(dict(**meta, gene=gene, celulas=sum(n), doadores=len(group),
                com_sinal=int((np.array(cpm)[:,j]>0).sum()), q25=quartiles[0,j],
                cpm=quartiles[1,j], q75=quartiles[2,j], pct_detectado=np.median(detected,axis=0)[j]))
        if cell not in {"Bastonetes", "Cones"}:
            continue
        controls = eligible.get((geo, region, "Bipolares"), {})
        pairs = sorted(group.keys() & controls.keys())
        if len(pairs) < 2:
            continue
        a = np.stack([group[d][1] for d in pairs])
        b = np.stack([controls[d][1] for d in pairs])
        diff = np.log2((a+1)/(b+1))
        for j, gene in enumerate(GENES):
            values = diff[:, j]
            comparisons.append(dict(**meta, gene=gene, pares=len(pairs), acima=int((values>0).sum()),
                ambos_zero=int(((a[:,j]==0) & (b[:,j]==0)).sum()), menor=min(values),
                mediana=np.median(values), maior=max(values)))
    return levels, comparisons


def run(fetch=False, pilot=False):
    sources = read(matrizes.MATRIZES)
    if len(sources) != 7 or len(set(s["sha256"] for s in sources)) != 7:
        raise ValueError("Manifesto CELLxGENE inesperado")
    CACHE.mkdir(exist_ok=True, parents=True)
    matrizes.CACHE = CACHE
    groups, coverage = {}, []
    for meta in sources[:1] if pilot else sources:
        file = CACHE/meta["arquivo"]
        if fetch:
            matrizes.obter(meta)
        with file.open("rb") as fh:
            if hashlib.file_digest(fh, "sha256").hexdigest() != meta["sha256"]:
                raise ValueError(f"Hash incorreto em {file.name}")
        block = dict(summaries(file, meta))
        if groups.keys() & block.keys():
            raise ValueError("Mesma unidade em arquivos diferentes")
        groups.update(block)
        included = [row[0] for key, row in block.items() if key[1] == "conjunto"]
        if sum(included) != int(meta["celulas"]):
            raise ValueError("Contagem divergente")
        coverage.append(dict(arquivo=file.name, estudo=meta["geo"], celulas=sum(included),
                             grupos=len(included), genes=len(GENES), sha256=meta["sha256"]))
    if pilot:
        print(coverage[0])
        return
    levels, comparisons = [], []
    for cutoff in (20, 50):
        cells, pairs = aggregate(groups, cutoff)
        levels.extend(cells)
        comparisons.extend(pairs)
    write(OUT/"cobertura.csv", coverage)
    write(OUT/"classes.csv", levels)
    write(OUT/"contrastes.csv", comparisons)
    print("Células",sum(r["celulas"] for r in coverage), "grupos gene × classe",len(levels),
          "contrastes",len(comparisons))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--obter", action="store_true")
    parser.add_argument("--piloto", action="store_true")
    args = parser.parse_args()
    run(args.obter, args.piloto)
