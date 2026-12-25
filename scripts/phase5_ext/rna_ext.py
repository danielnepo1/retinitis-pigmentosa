"""Descriptive replication of RNA in four public series. See RNA protocol, version 1."""
import argparse
import math
from statistics import mean, median

import numpy as np

import rna_sensitivity as sensitivity
from rna_matrices import (
    MAN, MARKERS, OUT, assignments, classify, cpm, inputs, quality, read_h5, read_hashing, reduce_rna, save
)

FILTERS = ('primary', 'strict')
GLIA = "Glia_de_Muller"
CLASSES = (GLIA, "Rods", "Cones", "Total")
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
    """Mapping of files against the GEO manifest. Do not infer the group from RNA."""
    if accession == "GSE290344":
        return [dict(study="USH2A", unit=tag, group=tag.rsplit(".", 1)[0], time="D225") for tag in tags]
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
    return [dict(study=design, unit=accession, group=arm, time=time)]


def aggregate(key, counts, totals):
    """Denominer = IMU of ALL genes in cells classified in class."""
    labels = classify(cpm(counts[:, [ORGAN.index(g) for g in MARK]], totals[:, None]), MARK)
    rows, composition = [], []
    for label in list(MARKERS) + ["Nao_classificada", "Total"]:
        chosen = labels == label if label != "Total" else np.ones(len(labels), bool)
        n, lib = int(chosen.sum()), int(totals[chosen].sum())
        base = dict(key, **{"class": label}, cells=n, umi=lib,
                    fraction_cells=n / len(totals), fraction_umi=lib / int(totals.sum()))
        composition.append(base)
        if label not in CLASSES or n < 20:
            continue
        for g in GENES:
            data = counts[chosen, ORGAN.index(g)]
            rows.append(dict(base, gene=g, count=int(data.sum()), detected=int((data > 0).sum()),
                             cpm=1e6 * int(data.sum()) / lib))
    return rows, composition, labels == GLIA


def ratio(a, b):
    """Log2 ratio of medians with pseudocounting only after applying floors."""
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
            part = [r for r in bulk if r['study'] == design and r['filter'] == filt]
            for cell in CLASSES:
                for gene in GENES:
                    data = [r for r in part if r['class'] == cell and r["gene"] == gene]
                    for clone in clones:
                        x, y = [[r for r in data if r['group'] == key] for key in (clone, ref)]
                        a, b = [[r["cpm"] for r in group] for group in (x, y)]
                        value, omitted = ratio(a, b), leave_one(a, b)
                        yield dict(study=design, group=clone, reference=ref, filter=filt, **{"class": cell}, gene=gene,
                                   n_alt=len(a), n_ref=len(b), median_alt=med(a), median_ref=med(b),
                                   weight_umi_alt=med([r['fraction_umi'] for r in x]),
                                   weight_umi_ref=med([r['fraction_umi'] for r in y]),
                                   log2_ratio=value if value is not None else "",
                                   omissions_valid=len(omitted), minimum=min(omitted, default=""),
                                   maximum=max(omitted, default=""),
                                   status="elegível" if value is not None else
                                   ("poucas unidades" if min(len(a), len(b)) < 2 else "piso CPM"))


def states(counts):
    flags = {key: (counts[:, [STATE.index(g) for g in genes]] > 0).sum(axis=1) >= 2
             for key, genes in PANELS.items()}
    flags["neuronal_support"] = flags["neuronal"] & flags["suporte"]
    flags["neuronal_without_support"] = flags["neuronal"] & ~flags["suporte"]
    flags["neuronal_ciclo"] = flags["neuronal"] & flags["ciclo"]
    return flags


def state_rows(state_data):
    for design, (ref, arm) in GLIAL.items():
        for filt in FILTERS:
            group = [r for r in state_data if r['study'] == design and r['filter'] == filt]
            for panel in dict.fromkeys(r['dashboard'] for r in group):
                a, b = [[100*r['positive']/r['cells'] for r in group
                         if r['group'] == key and r['dashboard'] == panel] for key in (arm, ref)]
                yield dict(study=design, group=arm, reference=ref, filter=filt, dashboard=panel,
                           files_exposed=len(a), files_control=len(b),
                           exposed_pct=mean(a), control_pct=mean(b), contrast_pp=mean(a)-mean(b))


def analyze(accession, series, bulk, composition, state_data, audit, units, alt, depth):
    hashing = accession == "GSE290344"
    if hashing:
        genes, matrix, n, tags, hto = read_hashing()
    else:
        genes, matrix, n = read_h5(accession)
        accession, tags, hto = accession[:10], [], None
    mapping = samples(accession, tags)
    design = mapping[0]['study']
    organoid = design in GROUPS
    x, lib, detected, mito, mt = reduce_rna(genes, matrix, ORGAN + ["SOX9", "VIM"] if organoid else STATE)
    for filt in FILTERS:
        strict = filt == 'strict'
        keep = quality(detected, lib, mito, hashing, strict)
        origin = assignments(hto, strict) if hashing else np.zeros(len(lib), dtype=int)
        abstain = int(np.sum(keep & (origin == -1)))
        audit.append(dict(geo=series, file=accession, filter=filt, input=n, genes_rna=len(genes),
                          genes_mt=mt, passed_rna=int(keep.sum()), excluded_hto=abstain,
                          retained=int(keep.sum()) - abstain))
        for i, sample in enumerate(mapping):
            selected = keep & (origin == i)
            key = dict(sample, filter=filt)
            units.append(dict(key, geo=series, cells=int(selected.sum()), umi=int(lib[selected].sum()),
                              median_genes=float(np.median(detected[selected])),
                              median_umi=float(np.median(lib[selected]))))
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
                    state_data.append(dict(key, dashboard=panel, cells=len(flag),
                                           positive=int(flag.sum()), fraction=float(flag.mean())))


def main(fetch):
    records = inputs(fetch)
    bulk, composition, state_data, audit, units = [], [], [], [], []
    alt, depth = [], []
    for r in records:
        name = r['file']
        if name.endswith(".mtx.gz") or name.endswith(".h5"):
            print("Analisando", name, flush=True)
            analyze("GSE290344" if name.endswith(".mtx.gz") else name,
                    r['study'], bulk, composition, state_data, audit, units, alt, depth)
    if len(units) != 60 or len({(r['unit'], r['filter']) for r in units}) != len(units):
        raise ValueError("Units do not check")
    save(MAN / 'rna_units.csv', units)
    save(OUT / 'coverage.csv', audit)
    save(OUT / 'pseudobulk.csv', bulk)
    save(OUT / 'composition.csv', composition)
    save(OUT / 'contrasts.csv', contrast_rows(bulk))
    save(OUT / 'states.csv', state_data)
    save(OUT / 'states_contrasts.csv', state_rows(state_data))
    save(OUT / 'sox9_vim.csv', alt)
    save(OUT / 'sox9_vim_contrasts.csv', sensitivity.alt_contrasts(alt, GROUPS, ratio))
    save(OUT / 'depth.csv', depth)
    save(OUT / 'depth_contrasts.csv', sensitivity.depth_compare(depth, GLIAL))
    save(OUT / 'yap_omissions.csv', sensitivity.omit_file(state_data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", "--obter", dest="obter", action="store_true", help="Fill in missing public entries")
    main(parser.parse_args().obter)
