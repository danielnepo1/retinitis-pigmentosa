"""Exploratory transfer of surface responses. Run as module."""
import re
import numpy as np
from scripts.phase4.rho_data import BASE, CACHE, collapse, old, read, verified_inputs, write
from scripts.phase4.rho_validate import by_position, contrast, evaluate, predict_grouped

OUT = BASE / 'results/phase5/rho'
F4 = BASE / 'results/phase4/rho/matrix.csv'


def external_mask(position, mckee, roushar):
    """Blocks up to positions with covariates absent in development."""
    return roushar & ~np.isin(position, position[mckee])


def logratio(treated, basal):
    if min(treated, basal) <= 0:
        return np.nan
    return np.log2(treated / basal)


def data():
    seq = verified_inputs()
    f4 = read(F4)
    keys = np.array([r['substitution'] for r in f4])
    pos = np.array([int(r['position']) for r in f4])
    assert len(keys) == len(set(keys)) == 6612
    assert all(k[0] == seq[p-1] and int(k[1:-1]) == p for k, p in zip(keys, pos))
    variants = [r for r in read(CACHE/'supplementary-table-1.csv') if r["consequence"] == "missense"]
    if len(set(r["protein"] for r in variants)) != len(variants):
        raise ValueError("Double Key in Manian")
    def aligned(mapping):
        if not mapping.keys() <= set(keys):
            raise ValueError("Exchange without correspondence")
        return np.array([mapping.get(k, np.nan) for k in keys])

    def column(name):
        return aligned(collapse(((r["protein"], r[name]) for r in variants), seq))

    vehicle, mee = column("Octant_mean"), column("MEE_mean")
    delta = column("YC-001 minus Vehicle")
    np.testing.assert_allclose(column("Octant_mean_YC-001 30uM")-vehicle, delta, atol=1e-10)

    table = [line.split() for line in old.pdf_lines('McKee.pdf')
             if re.match(r"^\s*[A-Z]\s+\d+\s+[A-Z]\s", line)]
    assert len(table) == 700 and all(len(r) == 10 for r in table)
    def extract(i):
        return aligned(collapse((("".join(r[:3]), r[i]) for r in table if r[0] != r[2]), seq))
    ret, temp = extract(3), extract(4)
    np.testing.assert_allclose(ret, [float(r['McKee_ratio'] or "nan") for r in f4])

    raw = read(CACHE/'Roushar_McKee_2022.csv')
    cols = [next(k for k in raw[0] if token in k) for token in ("(Apo) Mean", "(+Ret) Mean")]
    ratios = {}
    pdf = {}
    for line in old.pdf_lines('Roushar.pdf'):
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
    """Predictions without recalibration. Indexes can repeat in bootstrap."""
    if not len(train) or not len(test) or np.intersect1d(train, test).size:
        raise ValueError("Overlay or empty partition")
    if not x.shape[1]:
        return np.full(len(test), y[train].mean())
    return old.predict(x, y, train, test)


def refit(x, y, pos, train, test):
    rng = np.random.default_rng(5105)
    def groups(mask):
        return [np.flatnonzero(mask & (pos == p)) for p in np.unique(pos[mask])]
    tr, te = groups(train), groups(test)
    if np.intersect1d(pos[train], pos[test]).size:
        raise ValueError("Shared Position")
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
            raise ValueError("Common position to training and testing")
        for model, design in [("dois_basais", full), ("somente_MEE", full[:, [0,1,4]])]:
            meta = dict(dashboard=label, fit=model, n_raw=int(sample.sum()), n=len(p),
                        positions=len(set(p)), splits=1 if outside else len(set(group[test])))
            errors, fits = {}, {}
            for name, x in [("M0", design[:, :0]), ("B", design[:, :-1]), ("A", design)]:
                if outside:
                    pred = external_fit(x, y, np.flatnonzero(train), np.flatnonzero(test))
                else:
                    pred = predict_grouped(x[test], y[test], group[test])
                stats, errors[name] = evaluate(y[test], pred, p)
                metrics.append(dict(**meta, model=name, **stats))
                fits[name] = pred
            limits = refit(design, y, pos, train, test) if outside else [""]*3
            comparisons.append(dict(**meta, **contrast(errors["B"], errors["A"]),
                                    M0_minus_A=(errors["M0"]-errors["A"]).mean(),
                                    re_li=limits[0], re_med=limits[1], re_ls=limits[2]))
            for j, i in enumerate(np.flatnonzero(test)):
                predictions.append(dict(dashboard=label, fit=model, substitution=keys[i], position=pos[i],
                                        group="externo" if outside else group[i],
                                        observed=y[i], **{k: v[j] for k,v in fits.items()}))
    write(OUT/'performance.csv', metrics)
    write(OUT/'contrasts.csv', comparisons)
    write(OUT/'predictions.csv', predictions)
    def cell(v):
        return v if np.isfinite(v) else ""
    write(OUT/'pairs.csv', (dict(substitution=k, position=pos[i], em_test_external=int(external[i] and eligible[i]),
        baseline_complete_and_delta=int(eligible[i]), MEE=cell(full[i,0]), vehicle=cell(full[i,2]),
        delta_YC001=cell(full[i,-1]), **{n:cell(v[i]) for n,v in targets.items()})
        for i,k in enumerate(keys) if mckee[i] or np.isfinite(response[i])))
    # Figure 5B of Roushar. Adjusted rate is neither amplitude nor percentage of vision.
    i = list(keys).index("R135G")
    assert read(F4)[i]['substitution'] == keys[i]
    wt = 3.5
    common = dict(unit="10^-3 s^-1", source="PMID 35850308 Fig.5B")
    write(OUT/'transducin.csv', [
        dict(**common, label="WT", k=wt, plus_minus=0.2, k_relative=1., T="", delta_YC001="", ratio_Ret="", use="referência"),
        dict(**common, label="R135G", k=4.4, plus_minus=0.3, k_relative=4.4/wt,
             T=read(F4)[i]["Manian_T"], delta_YC001=full[i,-1], ratio_Ret=2**response[i], use="amplitude parcial"),
        dict(**common, label="ΔN73", k=7., plus_minus=1., k_relative=7./wt, T="", delta_YC001="", ratio_Ret="", use="deleção, fora da interseção"),
        dict(**common, label="S131P", k="", plus_minus="", k_relative="", T="", delta_YC001="", ratio_Ret="",
             use="Fig.5A sem pigmento nativo, rótulo incompatível com P08100 e S1"),
    ])
    print(f"McKee {mckee.sum()}, Roushar {np.isfinite(response).sum()}, posições externas {len(set(pos[external & eligible]))}")


if __name__ == "__main__":
    run()
