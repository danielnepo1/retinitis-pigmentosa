"""Reanálise de RHO. O repórter de Scott e o teste primário de Chen são distintos."""

import csv
from collections import defaultdict
from math import isclose, isfinite
from pathlib import Path
from statistics import fmean, median

MANIFEST = "manifests/fase5_ext/rho_"
EXT = "resultados/fase5_ext/rho/"
F4 = "resultados/fase4/rho/"
F5 = "resultados/fase5/rho/"
FILES = [
    "descobertas/rho_resumo.csv",
    F4 + "matriz.csv",
    F4 + "desempenho.csv",
    F5 + "desempenho.csv",
    F5 + "contrastes.csv",
    MANIFEST + "s2.csv",
    MANIFEST + "manian.csv",
    MANIFEST + "colonias.csv",
    MANIFEST + "clinica_fontes.csv",
    EXT + "predicoes.csv",
    EXT + "ganhos.csv",
    "docs/fase4/PROTOCOLOS/RHO.md",
    "docs/fase5/PROTOCOLOS/RHO.md",
    "docs/fase5/continuidade/PROTOCOLOS/RHO_CLINICA.md",
    "docs/fase5/continuidade/PROTOCOLOS/RHO_ESCALAS.md",
    "docs/fase5/continuidade/PROTOCOLOS/SENSIBILIDADE_RHO.md",
]


def _rows(root, path, **filters):
    with (root / path).open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if all(row[key] == value for key, value in filters.items()):
                yield row


def _index(rows, *fields):
    result = {}
    for row in rows:
        key = tuple(row[f] for f in fields) if fields else row["troca"]
        if key in result:
            raise ValueError(f"Registro duplicado em RHO: {key}")
        result[key] = row
    return result


def _number(value):
    x = float(value)
    if not isfinite(x):
        raise ValueError("Medida não finita em RHO")
    return x


def _colonies(rows, subtract_blank=False):
    """Uma razão por troca. Cada tabela tem controles próprios."""
    tables = defaultdict(lambda: defaultdict(list))
    for (table, _), row in _index(rows, "tabela", "colonia").items():
        if row["troca"] == "WT" and row["observacao"] != "plasmideo":
            raise ValueError("WT fora dos controles de plasmídeo")
        if row["observacao"] != "mistura":
            tables[table][row["troca"]].append(_number(row["sinal"]))
    ratios = defaultdict(list)
    for variants in tables.values():
        if not {"WT", "VETOR"} <= variants.keys():
            raise ValueError("Controle ausente")
        wt, blank = median(variants.pop("WT")), median(variants.pop("VETOR"))
        if wt <= max(0, blank):
            raise ValueError("Controle WT inválido")
        offset = blank if subtract_blank else 0
        for key, signals in variants.items():
            ratios[key].append((median(signals) - offset) / (wt - offset))
    return {k: median(v) for k, v in ratios.items()}


def _predict(train, t):
    """M0 e T com intercepto livre e ridge 1 em escala padronizada no treino."""
    x, y = zip(*train)
    x0, y0 = fmean(x), fmean(y)
    ss = sum((v - x0) ** 2 for v in x)
    scale2 = ss / len(x)
    penalty = scale2 if scale2 > 1e-16 else 1.0
    slope = sum((a - x0) * (b - y0) for a, b in train) / (ss + penalty)
    return {"M0": y0, "T": y0 + slope * (t - x0)}


def _predict_held_out(k, partition, directed, ref):
    group = "segmento" if partition == "segmento" else "posicao"
    train = [
        (_number(ref[j]["Manian_T"]), y) for j, y in directed.items() if ref[j][group] != ref[k][group]
    ]
    if partition == "transferência" and len(train) != len(directed):
        raise ValueError("Posição de transferência usada no ajuste")
    return _predict(train, _number(ref[k]["Manian_T"]))


def _score(root, panel, partition, directed, target, ref):
    external = partition == "transferência"
    training_positions = {ref[k]["posicao"] for k in directed}
    test = {
        k: v for k, v in target.items() if not external or ref[k]["posicao"] not in training_positions
    }
    models = ("M0", "T", "B", "M3")
    filters = dict(painel=panel, particao=partition)
    frozen = _index(_rows(root, EXT + "predicoes.csv", **filters), "troca", "modelo")
    expected = {(k, m) for k in test for m in models}
    positions = {ref[k]["posicao"] for k in test}
    if frozen.keys() != expected or len(positions) < 20:
        raise ValueError("Cobertura ou partição de RHO incompatível")
    residuals = {m: defaultdict(list) for m in models}
    for k, observed in test.items():
        predictions = _predict_held_out(k, partition, directed, ref)
        for model in models:
            row = frozen[k, model]
            pred = _number(row["previsto"])
            if (
                row["posicao"] != ref[k]["posicao"]
                or not isclose(observed, _number(row["observado"]), abs_tol=1e-8)
                or (model in predictions and not isclose(pred, predictions[model], abs_tol=1e-8))
            ):
                raise ValueError(f"Reprodução divergente em {k} / {model}")
            residuals[model][ref[k]["posicao"]].append(observed - pred)

    mae = {
        m: fmean(fmean(map(abs, values)) for values in groups.values())
        for m, groups in residuals.items()
    }
    bias = {m: fmean(map(fmean, groups.values())) for m, groups in residuals.items()}
    contrasts = {}
    for row in _rows(root, EXT + "ganhos.csv", **filters):
        a, b = row["base"], row["ampliado"]
        gain = mae[a] - mae[b]
        if not isclose(gain, _number(row["ganho_mae"]), abs_tol=1e-8):
            raise ValueError("Ganho divergente do protocolo de Scott")
        contrasts[f"{a} − {b}"] = {
            "ganho": gain,
            "IC95_nominal_arquivado": [_number(row[c]) for c in ("li95", "ls95")],
        }
    if len(contrasts) != 4:
        raise ValueError("Contrastes de Scott incompletos")
    return {
        "trocas": len(test),
        "posições": len(positions),
        "MAE": mae,
        "resíduo médio": bias,
        "contrastes": contrasts,
    }


def _history(root):
    f3 = _rows(root, "descobertas/rho_resumo.csv", unidade="alelo")
    f4 = _rows(root, F4 + "desempenho.csv", ensaio="Roushar", recorte="total")
    filters = dict(painel="Transporte", ajuste="dois_basais")
    f5 = _rows(root, F5 + "desempenho.csv", **filters)
    (contrast,) = _rows(root, F5 + "contrastes.csv", **filters)
    return {
        "Fase 3 • tráfego médio por grupo": {r["grupo"]: _number(r["trafego"]) for r in f3},
        "Fase 4 • superfície Apo, MAE log10": {r["modelo"]: _number(r["mae"]) for r in f4},
        "Fase 5 • superfície +Ret/Apo, MAE log2": {r["modelo"]: _number(r["mae"]) for r in f5},
        "Ganho ao incluir delta YC-001, IC95 nominal": [_number(contrast[k]) for k in ("li95", "ls95")],
    }


def analyze(root: Path) -> dict:
    directed = _index(_rows(root, MANIFEST + "s2.csv"))
    traffic = _index(_rows(root, MANIFEST + "manian.csv"))
    y = {k: _number(row["resposta"]) for k, row in directed.items()}
    rows = list(_rows(root, MANIFEST + "colonias.csv"))
    colonies = _colonies(rows)
    corrected = _colonies(rows, subtract_blank=True)
    if len(y) != 34 or len(colonies) != 23:
        raise ValueError("Cobertura de Scott divergente")
    ref = _index(
        row for row in _rows(root, F4 + "matriz.csv") if row["troca"] in y or row["troca"] in colonies
    )
    for k in sorted(y.keys() | colonies.keys()):
        if (
            k not in traffic
            or k not in ref
            or ref[k]["posicao"] != k[1:-1]
            or not isclose(_number(ref[k]["Manian_T"]), _number(traffic[k]["T"]), abs_tol=1e-8)
        ):
            raise ValueError(f"Falha ao cruzar Manian com a Fase 4 em {k}")
    quadrants = [0, 0, 0, 0]
    robust = []
    for k, response in y.items():
        t, se = _number(traffic[k]["T"]), _number(traffic[k]["EP"])
        margin = _number(directed[k]["semi_IC95"])
        if min(se, margin) < 0:
            raise ValueError("Margem de incerteza negativa")
        quadrants[2 * (t >= 0.7) + (response >= 0.7)] += 1
        if t - 1.96 * se >= 0.7 and response + margin < 0.7:
            robust.append(k)
    n, discordant = sum(quadrants[2:]), quadrants[2]
    position = _score(root, "dirigido", "posição", y, y, ref)
    segment = _score(root, "dirigido", "segmento", y, y, ref)
    transfer = _score(root, "colônias", "transferência", y, colonies, ref)
    sensitivity = _score(root, "colônias sem fundo", "transferência", y, corrected, ref)
    lower = position["contrastes"]["B − M3"]["IC95_nominal_arquivado"][0]
    confirmed = lower > 0 and segment["contrastes"]["B − M3"]["ganho"] > 0
    difference = format(transfer["MAE"]["M3"] - transfer["MAE"]["M0"], "+.3f").replace(".", ",")
    return {
        "title": "Rodopsina • tráfego e sinal sob luz",
        "summary": (
            f"Em Scott, {discordant} de {n} trocas com tráfego ≥ 0,70 tiveram sinal "
            f"abaixo de 0,70. Na transferência, a diferença de MAE "
            f"entre M3 e a média foi de {difference} (razão WT)."
        ),
        "limitations": [
            "Chen Light bloqueado até validação do Dataset S02 final. Dark e abundância também indisponíveis.",
            "Scott usa levedura e Manian usa HEK293T. O corte descritivo não mede visão nem prevalência.",
            "Amostras selecionadas do mesmo laboratório. Intervalos nominais sobre previsões fixas.",
            "YC-001 e OCT-980 são distintos. A resposta por variante a OCT-980 permanece bloqueada.",
        ],
        "metrics": [
            {
                "label": "Discordâncias em Scott",
                "value": discordant,
                "unit": f"de {n} trocas",
                "scale": n,
            },
            {"label": "Mantidas com margens", "value": len(robust), "unit": "trocas", "scale": n},
            {
                "label": "MAE da média na transferência",
                "value": transfer["MAE"]["M0"],
                "unit": "razão WT",
            },
            {"label": "MAE de M3 na transferência", "value": transfer["MAE"]["M3"], "unit": "razão WT"},
        ],
        "details": {
            "Chen": {"Light": "BLOQUEADO", "Dark": "BLOQUEADO", "abundância": "BLOQUEADO"},
            "Regra T ≥ 0,70 implica sinal ≥ 0,70 em Scott": "refutada"
            if discordant
            else "sem contraexemplo",
            "Quadrantes T e sinal, corte 0,70": dict(zip(["−−", "−+", "+−", "++"], quadrants)),
            "Sensibilidade posterior com margens": robust,
            "Scott por posição": position,
            "Scott por segmento": segment,
            "Transferência": transfer,
            "Mesmo teste com fundo descontado": sensitivity,
            "Ganho B − M3 no dirigido": "critério atendido" if confirmed else "ganho não demonstrado",
            "Referências históricas": _history(root),
        },
    }
