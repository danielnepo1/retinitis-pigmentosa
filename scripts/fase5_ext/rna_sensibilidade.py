"""Diagnósticos especificados depois da leitura dos primeiros resultados, adendo ao protocolo."""
from statistics import mean, median

import numpy as np
from scipy.special import gammaln


def two_or_more(matrix, totals, m=2000):
    """Probabilidade de detectar >=2 genes do painel após amostragem de m UMI sem reposição."""
    counts = np.asarray(matrix, dtype=np.int64)
    n = np.asarray(totals, dtype=np.int64)
    outside = n - counts.sum(axis=1)
    if m < 1 or np.any(n < m) or np.any(outside < 0) or np.any(counts < 0):
        raise ValueError("Amostragem incompatível com o total de UMI")

    def subset(size):
        # P(amostrar só das 'size' moléculas) = comb(size,m) / comb(n,m)
        ok = size >= m
        s = np.maximum(size, m)
        return np.where(ok, np.exp(gammaln(s+1) - gammaln(s-m+1) +
                                   gammaln(n-m+1) - gammaln(n+1)), 0)

    # Soma dos eventos 'no máximo o gene j' conta o evento vazio k vezes.
    p = 1 - sum(subset(outside + v) for v in counts.T) + (counts.shape[1]-1) * subset(outside)
    p[(counts > 0).sum(axis=1) < 2] = 0
    if (p < -1e-8).any() or (p > 1+1e-8).any():
        raise ArithmeticError("Probabilidade inválida")
    return np.clip(p, 0, 1)


def depth(key, counts, totals, panels, state):
    keep = totals >= 2000
    if keep.sum() < 20:
        raise ValueError("Sem cobertura no teste de profundidade")
    for label, genes in panels.items():
        values = counts[keep][:, [state.index(g) for g in genes]]
        yield dict(key, painel=label, celulas=int(keep.sum()),
                   observado_pct=float(100*((values > 0).sum(axis=1) >= 2).mean()),
                   esperado_pct=float(100*two_or_more(values, totals[keep]).mean()))


def depth_compare(data, groups):
    for design, (ref, arm) in groups.items():
        block = [r for r in data if r["estudo"] == design]
        for panel in dict.fromkeys(r["painel"] for r in block):
            for metric in ("observado_pct", "esperado_pct"):
                a, b = [[r[metric] for r in block if r["painel"] == panel and r["grupo"] == g]
                        for g in (arm, ref)]
                yield dict(estudo=design, painel=panel, medida=metric,
                           exposto_pct=mean(a), controle_pct=mean(b), contraste_pp=mean(a)-mean(b))


def compare_labels(key, standard, alternate, counts, totals, genes):
    for gene in ("CLRN1", "STAT3"):
        lib = int(totals[alternate].sum())
        value = int(counts[alternate, genes.index(gene)].sum())
        intersection = int((standard & alternate).sum())
        union = int((standard | alternate).sum())
        yield dict(key, gene=gene, n_painel=int(standard.sum()), n_sox9_vim=int(alternate.sum()),
                   intersecao=intersection, uniao=union, jaccard=intersection/union if union else "",
                   umi=lib, contagem=value, cpm=1e6*value/lib if alternate.sum() >= 20 else "")


def alt_contrasts(data, groups, ratio):
    for design, (ref, *arms) in groups.items():
        for gene in ("CLRN1", "STAT3"):
            block = [r for r in data if r["estudo"] == design and r["gene"] == gene and r["cpm"] != ""]
            for arm in arms:
                a, b = [[r["cpm"] for r in block if r["grupo"] == g] for g in (arm, ref)]
                yield dict(estudo=design, grupo=arm, gene=gene, n_alt=len(a), n_ref=len(b),
                           mediana_alt=median(a) if a else "", mediana_ref=median(b) if b else "",
                           log2_razao=ratio(a, b))


def omit_file(states):
    mouse = [r for r in states if r["estudo"] == "camundongo" and r["filtro"] == "principal"]
    for panel in dict.fromkeys(r["painel"] for r in mouse):
        block = [r for r in mouse if r["painel"] == panel]
        for drop in block:
            a, b = [[100*r["fracao"] for r in block if r != drop and r["grupo"] == g]
                    for g in ("YAP5SA", "mKate")]
            yield dict(painel=panel, arquivo_omitido=drop["unidade"], contraste_pp=mean(a)-mean(b))
