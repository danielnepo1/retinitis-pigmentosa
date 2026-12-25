"""Lyssome RNA in healthy human retina, with no individual outputs."""
import argparse
import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np

from scripts.phase4.rho_data import BASE, read, write

# Historical modules import their neighbors as first-level modules.
sys.path.insert(0, str(BASE/"scripts"))
from expression import CLASSES, count_matrix, labels
import matrices

OUT = BASE/'results/phase5/idua'
CACHE = Path(os.getenv("IDUA_CACHE", BASE.parent/"scratch/fase5/atlas"))
GENES = dict(IDUA="ENSG00000127415", GUSB="ENSG00000169919", HEXA="ENSG00000213614",
             CLN3="ENSG00000188603", PPT1="ENSG00000131238", TPP1="ENSG00000166340",
             RHO="ENSG00000163914", ARR3="ENSG00000120500")


def summaries(file, meta):
    with h5py.File(file) as h:
        obs = h["obs"]
        if set(labels(obs["disease"])) != {"normal"} or not obs["is_primary_data"][:].all():
            raise ValueError("Cells out of scope")
        donor = labels(obs["donor_id"])
        area = labels(obs["tissue"])
        cells = np.array([CLASSES[c] for c in labels(obs["cell_type"])])
        mat, mapping = count_matrix(h)
        symbols = labels(h.get("raw", h)["var"]["feature_name"])
        if mat.shape != (int(meta['cells']), len(mapping)):
            raise ValueError("Incompatible dimensions")
        cols = [mapping[key] for key in GENES.values()]
        if list(symbols[cols]) != list(GENES):
            raise ValueError("Incompatible symbol or reference")
        total = np.asarray(mat.sum(axis=1, dtype=np.float64)).ravel()
        counts = mat[:, cols].toarray().astype(float)
    for name, mask in [('set', np.ones(len(cells), bool)),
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
        meta = dict(study=geo, region=region, **{"class": cell}, minimum=cutoff)
        n, cpm, detected = zip(*group.values())
        quartiles = np.percentile(cpm, [25,50,75], axis=0)
        for j, gene in enumerate(GENES):
            levels.append(dict(**meta, gene=gene, cells=sum(n), donors=len(group),
                with_signal=int((np.array(cpm)[:,j]>0).sum()), q25=quartiles[0,j],
                cpm=quartiles[1,j], q75=quartiles[2,j], pct_detected=np.median(detected,axis=0)[j]))
        if cell not in {"Rods", "Cones"}:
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
            comparisons.append(dict(**meta, gene=gene, pairs=len(pairs), above=int((values>0).sum()),
                both_zero=int(((a[:,j]==0) & (b[:,j]==0)).sum()), lower=min(values),
                median=np.median(values), greater=max(values)))
    return levels, comparisons


def run(fetch=False, pilot=False):
    sources = read(matrices.MATRIZES)
    if len(sources) != 7 or len(set(s["sha256"] for s in sources)) != 7:
        raise ValueError("Unexpected CELLxGENE Manifesto")
    CACHE.mkdir(exist_ok=True, parents=True)
    matrices.CACHE = CACHE
    groups, coverage = {}, []
    for meta in sources[:1] if pilot else sources:
        file = CACHE/meta['file']
        if fetch:
            matrices.obter(meta)
        with file.open("rb") as fh:
            if hashlib.file_digest(fh, "sha256").hexdigest() != meta["sha256"]:
                raise ValueError(f"Hash incorreto em {file.name}")
        block = dict(summaries(file, meta))
        if groups.keys() & block.keys():
            raise ValueError("Same drive in different files")
        groups.update(block)
        included = [row[0] for key, row in block.items() if key[1] == 'set']
        if sum(included) != int(meta['cells']):
            raise ValueError("Diverging count")
        coverage.append(dict(file=file.name, study=meta["geo"], cells=sum(included),
                             groups=len(included), genes=len(GENES), sha256=meta["sha256"]))
    if pilot:
        print(coverage[0])
        return
    levels, comparisons = [], []
    for cutoff in (20, 50):
        cells, pairs = aggregate(groups, cutoff)
        levels.extend(cells)
        comparisons.extend(pairs)
    write(OUT/'coverage.csv', coverage)
    write(OUT/'classes.csv', levels)
    write(OUT/'contrasts.csv', comparisons)
    print('Cells',sum(r['cells'] for r in coverage), 'gene groups × class',len(levels),
          "contrastes",len(comparisons))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", "--obter", dest="obter", action="store_true")
    parser.add_argument("--pilot", "--piloto", dest="piloto", action="store_true")
    args = parser.parse_args()
    run(args.obter, args.piloto)
