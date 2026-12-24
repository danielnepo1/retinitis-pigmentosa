"""Transferência exploratória de respostas de superfície. Executar como módulo."""
import re
import numpy as np
from scripts.fase4.rho_dados import BASE, CACHE, collapse, old, read, verified_inputs, write
from scripts.fase4.rho_validar import by_position, contrast, evaluate, predict_grouped

OUT = BASE / "resultados/fase5/rho"
F4 = BASE / "resultados/fase4/rho/matriz.csv"


def external_mask(position, mckee, roushar):
    """Bloqueia até posições com covariáveis ausentes no desenvolvimento."""
    return roushar & ~np.isin(position, position[mckee])


def logratio(treated, basal):
    if min(treated, basal) <= 0:
        return np.nan
    return np.log2(treated / basal)


def data():
    seq = verified_inputs()
    f4 = read(F4)
    keys = np.array([r["troca"] for r in f4])
    pos = np.array([int(r["posicao"]) for r in f4])
    assert len(keys) == len(set(keys)) == 6612
    assert all(k[0] == seq[p-1] and int(k[1:-1]) == p for k, p in zip(keys, pos))
    variants = [r for r in read(CACHE/"supplementary-table-1.csv") if r["consequence"] == "missense"]
    if len(set(r["protein"] for r in variants)) != len(variants):
        raise ValueError("Chave duplicada em Manian")
    def aligned(mapping):
        if not mapping.keys() <= set(keys):
            raise ValueError("Troca sem correspondência")
        return np.array([mapping.get(k, np.nan) for k in keys])

    def column(name):
        return aligned(collapse(((r["protein"], r[name]) for r in variants), seq))

    vehicle, mee = column("Octant_mean"), column("MEE_mean")
    delta = column("YC-001 minus Vehicle")
    np.testing.assert_allclose(column("Octant_mean_YC-001 30uM")-vehicle, delta, atol=1e-10)

    table = [line.split() for line in old.pdf_lines("McKee.pdf")
             if re.match(r"^\s*[A-Z]\s+\d+\s+[A-Z]\s", line)]
    assert len(table) == 700 and all(len(r) == 10 for r in table)
    def extract(i):
        return aligned(collapse((("".join(r[:3]), r[i]) for r in table if r[0] != r[2]), seq))
    ret, temp = extract(3), extract(4)
    np.testing.assert_allclose(ret, [float(r["McKee_razao"] or "nan") for r in f4])

    raw = read(CACHE/"Roushar_McKee_2022.csv")
    cols = [next(k for k in raw[0] if token in k) for token in ("(Apo) Mean", "(+Ret) Mean")]
    ratios = {}
    pdf = {}
    for line in old.pdf_lines("Roushar.pdf"):
        match = re.match(r"^\s*([A-Z]\d+[A-Z])\s+.*?([0-9]+)\s*±\s*\d+\s+(\d+)\s*±", line)
        if match:
            k, apo, plus = match.groups()
            pdf[k] = (int(apo), int(plus))
    for row in raw:
        k = row["Mutation"]
        if k in {"del N73", "del I255", "del C264", "T160T"}:
            continue
        pair = tuple(int(row[c]) for c in cols)
        if pair != pdf.get(k) or k in ratios:
            raise ValueError(f"S1 de Roushar incompatível em {k}")
        ratios[k] = logratio(pair[1], pair[0])
    assert len(ratios) == 119
    targets = dict(McKee=np.array([logratio(v, 1) for v in ret]),
                   Temperatura=np.array([logratio(v, 1) for v in temp]),
                   Roushar=aligned(ratios))
    assert np.isfinite(targets["McKee"]).sum() == 660
    full = np.column_stack((mee, mee**2, vehicle, vehicle**2, delta))
    return keys, pos, full, targets, np.isfinite(ret)


def external_fit(x, y, train, test):
    """Predições sem recalibração. Os índices podem se repetir no bootstrap."""
    if not len(train) or not len(test) or np.intersect1d(train, test).size:
        raise ValueError("Partição sobreposta ou vazia")
    if not x.shape[1]:
        return np.full(len(test), y[train].mean())
    return old.predict(x, y, train, test)


def refit(x, y, pos, train, test):
    rng = np.random.default_rng(5105)
    def groups(mask):
        return [np.flatnonzero(mask & (pos == p)) for p in np.unique(pos[mask])]
    tr, te = groups(train), groups(test)
    if np.intersect1d(pos[train], pos[test]).size:
        raise ValueError("Posição compartilhada")
    idx = np.flatnonzero(test)
    gains = []
    for _ in range(2000):
        draw = np.concatenate([tr[j] for j in rng.integers(len(tr), size=len(tr))])
        errors = [abs(y[idx]-external_fit(d, y, draw, idx)) for d in (x[:, :-1], x)]
        per_pos = by_position(errors[0]-errors[1], pos[idx])
        gains.append(rng.choice(per_pos, size=len(te)).mean())
    return np.quantile(gains, [.025, .5, .975])


def run():
    keys, pos, full, targets, mckee = data()
    seg = old.REGIONS[pos-1]+1
    eligible = np.isfinite(full).all(axis=1)
    response = targets["Roushar"]
    external = external_mask(pos, mckee, np.isfinite(response))
    combined = np.where(mckee, targets["McKee"], response)
    recipes = [
        ("McKee", targets["McKee"], pos, False),
        ("McKee_segmento", targets["McKee"], seg, False),
        ("Transporte", combined, pos, True),
        ("Roushar", response, pos, False),
        ("Temperatura", targets["Temperatura"], pos, False),
    ]
    metrics, comparisons, predictions = [], [], []
    for label, y, group, outside in recipes:
        sample = external if outside else np.isfinite(y)
        test = sample & eligible
        train = mckee & eligible if outside else None
        p = pos[test]
        if len(set(p)) < 20 or len(set(group[test])) < 2:
            raise ValueError(f"Cobertura insuficiente {label}")
        if outside and np.intersect1d(pos[train], p).size:
            raise ValueError("Posição comum a treino e teste")
        for model, design in [("dois_basais", full), ("somente_MEE", full[:, [0,1,4]])]:
            meta = dict(painel=label, ajuste=model, n_bruto=int(sample.sum()), n=len(p),
                        posicoes=len(set(p)), particoes=1 if outside else len(set(group[test])))
            errors, fits = {}, {}
            for name, x in [("M0", design[:, :0]), ("B", design[:, :-1]), ("A", design)]:
                if outside:
                    pred = external_fit(x, y, np.flatnonzero(train), np.flatnonzero(test))
                else:
                    pred = predict_grouped(x[test], y[test], group[test])
                stats, errors[name] = evaluate(y[test], pred, p)
                metrics.append(dict(**meta, modelo=name, **stats))
                fits[name] = pred
            limits = refit(design, y, pos, train, test) if outside else [""]*3
            comparisons.append(dict(**meta, **contrast(errors["B"], errors["A"]),
                                    M0_menos_A=(errors["M0"]-errors["A"]).mean(),
                                    re_li=limits[0], re_med=limits[1], re_ls=limits[2]))
            for j, i in enumerate(np.flatnonzero(test)):
                predictions.append(dict(painel=label, ajuste=model, troca=keys[i], posicao=pos[i],
                                        grupo="externo" if outside else group[i],
                                        observado=y[i], **{k: v[j] for k,v in fits.items()}))
    write(OUT/"desempenho.csv", metrics)
    write(OUT/"contrastes.csv", comparisons)
    write(OUT/"predicoes.csv", predictions)
    def cell(v):
        return v if np.isfinite(v) else ""
    write(OUT/"pares.csv", (dict(troca=k, posicao=pos[i], em_teste_externo=int(external[i] and eligible[i]),
        basais_completos_e_delta=int(eligible[i]), MEE=cell(full[i,0]), veiculo=cell(full[i,2]),
        delta_YC001=cell(full[i,-1]), **{n:cell(v[i]) for n,v in targets.items()})
        for i,k in enumerate(keys) if mckee[i] or np.isfinite(response[i])))
    # Figura 5B de Roushar. Taxa ajustada não é amplitude nem percentual de visão.
    i = list(keys).index("R135G")
    assert read(F4)[i]["troca"] == keys[i]
    wt = 3.5
    common = dict(unidade="10^-3 s^-1", fonte="PMID 35850308 Fig.5B")
    write(OUT/"transducina.csv", [
        dict(**common, rotulo="WT", k=wt, mais_menos=0.2, k_relativo=1., T="", delta_YC001="", razao_Ret="", uso="referência"),
        dict(**common, rotulo="R135G", k=4.4, mais_menos=0.3, k_relativo=4.4/wt,
             T=read(F4)[i]["Manian_T"], delta_YC001=full[i,-1], razao_Ret=2**response[i], uso="amplitude parcial"),
        dict(**common, rotulo="ΔN73", k=7., mais_menos=1., k_relativo=7./wt, T="", delta_YC001="", razao_Ret="", uso="deleção, fora da interseção"),
        dict(**common, rotulo="S131P", k="", mais_menos="", k_relativo="", T="", delta_YC001="", razao_Ret="",
             uso="Fig.5A sem pigmento nativo, rótulo incompatível com P08100 e S1"),
    ])
    print(f"McKee {mckee.sum()}, Roushar {np.isfinite(response).sum()}, posições externas {len(set(pos[external & eligible]))}")


if __name__ == "__main__":
    run()
