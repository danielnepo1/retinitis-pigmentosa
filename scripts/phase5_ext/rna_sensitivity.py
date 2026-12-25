"""Diagnostics specified after reading the first results, I adhere to the protocol."""
from statistics import mean, median

import numpy as np
from scipy.special import gammaln


def two_or_more(matrix, totals, m=2000):
    """Probability to detect >=2 genes of the panel after sampling of m IMT without replacement."""
    counts = np.asarray(matrix, dtype=np.int64)
    n = np.asarray(totals, dtype=np.int64)
    outside = n - counts.sum(axis=1)
    if m < 1 or np.any(n < m) or np.any(outside < 0) or np.any(counts < 0):
        raise ValueError("Sampling incompatible with total IMU")

    def subset(size):
        # P(sample only of the molecules 'size') = comb(size,m) / comb(n,m)
        ok = size >= m
        s = np.maximum(size, m)
        return np.where(ok, np.exp(gammaln(s+1) - gammaln(s-m+1) +
                                   gammaln(n-m+1) - gammaln(n+1)), 0)

    # Sum of events 'at most the j gene 'counts the empty event k times.
    p = 1 - sum(subset(outside + v) for v in counts.T) + (counts.shape[1]-1) * subset(outside)
    p[(counts > 0).sum(axis=1) < 2] = 0
    if (p < -1e-8).any() or (p > 1+1e-8).any():
        raise ArithmeticError("Invalid probability")
    return np.clip(p, 0, 1)


def depth(key, counts, totals, panels, state):
    keep = totals >= 2000
    if keep.sum() < 20:
        raise ValueError('No cover in depth test')
    for label, genes in panels.items():
        values = counts[keep][:, [state.index(g) for g in genes]]
        yield dict(key, dashboard=label, cells=int(keep.sum()),
                   observed_pct=float(100*((values > 0).sum(axis=1) >= 2).mean()),
                   expected_pct=float(100*two_or_more(values, totals[keep]).mean()))


def depth_compare(data, groups):
    for design, (ref, arm) in groups.items():
        block = [r for r in data if r['study'] == design]
        for panel in dict.fromkeys(r['dashboard'] for r in block):
            for metric in ('observed_pct', 'expected_pct'):
                a, b = [[r[metric] for r in block if r['dashboard'] == panel and r['group'] == g]
                        for g in (arm, ref)]
                yield dict(study=design, dashboard=panel, measure=metric,
                           exposed_pct=mean(a), control_pct=mean(b), contrast_pp=mean(a)-mean(b))


def compare_labels(key, standard, alternate, counts, totals, genes):
    for gene in ("CLRN1", "STAT3"):
        lib = int(totals[alternate].sum())
        value = int(counts[alternate, genes.index(gene)].sum())
        intersection = int((standard & alternate).sum())
        union = int((standard | alternate).sum())
        yield dict(key, gene=gene, n_dashboard=int(standard.sum()), n_sox9_vim=int(alternate.sum()),
                   intersection=intersection, union=union, jaccard=intersection/union if union else "",
                   umi=lib, count=value, cpm=1e6*value/lib if alternate.sum() >= 20 else "")


def alt_contrasts(data, groups, ratio):
    for design, (ref, *arms) in groups.items():
        for gene in ("CLRN1", "STAT3"):
            block = [r for r in data if r['study'] == design and r["gene"] == gene and r["cpm"] != ""]
            for arm in arms:
                a, b = [[r["cpm"] for r in block if r['group'] == g] for g in (arm, ref)]
                yield dict(study=design, group=arm, gene=gene, n_alt=len(a), n_ref=len(b),
                           median_alt=median(a) if a else "", median_ref=median(b) if b else "",
                           log2_ratio=ratio(a, b))


def omit_file(states):
    mouse = [r for r in states if r['study'] == "camundongo" and r['filter'] == 'primary']
    for panel in dict.fromkeys(r['dashboard'] for r in mouse):
        block = [r for r in mouse if r['dashboard'] == panel]
        for drop in block:
            a, b = [[100*r['fraction'] for r in block if r != drop and r['group'] == g]
                    for g in ("YAP5SA", "mKate")]
            yield dict(dashboard=panel, file_omitted=drop['unit'], contrast_pp=mean(a)-mean(b))
