"""Replicação descritiva de RNA em quatro séries públicas. Ver protocolo RNA, versão 1."""
import argparse
import math
from statistics import mean, median

import numpy as np

import rna_sensibilidade as sensitivity
from rna_matrizes import (
    MAN, MARKERS, OUT, assignments, classify, cpm, inputs, quality, read_h5, read_hashing, reduce_rna, save
)

FILTERS = ("principal", "estrito")
GLIA = "Glia_de_Muller"
CLASSES = (GLIA, "Bastonetes", "Cones", "Total")
GENES = "CLRN1 STAT3 LDHA LDHB TXNIP GLUL RLBP1 GFAP IFITM3 RHO GNAT1".split()
MARK = sorted(set(sum(MARKERS.values(), [])))
ORGAN = sorted(set(MARK + GENES))
PANELS = {
    "suporte": "GLUL RLBP1 SLC1A3".split(),
    "ciclo": "MKI67 TOP2A CDK1 PCNA".split(),
    "neuronal": "DCX STMN2 ELAVL3 TUBB3".split(),
    "bipolar": "VSX1 GRM6 TRPM1 SCGN".split(),
}
STATE = sorted(set(sum(PANELS.values(), [])))
GROUPS = {"USH2A": ("4.10", "B7", "E11", "G8"), "USH1C": ("healthy-1", "USH1C-1")}
GLIAL = {"organoide": ("GFP", "ASCL1"), "retinosfera": ("GFP", "ASCL1"), "camundongo": ("mKate", "YAP5SA")}


def samples(accession, tags):
    """Mapeamento dos arquivos contra o manifesto GEO. Não inferir o grupo a partir de RNA."""
    if accession == "GSE290344":
        return [dict(estudo="USH2A", unidade=tag, grupo=tag.rsplit(".", 1)[0], tempo="D225") for tag in tags]
    number = int(accession[3:])
    if 9860785 <= number <= 9860791:
        design, arm, time = "USH1C", ("healthy-1" if number <= 9860788 else "USH1C-1"), "S35"
    elif number in (7864390, 7864392, 7864393, 7864394):
        design = "organoide" if number <= 7864392 else "retinosfera"
        arm = "ASCL1" if number in (7864390, 7864393) else "GFP"
        time = "~D5 pós-exposição" if design == "organoide" else "D8 pós-exposição segundo texto"
    elif 9555815 <= number <= 9555819:
        design, arm, time = "camundongo", ("mKate" if number <= 9555816 else "YAP5SA"), "D56 pós-exposição"
    else:
        raise ValueError(accession)
    return [dict(estudo=design, unidade=accession, grupo=arm, tempo=time)]


def aggregate(key, counts, totals):
    """Denominador = UMI de TODOS os genes nas células classificadas na classe."""
    labels = classify(cpm(counts[:, [ORGAN.index(g) for g in MARK]], totals[:, None]), MARK)
    rows, composition = [], []
    for label in list(MARKERS) + ["Nao_classificada", "Total"]:
        chosen = labels == label if label != "Total" else np.ones(len(labels), bool)
        n, lib = int(chosen.sum()), int(totals[chosen].sum())
        base = dict(key, classe=label, celulas=n, umi=lib,
                    fracao_celulas=n / len(totals), fracao_umi=lib / int(totals.sum()))
        composition.append(base)
        if label not in CLASSES or n < 20:
            continue
        for g in GENES:
            data = counts[chosen, ORGAN.index(g)]
            rows.append(dict(base, gene=g, contagem=int(data.sum()), detectadas=int((data > 0).sum()),
                             cpm=1e6 * int(data.sum()) / lib))
    return rows, composition, labels == GLIA


def ratio(a, b):
    """Razão log₂ das medianas com pseudocontagem apenas após aplicar pisos."""
    if min(len(a), len(b)) < 2 or min(median(a), median(b)) < 1:
        return None
    return math.log2((median(a) + 1) / (median(b) + 1))


def leave_one(a, b):
    return [v for j, arm in enumerate([a, b]) for i in range(len(arm))
            if (v := ratio(a[:i]+a[i+1:] if j == 0 else a, b[:i]+b[i+1:] if j == 1 else b)) is not None]


def contrast_rows(bulk):
    def med(values):
        return median(values) if values else ""
    for design, (ref, *clones) in GROUPS.items():
        for filt in FILTERS:
            part = [r for r in bulk if r["estudo"] == design and r["filtro"] == filt]
            for cell in CLASSES:
                for gene in GENES:
                    data = [r for r in part if r["classe"] == cell and r["gene"] == gene]
                    for clone in clones:
                        x, y = [[r for r in data if r["grupo"] == key] for key in (clone, ref)]
                        a, b = [[r["cpm"] for r in group] for group in (x, y)]
                        value, omitted = ratio(a, b), leave_one(a, b)
                        yield dict(estudo=design, grupo=clone, referencia=ref, filtro=filt, classe=cell, gene=gene,
                                   n_alt=len(a), n_ref=len(b), mediana_alt=med(a), mediana_ref=med(b),
                                   peso_umi_alt=med([r["fracao_umi"] for r in x]),
                                   peso_umi_ref=med([r["fracao_umi"] for r in y]),
                                   log2_razao=value if value is not None else "",
                                   omissoes_validas=len(omitted), minimo=min(omitted, default=""),
                                   maximo=max(omitted, default=""),
                                   estado="elegível" if value is not None else
                                   ("poucas unidades" if min(len(a), len(b)) < 2 else "piso CPM"))


def states(counts):
    flags = {key: (counts[:, [STATE.index(g) for g in genes]] > 0).sum(axis=1) >= 2
             for key, genes in PANELS.items()}
    flags["neuronal_suporte"] = flags["neuronal"] & flags["suporte"]
    flags["neuronal_sem_suporte"] = flags["neuronal"] & ~flags["suporte"]
    flags["neuronal_ciclo"] = flags["neuronal"] & flags["ciclo"]
    return flags


def state_rows(state_data):
    for design, (ref, arm) in GLIAL.items():
        for filt in FILTERS:
            group = [r for r in state_data if r["estudo"] == design and r["filtro"] == filt]
            for panel in dict.fromkeys(r["painel"] for r in group):
                a, b = [[100*r["positivas"]/r["celulas"] for r in group
                         if r["grupo"] == key and r["painel"] == panel] for key in (arm, ref)]
                yield dict(estudo=design, grupo=arm, referencia=ref, filtro=filt, painel=panel,
                           arquivos_expostos=len(a), arquivos_controle=len(b),
                           exposto_pct=mean(a), controle_pct=mean(b), contraste_pp=mean(a)-mean(b))


def analyze(accession, series, bulk, composition, state_data, audit, units, alt, depth):
    hashing = accession == "GSE290344"
    if hashing:
        genes, matrix, n, tags, hto = read_hashing()
    else:
        genes, matrix, n = read_h5(accession)
        accession, tags, hto = accession[:10], [], None
    mapping = samples(accession, tags)
    design = mapping[0]["estudo"]
    organoid = design in GROUPS
    x, lib, detected, mito, mt = reduce_rna(genes, matrix, ORGAN + ["SOX9", "VIM"] if organoid else STATE)
    for filt in FILTERS:
        strict = filt == "estrito"
        keep = quality(detected, lib, mito, hashing, strict)
        origin = assignments(hto, strict) if hashing else np.zeros(len(lib), dtype=int)
        abstain = int(np.sum(keep & (origin == -1)))
        audit.append(dict(geo=series, arquivo=accession, filtro=filt, entrada=n, genes_rna=len(genes),
                          genes_mt=mt, passou_rna=int(keep.sum()), excluidas_hto=abstain,
                          retidas=int(keep.sum()) - abstain))
        for i, sample in enumerate(mapping):
            selected = keep & (origin == i)
            key = dict(sample, filtro=filt)
            units.append(dict(key, geo=series, celulas=int(selected.sum()), umi=int(lib[selected].sum()),
                              mediana_genes=float(np.median(detected[selected])),
                              mediana_umi=float(np.median(lib[selected]))))
            if selected.sum() < 20:
                raise ValueError(f"Unidade não avaliável: {sample}")
            if organoid:
                results, proportions, glia = aggregate(key, x[selected], lib[selected])
                if not strict:
                    alt.extend(sensitivity.compare_labels(key, glia, np.all(x[selected, -2:] > 0, axis=1),
                                                          x[selected], lib[selected], ORGAN))
                bulk.extend(results)
                composition.extend(proportions)
            else:
                if not strict:
                    depth.extend(sensitivity.depth(key, x[selected], lib[selected], PANELS, STATE))
                for panel, flag in states(x[selected]).items():
                    state_data.append(dict(key, painel=panel, celulas=len(flag),
                                           positivas=int(flag.sum()), fracao=float(flag.mean())))


def main(fetch):
    records = inputs(fetch)
    bulk, composition, state_data, audit, units = [], [], [], [], []
    alt, depth = [], []
    for r in records:
        name = r["arquivo"]
        if name.endswith(".mtx.gz") or name.endswith(".h5"):
            print("Analisando", name, flush=True)
            analyze("GSE290344" if name.endswith(".mtx.gz") else name,
                    r["estudo"], bulk, composition, state_data, audit, units, alt, depth)
    if len(units) != 60 or len({(r["unidade"], r["filtro"]) for r in units}) != len(units):
        raise ValueError("Unidades não conferem")
    save(MAN / "rna_unidades.csv", units)
    save(OUT / "cobertura.csv", audit)
    save(OUT / "pseudobulk.csv", bulk)
    save(OUT / "composicao.csv", composition)
    save(OUT / "contrastes.csv", contrast_rows(bulk))
    save(OUT / "estados.csv", state_data)
    save(OUT / "estados_contrastes.csv", state_rows(state_data))
    save(OUT / "sox9_vim.csv", alt)
    save(OUT / "sox9_vim_contrastes.csv", sensitivity.alt_contrasts(alt, GROUPS, ratio))
    save(OUT / "profundidade.csv", depth)
    save(OUT / "profundidade_contrastes.csv", sensitivity.depth_compare(depth, GLIAL))
    save(OUT / "yap_omissoes.csv", sensitivity.omit_file(state_data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--obter", action="store_true", help="Preencher entradas públicas ausentes")
    main(parser.parse_args().obter)
