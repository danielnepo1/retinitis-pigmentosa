"""Matrix 3 · stability of RNA contrasts, without inferring tissue function."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

from retina_english import source
ROOT = source()
CONTRASTS = "resultados/fase5_ext/liso/contrastes.csv"
REGIONS = "resultados/fase5_ext/liso/regioes.csv"
POOLS = "resultados/fase5/glia/organoides_pseudobulk.csv"
ORGANOIDS = "resultados/fase5_ext/rna/pseudobulk.csv"
SELECTION = "resultados/fase5_ext/rna/sox9_vim.csv"
HASHES = {
    CONTRASTS: "52bb85246e36d6083be37b500d95904ea9da967daef37e91f8ae1f94c3cd278f",
    REGIONS: "409058f039387c96b27f2b141dbffb16a755ce4e162e0de310dd9f8fbef50cea",
    POOLS: "b18b6dade27df901cab9b85cc4dc9b4de458fa463d6e4abd506bc96fa4fd49f9",
    ORGANOIDS: "c5c5e7cfe7369a2a8ab529ae5422eb82cdc04474d1e5e435a5f1514405494ec4",
    SELECTION: "6138c23407c06650ccd3f1ba6db4ab38b38fe5d9bb4bde2c3ab199faca3295dc",
}
GEO_SHA256 = "dee10ef4d89da59889cc273582fa8f9aa0d1886a38af357dd403d7a293d713e2"
# Played by raw_omissions(GSE220155_RAW.tar). Only totals
# (n of permitted omissions, positive contrasts, negative contrasts).
IDUA_OMISSIONS = {(20, 1.0): (4, 2, 2), (50, 1.0): (0, 0, 0), (20, 0.1): (4, 2, 2)}
CONTROLS = {"USH2A": "4.10", "USH1C": "healthy-1"}
GENES = ("CLRN1", "STAT3")


def _read(name):
    data = (ROOT / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Tabela de tecido divergente: {name}")
    return csv.DictReader(io.StringIO(data.decode("utf-8")))


def raw_omissions(path):
    """Recalculate the totals of the public local file. No individual pair leaves the function."""
    from scripts.phase5_ext import lysosome_rpe as liso

    path = Path(path)
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != GEO_SHA256:
            raise ValueError("GSE220155 does not correspond to the fixed edition.")
    samples, _ = liso.ler_tar(path)
    results = {}
    for minimum, pseudo in liso.CENARIOS:
        pairs = liso.pares_elegiveis(samples, minimum)
        contrasts = []
        if len(pairs) >= 4:
            for i in range(len(pairs)):
                aggregate = liso.contraste(pairs[:i] + pairs[i + 1 :], "IDUA", pseudo)
                contrasts.append(aggregate["mediana_log2_macula_periferia"])
        results[minimum, pseudo] = (
            len(contrasts),
            sum(v > 0 for v in contrasts),
            sum(v < 0 for v in contrasts),
        )
    return results


def _idua():
    medians = {
        (int(row["minimo_nucleos"]), row["regiao"]): float(row["mediana_cpm"])
        for row in _read(REGIONS)
        if row["gene"] == "IDUA"
    }
    out = []
    for row in _read(CONTRASTS):
        if row["gene"] != "IDUA":
            continue
        minimum, pseudo = int(row["minimo_nucleos"]), float(row["pseudocontagem_cpm"])
        total, positive, negative = IDUA_OMISSIONS[minimum, pseudo]
        n = int(row["pares"])
        if n < 3 or total != (n if n > 3 else 0) or positive + negative > total:
            raise ValueError("Paired coverage incompatible with omissions.")
        out.append(
            dict(
                minimum_nuclei=minimum,
                pseudocount=pseudo,
                pairs=n,
                bilateral=int(row["pares_deteccao_bilateral"]),
                macula_cpm=medians[minimum, "macula"],
                temporal_cpm=medians[minimum, "periferia_temporal"],
                paired_log2=float(row["mediana_log2_macula_periferia"]),
                omission_total=total,
                omission_positive=positive,
                omission_negative=negative,
            )
        )
    return out


def _contrast(affected, controls, minimum):
    if min(len(affected), len(controls)) < minimum:
        return None
    x, y = median(affected), median(controls)
    if min(x, y) < 1:
        return None
    return math.log2((x + 1) / (y + 1))


def _pools():
    pools = defaultdict(dict)
    for row in _read(POOLS):
        if row["gene"] not in GENES or row["classe"] != "Glia_de_Muller":
            continue
        key = row["etiologia"], int(row["dia"]), row["anotacao"], row["gene"]
        if row["condicao"] in pools[key]:
            raise ValueError("Double-glylled Pool.")
        pools[key][row["condicao"]] = (
            int(row["celulas"]),
            1e6 * int(row["contagem"]) / int(row["biblioteca"]),
        )
    out = []
    for (study, day, annotation, gene), sides in sorted(pools.items()):
        n_a, a = sides["afetada"]
        n_c, c = sides["controle"]
        ratio = _contrast([a], [c], 1) if min(n_a, n_c) >= 20 else None
        out.append(
            dict(
                study=study,
                stage=f"D{day}",
                annotation=annotation,
                gene=gene,
                cells=[n_a, n_c],
                cpm=[a, c],
                eligible=ratio is not None,
                log2_ratio=ratio,
            )
        )
    return out


def _omit_one(a, c):
    """We are out of line, without publishing indexes or confusing omissions with replicas."""
    changes = []
    for side in (a, c):
        for i in range(len(side)):
            remaining = side[:i] + side[i + 1 :]
            ratio = _contrast(remaining, c, 2) if side is a else _contrast(a, remaining, 2)
            if ratio is not None:
                changes.append(ratio)
    return len(changes), min(changes, default=None), max(changes, default=None)


def _organoids():
    pooled = defaultdict(lambda: defaultdict(dict))
    for source in (ORGANOIDS, SELECTION):
        for row in _read(source):
            if row["gene"] not in GENES:
                continue
            if source == ORGANOIDS:
                if row["classe"] != "Glia_de_Muller" or int(row["celulas"]) < 20:
                    continue
                annotation = row["filtro"]
            else:
                if row["filtro"] != "principal" or int(row["n_sox9_vim"]) < 20:
                    continue
                annotation = "SOX9/VIM"
            key = row["estudo"], row["tempo"], row["gene"], annotation
            group = pooled[key][row["grupo"]]
            if row["unidade"] in group:
                raise ValueError("Duplicate organoid in the same selection.")
            group[row["unidade"]] = 1e6 * int(row["contagem"]) / int(row["umi"])
    out = []
    for (study, stage, gene, annotation), groups in sorted(pooled.items()):
        controls = CONTROLS[study]
        c = list(groups[controls].values())
        for group in sorted(set(groups) - {controls}):
            a = list(groups[group].values())
            ratio = _contrast(a, c, 2)
            count, low, high = _omit_one(a, c) if ratio is not None else (0, None, None)
            out.append(
                dict(
                    study=study,
                    stage=stage,
                    group=group,
                    gene=gene,
                    annotation=annotation,
                    organoids=[len(a), len(c)],
                    log2_ratio=ratio,
                    omissions=count,
                    low=low,
                    high=high,
                )
            )
    return out


def report():
    return dict(
        fidelity="F2",
        unit="CPM e log₂ da razão",
        calibrated=False,
        summary="A direção de IDUA muda com o mínimo de núcleos. Em glia putativa, CLRN1 depende do estágio em RPGR e da seleção de células em G8.",
        limitations=[
            "Os contrastes descrevem RNA. Faltam leituras funcionais emparelhadas de suporte glial, atividade de IDUA e fluxo lisossomal.",
            "Cada condição de RPGR e PRPF31 tem um pool por estágio. Estágios não formam uma trajetória individual.",
            "Os subclones USH2A compartilham controles. Em USH1C, condição e linhagem se confundem. Omissões medem sensibilidade, sem intervalo de confiança.",
            "EPR humano e organoides pertencem a estudos distintos. Não há vínculo por doador, tecido ou tempo com as séries de energia.",
        ],
        sources=HASHES,
        geo_sha256=GEO_SHA256,
        idua=_idua(),
        glia=_pools(),
        omissions=_organoids(),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, help="Checks total omissions with local GSE220155_RAW.tar"
    )
    args = parser.parse_args()
    if args.source and raw_omissions(args.source) != IDUA_OMISSIONS:
        parser.error("Omissões divergentes do agregado versionado.")
    print(json.dumps(report(), ensure_ascii=False, indent=2, allow_nan=False))
