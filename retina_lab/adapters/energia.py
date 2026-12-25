"""B · H01. Port escalar de F4 e reanálise dos contrastes agregados de F5."""

import csv
import math
from itertools import product
from pathlib import Path
from statistics import fmean

F4 = "resultados/fase4/metabolismo/"
F5 = "resultados/fase5/metabolismo/"
EXT = "resultados/fase5_ext/energia/"
WOEG = "manifests/fase5/metab_leituras.csv"
XUE = "manifests/fase5/metab_xue.csv"
FILES = [
    "scripts/fase4/metabolismo.py",
    "scripts/fase5/metab.py",
    "scripts/fase5_ext/energia.py",
    "docs/fase4/PROTOCOLOS/METABOLISMO.md",
    "docs/fase5/PROTOCOLOS/METABOLISMO.md",
    "docs/fase5/PROTOCOLOS/METABOLISMO_XUE.md",
    "docs/fase5/continuidade/PROTOCOLOS/ENERGIA.md",
    "manifests/fase4/metabolismo_fontes.csv",
    "manifests/fase5/metab_fontes.csv",
    "manifests/fase5_ext/energia_fontes.csv",
    WOEG,
    XUE,
    F4 + "parametros.csv",
    F4 + "sensibilidade_global.csv",
    F5 + "atp_previsoes.csv",
    F5 + "feng_grupos.csv",
    F5 + "feng_razoes.csv",
    F5 + "lactato_simulado.csv",
    EXT + "razoes.csv",
    EXT + "previsoes.csv",
]
MODELS = ("M0", "M1", "M2", "M3", "M4")
# Centros dos intervalos assumidos em parametros.csv, sem ajuste a dados biológicos.
CENTER = {
    "G": 1.05,
    "L": 1.05,
    "Ntotal": 1.1,
    "oxidized": 0.55,
    "vG": 0.55,
    "vL": 0.55,
    "vO": 0.55,
    "demand": 0.275,
    "yield": 2.0,
    "vR": 0.105,
}


def _params(changes):
    p = CENTER | (changes if changes is not None else {})
    if (
        p.keys() != CENTER.keys()
        or not all(math.isfinite(x) and x >= 0 for x in p.values())
        or p["oxidized"] > 1
        or p["yield"] == 0
    ):
        raise ValueError("Parâmetros fora do domínio de H01")
    return p


def initial(params=None):
    p = _params(params)
    n = p["Ntotal"] * p["oxidized"]
    return dict(G=p["G"], L=p["L"], P=0.2, C=0.0, N=n, H=p["Ntotal"] - n, A=0.4, D=0.6)


def advance(state, dt, model="M3", capacity=1.0, params=None, *, step=0.02):
    """Avança dt em tau. Mesmo esquema sequencial limitado por reagentes da Fase 4."""
    if model not in MODELS or not 0 <= dt <= 4 or not 1 <= capacity <= 2 or step not in (0.02, 0.01):
        raise ValueError("Modelo, duração, capacidade ou passo inválido")
    k = _params(params)
    if set(state) != set("GLPCNHAD") or not all(math.isfinite(x) and x >= 0 for x in state.values()):
        raise ValueError("Estado metabólico inválido")
    g, lactate, p, c, n, h, a, d = (state[key] for key in "GLPCNHAD")
    redox = model in ("M2", "M3", "M4")
    carbon = model in ("M1", "M3", "M4")
    mass, pool = 2 * g + lactate + p + c, n + h
    if not math.isfinite(mass + pool) or abs(a + d - 1) > 1e-12:
        raise ValueError("Balanço inicial inválido")
    steps = max(1, math.ceil(dt / step - 1e-12))
    t = dt / steps
    for _ in range(steps):
        if carbon:
            q = min(t * k["vG"] * g / (0.3 + g) * d, g, d / 2, n / 2 if redox else math.inf)
            g, p, d, a = g - q, p + 2 * q, d - 2 * q, a + 2 * q
            if redox:
                n, h = n - 2 * q, h + 2 * q
            q = min(
                t * k["vL"] * capacity * lactate / (0.3 + lactate), lactate, n if redox else math.inf
            )
            lactate, p = lactate - q, p + q
            if redox:
                n, h = n - q, h + q
                q = min(t * k["vR"] * p * h, p, h)
                p, lactate, h, n = p - q, lactate + q, h - q, n + q
        if model == "M0":
            transfer = min(t * k["vO"] * d, d)
        else:
            q = t * k["vO"] * capacity * d
            if carbon:
                q = min(q * (p / (0.3 + p)), p)
            if redox:
                q = min(q * (h / (0.3 + h)), h)
            q = min(q, d / k["yield"])
            if carbon:
                p, c = p - q, c + q
            if redox:
                h, n = h - q, n + q
            transfer = k["yield"] * q
        a, d = a + transfer, d - transfer
        q = min(t * k["demand"] * a, a)
        a, d = a - q, d + q
        if (
            abs(a + d - 1) > 1e-12
            or abs(n + h - pool) > 1e-12
            or (carbon and abs(2 * g + lactate + p + c - mass) > 1e-12)
        ):
            raise ArithmeticError("Falha na conservação de H01")
    out = dict(G=g, L=lactate, P=p, C=c, N=n, H=h, A=a, D=d)
    if any(not math.isfinite(v) or v < -1e-12 for v in out.values()):
        raise ArithmeticError("Estado final inválido")
    return out


def _rows(root, path, *keys):
    with (root / path).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    result = {tuple(r[k] for k in keys) if len(keys) > 1 else r[keys[0]]: r for r in rows}
    if not rows or len(result) != len(rows):
        raise ValueError(f"Tabela ausente ou chaves repetidas em {path}")
    return result


def _bar(zero, control, treated, *, reduction=False):
    """Propaga ±2 px nas três coordenadas. A escala do eixo cancela."""
    z, a, b = map(float, (zero, control, treated))
    if not all(map(math.isfinite, (z, a, b))) or z <= a + 4:
        raise ValueError("Referência gráfica inválida")

    def ratio(x, y, w):
        r = (x - w) / (x - y)
        return 1 - r if reduction else r

    bounds = [ratio(*v) for v in product(*[(x - 2, x + 2) for x in (z, a, b)])]
    return [ratio(z, a, b), min(bounds), max(bounds)]


def _score(forecasts, observed):
    return {
        name: {
            "previsto": v,
            "resíduo_observado_menos_previsto": observed - v,
            "erro_absoluto": abs(v - observed),
        }
        for name, v in forecasts.items()
    }


def _woeg(root):
    rows = _rows(root, WOEG, "painel", "lactato_mM")

    def read(panel):
        a, b = (rows[panel, label] for label in ("0", "12"))
        if any(a[k] != b[k] for k in ("genotipo", "classe", "y_zero", "y_topo", "escala_topo")):
            raise ValueError("Braços incompatíveis")
        return _bar(a["y_zero"], a["y_media"], b["y_media"], reduction=True)

    rods, inner = read("2D(c)"), read("2E(c)")

    def predict(r, i):
        return {"Nulo": 0.0, "Completa": 1.0, "WT": (r + i) / 2, "Bastonetes": r}

    forecast = predict(rods[0], inner[0])
    target = read("5E")
    scores = _score(forecast, target[0])
    for name, item in scores.items():
        errors = [predict(r, i)[name] - t for r, i, t in product(rods[1:], inner[1:], target[1:])]
        low = 0.0 if min(errors) <= 0 <= max(errors) else min(map(abs, errors))
        item["erro_extremos_2px"] = [low, max(map(abs, errors))]
    return {
        "redução_e_extremos_2px": {
            "bastonetes WT": rods,
            "neurônios internos WT": inner,
            "bastonetes P23H": target,
        },
        "teste_P23H": scores,
    }


def _xue(root):
    data = _rows(root, XUE, "painel", "meio")

    def read(panel, medium):
        r = data[panel, medium]
        return _bar(r["y_zero"], r["y_controle"], r["y_teste"])

    anchor = read("4B", "lactato")
    arms = {key: read("4B", key) for key in ("glicose", "piruvato")}
    estimates = {"Nulo": (1.0, 1.0, 1.0), "Lactato": anchor}
    errors = {}
    for key, (pred, low, high) in estimates.items():
        errors[key] = [
            fmean(abs(pred - x) for x, _, _ in arms.values()),
            fmean(max(0.0, low - b, a - high) for _, a, b in arms.values()),
            fmean(max(high - a, b - low) for _, a, b in arms.values()),
        ]
    x, y = read("4C", "lactato"), read("4C", "piruvato")
    return {
        "4B_razão_e_extremos_2px": {**arms, "lactato": anchor},
        "4B_MAE_e_extremos_2px": errors,
        "4C_lactato_menos_piruvato_e_extremos_2px": [x[0] - y[0], x[1] - y[2], x[2] - y[1]],
    }


def feng_predictions(nad_base, nad_test, nad_ref, atp_base, atp_ref):
    """Somente entradas de ancoragem, sem o alvo de ATP."""
    if not all(math.isfinite(x) and x > 0 for x in (nad_base, nad_test, nad_ref, atp_base, atp_ref)):
        raise ValueError("Média inválida")
    ref = atp_ref / atp_base
    if nad_ref == nad_base:
        raise ValueError("Reta RDY–RCS não identificada")
    return {
        "Persistência": 1.0,
        "Restauração RDY": ref,
        "Proporcional": nad_test / nad_base,
        "Reta RDY–RCS": 1 + (ref - 1) * (nad_test - nad_base) / (nad_ref - nad_base),
    }


def _feng(root):
    groups = _rows(root, F5 + "feng_grupos.csv", "ensaio", "grupo")

    def mean(test, group):
        return float(groups[test, group]["media"])

    base = mean("ATP", "RCS+water")
    forecasts = feng_predictions(
        mean("NAD+", "RCS+water"),
        mean("NAD+", "RCS+NMN"),
        mean("NAD+", "RDY+water"),
        base,
        mean("ATP", "RDY+water"),
    )
    # F5: previsões históricas congeladas. Nenhum ajuste ou seleção nestes arquivos.
    history = _rows(root, F5 + "atp_previsoes.csv", "modelo")
    ranges = {}
    for key in (*MODELS, "M3 somente N"):
        row = history[key]
        forecasts[key] = float(row["previsto"])
        ranges[key] = [float(row[k]) for k in ("q025_premissas", "q975_premissas")]
    target = mean("ATP", "RCS+NMN") / base
    scores = _score(forecasts, target)
    for key, score in scores.items():
        if not math.isclose(
            score["erro_absoluto"], float(history[key]["erro_absoluto"]), rel_tol=0, abs_tol=1e-7
        ):
            raise ValueError("Erro de ATP diverge da Fase 5")
    ratios = _rows(root, F5 + "feng_razoes.csv", "ensaio")
    return {
        "razão_ATP": target,
        "razão_NAD+": forecasts["Proporcional"],
        "teste_ATP_RCS": scores,
        "intervalos_premissas_F5": ranges,
        "intervalo_ATP_linhas_F5": [float(ratios["ATP"][k]) for k in ("q025_linhas", "q975_linhas")],
    }


def _p4(root, beta):
    """Transferência posterior de Feng para P4. A segunda escala é uma auditoria."""
    rows = _rows(root, EXT + "razoes.csv", "contraste", "analito")
    frozen = _rows(root, EXT + "previsoes.csv", "contraste", "modelo")
    results = {}
    for scale in ("P4", "P4 relativo"):
        x = float(rows[scale, "NAD+"]["razao"])
        forecasts = {"Proporcional": x, "Reta RCS": 1 + beta * (x - 1), "Persistência": 1.0}
        target = float(rows[scale, "ATP"]["razao"])
        results[scale] = _score(forecasts, target)
    row = frozen["P4", "Proporcional a NAD+"]
    results["intervalo_ganho_proporcional_F5"] = [
        float(row[k]) for k in ("ganho_q025_animais", "ganho_q975_animais")
    ]
    return results


def _diagnostics(root):
    params = _rows(root, F4 + "parametros.csv", "parametro")
    sensitivity = _rows(root, F4 + "sensibilidade_global.csv", "modelo", "parametro")
    lactate = _rows(root, F5 + "lactato_simulado.csv", "modelo")
    local, global_f4 = {}, {}
    for key, value in CENTER.items():
        if abs(value - fmean(float(params[key][k]) for k in ("inferior", "superior"))) > 1e-12:
            raise ValueError("Centro diferente da Fase 4")
        global_f4[key] = float(sensitivity["M3", key]["rho"])
        up, down = ({key: value + delta} for delta in (1e-5, -1e-5))
        local[key] = (
            advance(initial(up), 4, params=up)["A"] - advance(initial(down), 4, params=down)["A"]
        ) / 2e-5
    return {
        "M3_derivadas_locais": local,
        "M3_Spearman_global_F4": global_f4,
        "M3_erro_refinamento_centro": abs(
            advance(initial(), 4)["A"] - advance(initial(), 4, step=0.01)["A"]
        ),
        "mediana_delta_A_com_lactato_F5": {m: float(lactate[m]["mediana"]) for m in MODELS},
    }


def analyze(root: Path):
    w, f, x = _woeg(root), _feng(root), _xue(root)
    # Na extensão, o contraste de Feng passou a ser calibração, antes do teste em P4.
    p4 = _p4(root, (f["razão_ATP"] - 1) / (f["razão_NAD+"] - 1))
    scores = f["teste_ATP_RCS"]
    return {
        "title": "Energia de fotorreceptores",
        "summary": "Em Feng, prever ATP pela razão de NAD+ errou mais que manter o controle. "
        "Em Wögenstein, a referência de bastonetes WT superou a média WT. "
        "Em Xue, a direção do repórter em cones mudou entre glicose e lactato.",
        "limitations": [
            "Condições agregadas e retrospectivas. Os ensaios têm sistemas e escalas distintos.",
            "Imagens e cortes não definem animais independentes. ±2 px mede apenas precisão de leitura.",
            "M0–M4 não são calibrados em cones. Um valor final não identifica dez parâmetros.",
            "Em P4 o ganho proporcional muda de sinal com a escala e o intervalo primário inclui zero.",
        ],
        "metrics": [
            {
                "label": "ATP RCS · " + name,
                "value": scores[name]["erro_absoluto"],
                "unit": "erro absoluto da razão",
            }
            for name in ("Persistência", "Proporcional", "Restauração RDY", *MODELS)
        ],
        "details": {
            "Feng · retina de rato RCS": f,
            "Wögenstein · inclinação do sensor": w,
            "Xue · PercevalHR em cones rd1": x,
            "Sokolov · retina P4": p4,
            "H01 · sintético": _diagnostics(root),
        },
    }
