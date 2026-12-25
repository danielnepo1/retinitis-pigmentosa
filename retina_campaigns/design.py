"""Candidate projects from measurements, never from the hidden state."""

from collections import defaultdict

from retina_lab.core.experiment import template
from retina_lab.core.identity import digest, encode, stream

MISSIONS = {
    "B": (
        "Energia dos fotorreceptores",
        "Onde as previsões de ATP dos cinco modelos de energia divergem?",
    ),
    "A": (
        "Tráfego e função de RHO",
        "Uma mudança isolada do tráfego se distingue de uma mudança de sinal?",
    ),
    "C": ("Glia e regeneração", "O marcador consegue separar os dois destinos gliais propostos?"),
    "D": ("Integração multiescala", "Que ligações entre os três domínios têm observações conjuntas?"),
}
MODELS = {"A": ["linear"], "B": ["M0", "M1", "M2", "M3", "M4"], "C": ["linear"]}
OBS = {"A": "trafego", "B": "A", "C": "marcador"}
NAMES = {
    "A": "ATP",
    "N": "Fração NAD+",
    "trafego": "Tráfego",
    "sinal": "Sinalização",
    "abundancia": "Abundância",
    "marcador": "Marcador",
    "sobrevivencia": "Sobrevivência",
}
LIMITS = {"A": 0.5, "B": 1.0, "C": 0.5}
POLICIES = {"adaptive": "Adaptativa", "fixed": "Grade fixa", "random": "Aleatória"}
GRID = 32


def keys(mission):
    return "BAC" if mission == "D" else mission


def settings(data):
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("mission"), str)
        or data["mission"] not in MISSIONS
    ):
        raise ValueError("Choose A, B, C or D.")
    k = data["mission"]
    p = dict(
        mission=k,
        policy="adaptive",
        seed=42,
        replicas=8,
        limit={"B": 30, "A": 8, "C": 8, "D": 42}[k],
        cpu=120,
        disk_mb=64,
        memory_mb=512,
    )
    if set(data) - set(p):
        raise ValueError("Fields not allowed in the plan")
    p.update(data)
    if not isinstance(p["policy"], str) or p["policy"] not in POLICIES:
        raise ValueError("Unknown strategy")
    for field, a, b in [
        ("limit", 1, 100),
        ("replicas", 2, 32),
        ("seed", 0, 2147483647),
        ("cpu", 1, 3600),
        ("disk_mb", 1, 512),
        ("memory_mb", 128, 2048),
    ]:
        if type(p[field]) is not int or not a <= p[field] <= b:
            raise ValueError(f"{field} deve estar entre {a} and {b}.")
    return p


def fingerprint(obj):
    return digest(encode(obj))


def protocol(p, design):
    key = design["key"]
    fixed = template(key)
    fixed["seed"] = p["seed"]
    fixed["resource_budget"]["replicas"] = p["replicas"]
    fixed["mechanism"] = design["mechanism"]
    fixed["intervention_or_parameter_change"]["strength"] = design["strength"]
    return fixed


def sample(result, observable, t=4, group="cenario"):
    return next(
        (
            r["mean"]
            for r in result["analysis"]["series"]
            if r["observable"] == observable and r["time"] == t and r["group"] == group
        ),
        None,
    )


def by_level(history, key):
    rows = defaultdict(dict)
    for job in history:
        d = job["design"]
        if d["key"] == key:
            rows[d["index"]][d["mechanism"]] = job
    return rows


def choose(p, key, done):
    """Choose range. Limit the influence of an atypical measurement."""
    available = sorted(set(range(GRID + 1)) - set(done))
    if not available:
        return None
    # The maximum level shall be reserved for the evaluation of the candidates.
    if not done:
        return GRID, "Reserva sintética independente da seleção do próximo desenho."
    if p["policy"] == "random":
        return stream(p["seed"], key, "selection", len(done)).choice(
            available
        ), "Sorteio sem reposição."
    if len(done) < 4:
        return (GRID, 0, GRID - 1, GRID // 2)[len(done)], "Ponto de referência da faixa de exploração."
    ordered = sorted(set(done) - {GRID})
    spans = []
    for a, b in zip(ordered, ordered[1:]):
        if b - a < 2:
            continue
        changes = []
        for model in MODELS[key]:
            for t in range(1, 5):
                x, y = (sample(done[j][model], OBS[key], t) for j in (a, b))
                if None not in (x, y):
                    changes.append(abs(x - y))
        effect = max(changes, default=0)
        score = (b - a) * (1 + min(1, effect * 5) if p["policy"] == "adaptive" else 1)
        spans.append((score, -a, b, effect))
    _, neg, b, effect = max(spans)
    note = (
        f"Refinar intervalo com variação máxima observada de {effect:.4f} u.a."
        if p["policy"] == "adaptive"
        else "Bisseção do maior intervalo livre."
    )
    return (b - neg) // 2, note


def next_design(p, history):
    """A round brings together mechanisms in the same increment, only use previous rounds to decide."""
    groups = keys(p["mission"])
    width = sum(len(MODELS[k]) for k in groups)
    index = len(history) % width
    for k in groups:
        if index < len(MODELS[k]):
            break
        index -= len(MODELS[k])
    grid = by_level(history, k)
    mech = MODELS[k][index]
    complete = {j: series for j, series in grid.items() if len(series) == len(MODELS[k])}
    selection = choose(p, k, complete)
    if selection is None:
        return None
    j, reason = selection
    u = j / GRID * LIMITS[k]
    # Prospective secondary hypothesis in new intensity. Local convexity vs constancy.
    lower = [i for i in complete if i < j]
    upper = [i for i in complete if j < i < GRID]
    obs = OBS[k]
    challenge = None
    if lower and upper:
        a, b = max(lower), min(upper)
        options = []
        for t in range(1, 5):
            x, y = (sample(complete[i][mech], obs, t) for i in (a, b))
            if None not in (x, y):
                linear = x + (y - x) * (j - a) / (b - a)
                options.append((abs(linear - x), t, x, linear))
        if options:
            gap, t, x, linear = max(options)
            challenge = dict(
                time=t,
                observable=obs,
                constant=x,
                linear=linear,
                gap=gap,
                question=f"Em τ={t}, {NAMES[obs]} com incremento {u:g} se aproxima mais da interpolação ou da constância?",
                rule="Menor erro absoluto na nova leitura, com vantagem > 0,021 u.a. Margem sintética, sem inferência biológica.",
            )
    return dict(
        key=k,
        index=j,
        strength=u,
        mechanism=mech,
        reason=reason,
        challenge=challenge,
        design_id=fingerprint([k, mech, u, obs, challenge]),
        round=len(history) // width + 1,
    )


def observed(job, design):
    analysis = job["analysis"]
    result = dict(
        design=design,
        run_id=job["manifest"]["id"],
        sha256=job["sha256"],
        analysis=analysis,
        n=len(job["readings"]),
        qc={},
        test=None,
    )
    for reading in job["readings"]:
        qc = reading["qc"]
        result["qc"][qc] = result["qc"].get(qc, 0) + 1
    target = design["challenge"]
    if target:
        val = sample(result, target["observable"], target["time"])
        if val is not None:
            gain = abs(val - target["constant"]) - abs(val - target["linear"])
            decision = (
                "Interpolação"
                if gain > 0.021
                else ("Constância" if gain < -0.021 else "Indistinguíveis")
            )
            result["test"] = dict(value=val, gain=gain, decision=decision)
        else:
            result["test"] = dict(value=None, gain=None, decision="Sem observação")
    return result


def candidate_rows(history):
    grouped = defaultdict(list)
    for item in history:
        d = item["design"]
        for t in range(5):
            value = sample(item, OBS[d["key"]], t)
            if value is not None:
                grouped[d["key"], d["mechanism"]].append(
                    dict(strength=d["strength"], time=t, value=value, mechanism=d["mechanism"])
                )
    return grouped


def findings(history):
    out = []
    for key in "BAC":
        grid = by_level(history, key)
        if not grid:
            continue
        full = [g for g in grid.values() if len(g) == len(MODELS[key])]
        if not full:
            out.append("Rodada incompleta. Faltam mecanismos para comparação pareada.")
        elif key == "B":
            gaps = []
            for g in full:
                values = [sample(g[m], "A") for m in MODELS[key]]
                if None not in values:
                    gaps.append((max(values) - min(values), g["M0"]["design"]["strength"]))
            if gaps:
                gap, u = max(gaps)
                out.append(
                    f"Maior separação final de ATP entre M0–M4 de {gap:.5f} u.a. no incremento {u:g}."
                )
            if all(g["M3"]["analysis"] == g["M4"]["analysis"] for g in full):
                out.append(
                    "M3 e M4 coincidiram com a mesma capacidade. Um ATP final não identifica os dez parâmetros."
                )
        else:
            label = (
                "discordância entre tráfego e sinal" if key == "A" else "ambiguidade do marcador glial"
            )
            count = sum(
                ("discordam" if key == "A" else "não distingue") in g["linear"]["analysis"]["decision"]
                for g in full
            )
            out.append(
                f"{count} de {len(full)} cenários com {label}. Esse comportamento é imposto pelas equações."
            )
    tests = [r["test"] for r in history if r["test"]]
    if tests:
        out.append(
            f"{len(tests)} desafios de previsão em incrementos novos, {sum(t['decision'] == 'Indistinguíveis' for t in tests)} sem distinção pela margem sintética."
        )
    return out
