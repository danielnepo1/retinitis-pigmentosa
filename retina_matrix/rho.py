"""Resposta de superfície de RHO. Reajuste retrospectivo a partir das trocas publicadas."""

from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PAIRS = "resultados/fase5/rho/pares.csv"
MATRIX = "resultados/fase4/rho/matriz.csv"
PROTOCOL = "docs/fase5/PROTOCOLOS/RHO.md"
METRICS = "resultados/fase5/rho/desempenho.csv"
CONTRASTS = "resultados/fase5/rho/contrastes.csv"
PREDICTIONS = "resultados/fase5/rho/predicoes.csv"
SOURCES = {
    PAIRS: "b9dfe57bfbbd6ee69f5a6fa319b1ddaef8a993e642ecde9aca64eb3e9890e0a1",
    MATRIX: "098502fba27be0b7857c7814c6d6423178c3757c62244754f3e047ada8b19ad7",
    PROTOCOL: "dbc96a894e33530eb0a2f3530a2c2bb983c455bb8e3ac4eeaf3981ed7c92ce55",
    METRICS: "7e8d8f79ee9d8ac789e1df7700121b116f59d5f5b87f00f6206c3f20ff516d03",
    CONTRASTS: "0bdc4deeeccbed1ce9732a789d4a35c60678e19bcd49adf13b56ca6dbadb4fe1",
    PREDICTIONS: "ae508aa8acce61b0b627896d838563ca17721ab10f8d59c5f0e28044e9df812e",
}
MODELS = ("M0", "B", "A")
SETUPS = {"dois_basais": [0, 1, 2, 3, 4], "somente_MEE": [0, 1, 4]}
REPEATS = 10000
REFITS = 2000
CAL_SEED = 3103


def _source(path):
    raw = (ROOT / path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCES[path]:
        raise ValueError(f"Revisão incompatível de {path}")
    return raw


def _rows(path):
    return csv.DictReader(io.StringIO(_source(path).decode("utf8")))


def _clean(value):
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_clean(x) for x in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, (float, np.floating)):
        if not np.isfinite(value):
            raise ValueError("Valor não finito na saída de RHO")
        return round(float(value), 9)
    return value


def _seal(record):
    data = json.dumps(_clean(record), sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def _load():
    """O mapa da fase 4 entra apenas com chave, posição e segmento."""
    _source(PROTOCOL)
    mapping = {r["troca"]: (int(r["posicao"]), int(r["segmento"])) for r in _rows(MATRIX)}
    rows = list(_rows(PAIRS))
    keys = np.array([r["troca"] for r in rows])
    pos = np.array([int(r["posicao"]) for r in rows])
    if len(set(keys)) != len(rows) or any(
        k not in mapping or mapping[k][0] != p for k, p in zip(keys, pos)
    ):
        raise ValueError("Troca duplicada ou incompatível com P08100")
    segments = np.array([mapping[k][1] for k in keys])

    def col(name):
        result = np.array([float(r[name]) if r[name] else np.nan for r in rows])
        if any(not np.isfinite(value) and row[name] for value, row in zip(result, rows)):
            raise ValueError("Valor inválido na matriz de RHO")
        return result

    m, v, d = col("MEE"), col("veiculo"), col("delta_YC001")
    features = np.column_stack((m, m * m, v, v * v, d))
    complete = np.isfinite(features).all(axis=1)
    mc, ro, temp = col("McKee"), col("Roushar"), col("Temperatura")
    # Retirar a posição inteira até quando uma troca do desenvolvimento tiver lacuna.
    external = np.isfinite(ro) & ~np.isin(pos, pos[np.isfinite(mc)])
    if not np.array_equal(complete, col("basais_completos_e_delta")) or not np.array_equal(
        external & complete, col("em_teste_externo")
    ):
        raise ValueError("Partições divergentes da versão congelada")
    return keys, pos, segments, features, complete, mc, ro, temp, external


def _fit(x, target):
    """Intercepto livre, penalização fixa 1 sobre coeficientes padronizados."""
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale = np.where(scale > 1e-8, scale, 1.0)
    z = (x - center) / scale
    intercept = target.mean()
    coef = np.linalg.solve(z.T @ z + np.eye(z.shape[1]), z.T @ (target - intercept))
    return dict(center=center, scale=scale, intercept=intercept, coef=coef)


def _predict(fit, x):
    return (x - fit["center"]) / fit["scale"] @ fit["coef"] + fit["intercept"]


def _all_predictions(train_x, train_y, test_x):
    """A interface só aceita o vetor-alvo de treino."""
    result = {"M0": np.full(len(test_x), train_y.mean())}
    params = {"M0": {"intercept": train_y.mean()}}
    for name, end in [("B", -1), ("A", None)]:
        params[name] = _fit(train_x[:, :end], train_y)
        result[name] = _predict(params[name], test_x[:, :end])
    return result, params


def _grouped(x, y, groups):
    pred = {name: np.empty(len(y)) for name in MODELS}
    for group in np.unique(groups):
        test = groups == group
        values, _ = _all_predictions(x[~test], y[~test], x[test])
        for name in MODELS:
            pred[name][test] = values[name]
    return pred


def _position(values, pos):
    _, ids, n = np.unique(pos, return_counts=True, return_inverse=True)
    return np.bincount(ids, weights=values) / n


def _rank(x):
    _, idx, n = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1) / 2)[idx]


def _performance(y, pred, pos, draws):
    errors = {}
    rows = []
    for name, values in pred.items():
        res = y - values
        ae = _position(np.abs(res), pos)
        errors[name] = ae
        rho = np.corrcoef(_rank(y), _rank(values))[0, 1] if np.ptp(values) and np.ptp(y) else None
        rows.append(
            dict(
                name=name,
                mae=ae.mean(),
                bias=_position(res, pos).mean(),
                rmse=np.sqrt(_position(res**2, pos).mean()),
                spearman=rho,
                ci95=np.quantile(ae[draws].mean(axis=1), [0.025, 0.975]),
            )
        )
    delta = errors["B"] - errors["A"]
    return dict(
        models=rows,
        gain=delta.mean(),
        ci95=np.quantile(delta[draws].mean(axis=1), [0.025, 0.975]),
        mean_gain=(errors["M0"] - errors["A"]).mean(),
    )


def _refit(x, y, p, test_x, test_y, test_p):
    if np.intersect1d(p, test_p).size:
        raise ValueError("Posição comum no reajuste")
    rng = np.random.Generator(np.random.PCG64(5105))
    by_pos = [np.flatnonzero(p == key) for key in np.unique(p)]
    draws = []
    for _ in range(REFITS):
        sample = np.concatenate([by_pos[i] for i in rng.integers(len(by_pos), size=len(by_pos))])
        prediction, _ = _all_predictions(x[sample], y[sample], test_x)
        gain = abs(test_y - prediction["B"]) - abs(test_y - prediction["A"])
        scores = _position(gain, test_p)
        draws.append(rng.choice(scores, size=len(scores)).mean())
    return np.quantile(draws, [0.025, 0.5, 0.975])


def _calibrate(x, y, p, test_x):
    """Segunda análise, à parte da reprodução. Alvos Roushar ausentes desta assinatura."""
    positions = np.unique(p)
    if len(positions) != 47:
        raise ValueError("A calibração exploratória é específica das 47 posições McKee")
    rng = np.random.Generator(np.random.PCG64(CAL_SEED))
    reserved = np.sort(rng.permutation(positions)[:19])
    cal = np.isin(p, reserved)
    both = np.concatenate([x[cal], test_x])
    predictions, coefficients = _all_predictions(x[~cal], y[~cal], both)
    k = int(np.ceil(0.90 * (len(reserved) + 1)))
    data = {}
    for name, all_pred in predictions.items():
        cal_pred = all_pred[: cal.sum()]
        residual = np.abs(y[cal] - cal_pred)
        # Um escore por posição, protegendo simultaneamente suas trocas.
        maxima = np.array([residual[p[cal] == v].max() for v in reserved])
        radius = np.sort(maxima)[k - 1]
        data[name] = dict(halfwidth=radius, center=all_pred[cal.sum() :])
    return dict(seed=CAL_SEED, positions=reserved, rank=k, models=data, coefficients=coefficients)


def _interval_scores(calibration, truth, test_p):
    records = []
    positions = np.unique(test_p)
    for name, m in calibration["models"].items():
        covered = np.abs(truth - m["center"]) <= m["halfwidth"]
        all_covered = _position(covered, test_p) == 1.0
        rate = all_covered.mean()
        # Wilson descritivo sob independência das posições. A plataforma é compartilhada.
        n = len(positions)
        z = 1.95996398454005
        mid = (rate + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        records.append(
            dict(
                name=name,
                n=len(test_p),
                positions=n,
                width=2 * m["halfwidth"],
                coverage=rate,
                covered=all_covered.sum(),
                ci95=[mid - half, mid + half],
                mean_fraction=_position(covered, test_p).mean(),
            )
        )
    return records


def _diagnostics(train_x, train_y, test_x, test_y, q, pred):
    """Faixas e domínio definidos apenas com os preditores do treino."""
    cutoffs = np.quantile(train_x[:, 0], [0.25, 0.50, 0.75])
    bins = np.searchsorted(cutoffs, test_x[:, 0], side="left")
    base = test_x[:, [0, 2, 4]]
    outside = (base < train_x[:, [0, 2, 4]].min(axis=0)) | (base > train_x[:, [0, 2, 4]].max(axis=0))
    shift = dict(
        train_n=len(train_y),
        train_negative=(train_y < 0).sum(),
        test_n=len(test_y),
        test_negative=(test_y < 0).sum(),
        cuts=cutoffs,
        outside_A=outside.any(axis=1).sum(),
        outside_B=outside[:, :2].any(axis=1).sum(),
        outside_by_feature=dict(zip(("MEE", "veiculo", "delta_YC001"), outside.sum(axis=0))),
    )
    basal = []
    for i in range(4):
        mask = bins == i
        models = []
        for name in MODELS:
            r = (test_y - pred[name])[mask]
            pos = q[mask]
            models.append(
                dict(
                    name=name,
                    mae=_position(abs(r), pos).mean() if len(r) else None,
                    bias=_position(r, pos).mean() if len(r) else None,
                )
            )
        basal.append(
            dict(label=f"Q{i + 1}", n=mask.sum(), positions=len(np.unique(q[mask])), models=models)
        )
    return shift, basal


def _transfer_points(truth, pred, positions):
    """Pontos agregados para o gráfico. O MAE continua calculado troca a troca."""
    points = []
    for pos in np.unique(positions):
        mask = positions == pos
        means = {name: pred[name][mask].mean() for name in MODELS}
        points.append(dict(position=pos, n=mask.sum(), observed=truth[mask].mean(), **means))
    return points


def _transfer(x, train_y, p, test_x, q, test_keys):
    if (
        x.shape != (len(p), 5)
        or test_x.shape != (len(q), 5)
        or train_y.shape != (len(p),)
        or len(test_keys) != len(q)
    ):
        raise ValueError("Dimensões incompatíveis com o protocolo de transferência")
    if np.intersect1d(p, q).size or min(len(np.unique(p)), len(np.unique(q))) < 20:
        raise ValueError("Posições sobrepostas ou cobertura insuficiente para transferência")
    if not all(np.isfinite(z).all() for z in (x, train_y, test_x, p, q)):
        raise ValueError("Entrada não finita")
    fits = {}
    for setup, cols in SETUPS.items():
        values, params = _all_predictions(x[:, cols], train_y, test_x[:, cols])
        fits[setup] = dict(predictions=values, coefficients=params)
    cal = _calibrate(x, train_y, p, test_x)
    frozen = dict(
        protocol=SOURCES[PROTOCOL],
        training=dict(x=x, y=train_y, p=p),
        inputs=dict(x=test_x, p=q, keys=test_keys),
        fits=fits,
        intervals=cal,
    )
    return fits, cal, _seal(frozen)


def _audit(panels, predictions):
    """Consulta os resultados históricos apenas depois de gerar todas as previsões."""
    references = {(r["painel"], r["ajuste"], r["modelo"]): r for r in _rows(METRICS)}
    contrasts = {(r["painel"], r["ajuste"]): r for r in _rows(CONTRASTS)}
    worst = 0.0

    def compare(value, reference):
        nonlocal worst
        if value is None and reference == "":
            return
        delta = abs(value - float(reference))
        if not np.isfinite(delta) or delta > 1e-7:
            raise ValueError(f"Resultado de RHO diverge da Fase 5 ({value} e {reference})")
        worst = max(worst, delta)

    for panel in panels:
        pair = (panel["name"], panel["setup"])
        c = contrasts[pair]
        for key, col in [
            ("n", "n"),
            ("raw", "n_bruto"),
            ("positions", "posicoes"),
            ("folds", "particoes"),
            ("gain", "ganho_mae"),
            ("mean_gain", "M0_menos_A"),
        ]:
            compare(panel[key], c[col])
        for j, col in enumerate(("li95", "ls95")):
            compare(panel["ci95"][j], c[col])
        if panel["refit"] is not None:
            for j, col in enumerate(("re_li", "re_med", "re_ls")):
                compare(panel["refit"][j], c[col])
        for m in panel["models"]:
            ref = references[(*pair, m["name"])]
            for col in ("mae", "rmse", "spearman"):
                compare(m[col], ref[col])
            for j, col in enumerate(("li95", "ls95")):
                compare(m["ci95"][j], ref[col])
    count = 0
    for ref in _rows(PREDICTIONS):
        pred = predictions.pop((ref["painel"], ref["ajuste"], ref["troca"]))
        for name in MODELS:
            compare(pred[name], ref[name])
        count += 1
    if predictions or count != 4350:
        raise ValueError("Conjunto de previsões incompleto")
    return dict(
        rows=count,
        models=len(references),
        comparisons=len(contrasts),
        tolerance=1e-7,
        largest_difference=worst,
    )


def _decision(panels):
    primary = {r["name"]: r for r in panels if r["setup"] == "dois_basais"}
    inner = primary["McKee"]
    outer = primary["Transporte"]
    segment = primary["McKee_segmento"]
    passes = (
        min(inner["ci95"][0], outer["ci95"][0]) > 0
        and segment["gain"] > 0
        and all(r["mean_gain"] > 0 for r in (inner, outer, segment))
    )
    return "Ganho sustentado no protocolo" if passes else "Ganho não demonstrado"


def run():
    keys, pos, segments, x, ok, mc, ro, temp, external = _load()
    train = ok & np.isfinite(mc)
    test = ok & external
    # As predições externas e os intervalos são selados antes de pontuar ou ajustar
    # os painéis secundários que usam os rótulos de Roushar.
    fits, cal, seal = _transfer(x[train], mc[train], pos[train], x[test], pos[test], keys[test])
    intervals = _interval_scores(cal, ro[test], pos[test])
    shift, basal = _diagnostics(
        x[train], mc[train], x[test], ro[test], pos[test], fits["dois_basais"]["predictions"]
    )
    panels = []
    predictions = {}
    for name, target, groups in [
        ("McKee", mc, pos),
        ("McKee_segmento", mc, segments),
        ("Transporte", ro, pos),
        ("Roushar", ro, pos),
        ("Temperatura", temp, pos),
    ]:
        transfer = name == "Transporte"
        sample = external if transfer else np.isfinite(target)
        use = sample & ok
        q = pos[use]
        y = target[use]
        n = len(np.unique(q))
        folds = len(np.unique(groups[use]))
        if n < 20 or folds < 2:
            raise ValueError("Cobertura mínima insuficiente")
        rng = np.random.Generator(np.random.PCG64(4701))
        draws = rng.integers(0, n, (REPEATS, n))
        for setup, columns in SETUPS.items():
            z = x[:, columns]
            if transfer:
                pred = fits[setup]["predictions"]
                refit = _refit(z[train], mc[train], pos[train], z[use], y, q)
            else:
                pred = _grouped(z[use], y, groups[use])
                refit = None
            for j, key in enumerate(keys[use]):
                predictions[name, setup, key] = {k: val[j] for k, val in pred.items()}
            panels.append(
                dict(
                    name=name,
                    setup=setup,
                    n=len(q),
                    raw=sample.sum(),
                    positions=n,
                    folds=1 if transfer else folds,
                    refit=refit,
                    **_performance(y, pred, q, draws),
                )
            )
    audit = _audit(panels, predictions)
    return _clean(
        dict(
            title="Rodopsina · resposta de superfície",
            summary="A resposta adicional a YC-001 reduziu o erro interno, mas o aumentou ao transferir o modelo de McKee para Roushar. Os intervalos do ganho incluem zero.",
            fidelity="F2",
            decision=_decision(panels),
            unit="log₂ (+9-cis-retinal/Apo)",
            panels=panels,
            intervals=intervals,
            shift=shift,
            basal=basal,
            seal=seal,
            transfer_points=_transfer_points(ro[test], fits["dois_basais"]["predictions"], pos[test]),
            transfer_coefficients=dict(
                fields=["MEE", "MEE²", "veículo", "veículo²", "delta YC-001"],
                models=fits["dois_basais"]["coefficients"],
            ),
            calibration=dict(
                nominal=0.90,
                seed=cal["seed"],
                fit_positions=28,
                calibration_positions=19,
                rank=cal["rank"],
                scope="Segundo ajuste. Cobertura simultânea de todas as trocas por posição em Roushar.",
            ),
            bootstrap=dict(fixed_draws=REPEATS, fixed_seed=4701, refits=REFITS, refit_seed=5105),
            audit=audit,
            calibrated_sensor=False,
            eligible=False,
            limitations=[
                "Estudos já conhecidos, com pesquisadores e plataforma em comum. A transferência é retrospectiva.",
                "Os intervalos de previsão usam outro ajuste e podem ser amplos. A mudança de seleção entre painéis impede garantir cobertura.",
                "A calibração física de superfície requer controles repetidos por lote. Os controles de levedura medem outro sinal.",
                "A atividade sob luz aguarda S02 final de Chen. A leitura de superfície não mede visão.",
            ],
            sources=[PROTOCOL, "docs/fase5/RHO.md", "manifests/fase5/rho_idua_fontes.csv"]
            + [p for p in SOURCES if p != PROTOCOL],
            dataset_hashes=SOURCES,
        )
    )


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False))
