"""Avaliação offline de séries de ATeam1.03 em bastonetes, com partições explícitas.

Não inferir identidade de animal a partir de nome de arquivo, região ou fatia.
O CSV deve ser preparado e autorizado pelo custodiante no ambiente de análise.
"""

from __future__ import annotations

from collections import defaultdict
import csv
import hashlib
import io
import math
from pathlib import Path
import re
from statistics import fmean

import numpy as np

from .energy_model import fit, metrics


COLUMNS = (
    "kind",
    "study",
    "protocol",
    "control_sha256",
    "sensor",
    "region",
    "genotype",
    "strain",
    "age_weeks",
    "condition",
    "group",
    "batch",
    "animal",
    "session",
    "slice",
    "minute",
    "lifetime_ns",
    "noise_ns",
    "drift_ns_min",
)
FIXED = ("kind", "study", "protocol", "control_sha256", "sensor", "region")
PRIMARY = ("mae_ns", "rmse_ns", "bias_ns", "slope_error_ns_min")
GROUPS = ("train", "interval", "test", "transfer")


def _parse(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("Cabeçalho incompatível com o contrato de séries ATeam1.03.")
    curves = defaultdict(dict)
    signatures = {}
    parties = {}
    ages = defaultdict(set)
    for row in reader:
        if None in row or not all(row.get(k) and row[k] == row[k].strip() for k in COLUMNS):
            raise ValueError("Campos ausentes ou ambíguos no CSV.")
        label = row["group"]
        if (
            label not in GROUPS
            or row["sensor"] != "ATeam1.03"
            or row["region"] != "mouse_rods"
            or row["genotype"] != ("P23H/+" if label == "transfer" else "WT")
            or row["kind"] not in ("synthetic", "retrospective")
            or row["condition"] not in ("depletion", "lactate")
            or not re.fullmatch("[a-f0-9]{64}", row["control_sha256"])
        ):
            raise ValueError("Domínio, grupo ou referência de controle incompatível.")
        for field in ("batch", "animal"):
            if parties.setdefault((field, row[field]), label) != label:
                raise ValueError("Partições compartilham lote ou animal.")
        # Não confundir linhagem de base com efeito de genótipo, nem agrupar estudos.
        for key, fields in (
            (("study",), FIXED),
            (("group", row["genotype"]), ("strain",)),
            (("animal", row["animal"]), ("genotype", "age_weeks", "strain")),
            (("session", row["animal"], row["session"]), ("batch", "drift_ns_min")),
        ):
            signature = tuple(row[f] for f in fields)
            if signatures.setdefault(key, signature) != signature:
                raise ValueError("Metadados conflitantes. Separe estudos, fundos e protocolos.")
        t, y, s, drift, age = [
            float(row[x]) for x in ("minute", "lifetime_ns", "noise_ns", "drift_ns_min", "age_weeks")
        ]
        if (
            not all(map(math.isfinite, (t, y, s, drift, age)))
            or min(y, s, age) <= 0
            or t < -3.5
            or t > 20
        ):
            raise ValueError("Tempo, idade, incerteza ou leitura fora do domínio.")
        ages[row["condition"], label].add(age)
        key = tuple(row[x] for x in ("condition", "group", "animal", "session", "slice", "batch"))
        if t in curves[key]:
            raise ValueError("Instante duplicado na série.")
        curves[key][t] = (y, s, drift)
    if not curves:
        raise ValueError("CSV sem leituras.")
    return curves, signatures[("study",)][0], ages


def _weights(keys):
    """Mesmo peso de cada animal, depois sessão e fatia."""
    sessions = defaultdict(set)
    slices = defaultdict(int)
    for animal, session, _, _ in keys:
        sessions[animal].add(session)
        slices[animal, session] += 1
    return np.array([1 / len(sessions[a]) / slices[a, s] for a, s, _, _ in keys])


def _block(block, t):
    # Cada fatia usa apenas o próprio basal e deriva independente da resposta.
    keys = sorted(block)
    initial = []
    y = []
    sigma = []
    bases = []
    pre = t < 0
    for key in keys:
        if sorted(block[key]) != list(t):
            raise ValueError("Grades de tempo diferentes ou série incompleta.")
        z, noise, drift = np.asarray([block[key][m] for m in t]).T
        corrected = z - drift * t
        b = np.average(corrected[pre], weights=1 / noise[pre] ** 2)
        if b <= 0 or np.min(corrected) <= 0:
            raise ValueError("Controle de deriva incompatível com o basal.")
        initial.append(b)
        bases.append(b + drift[~pre] * t[~pre])
        y.append(z[~pre])
        sigma.append(noise[~pre])
    return (
        keys,
        np.asarray(initial),
        np.asarray(y),
        np.asarray(sigma),
        np.asarray(bases),
        _weights(keys),
    )


def _train(block, t):
    keys, _, y, sigma, bases, w = _block(block, t)
    if len({k[0] for k in keys}) < 2:
        raise ValueError("São necessários pelo menos dois animais no treino.")
    challenge = t[t >= 0]
    delta = y - bases
    common = np.average(delta, weights=w, axis=0)
    # Correlação estimada apenas no treino, em intervalos uniformes.
    z = (delta - common) / sigma
    x = z[:, :-1]
    magnitude = float(np.sum(w[:, None] * x * x))
    rho = (
        float(np.clip(np.sum(w[:, None] * x * z[:, 1:]) / magnitude, 0, 0.95))
        if magnitude > 1e-14
        else 0.0
    )
    result = fit(challenge, delta, sigma, rho, w)
    if result.jacobian_rank < 3 or result.constrained:
        raise ValueError("Ajuste não identificável ou dependente dos limites.")
    # Heterogeneidade observada após corrigir o basal de cada sessão.
    # Sem replicação não identificamos a componente de sessão.
    sessions = defaultdict(list)
    for key, response in zip(keys, delta):
        sessions[key[:2]].append(response)
    per_animal = defaultdict(list)
    for (animal, _), responses in sessions.items():
        per_animal[animal].append(np.mean(responses, axis=0))
    animal_variance = np.var([np.mean(v, axis=0) for v in per_animal.values()], axis=0, ddof=1)
    repeated = [np.var(v, axis=0, ddof=1) for v in per_animal.values() if len(v) > 1]
    spread = dict(
        animals_with_repeats=len(repeated),
        between_animal_rms_ns=math.sqrt(float(np.mean(animal_variance))),
        within_animal_session_rms_ns=math.sqrt(float(np.mean(repeated))) if repeated else None,
    )
    return (result, rho, common, np.average(y, weights=w, axis=0)), spread


def _predict(model, tt, b, bases):
    # Intencionalmente não recebe y do bloco reservado.
    fit_model, _, average, raw = model
    stack = np.array([fit_model.predict(tt, 1, i) - 1 for i in range(len(fit_model.alternatives))])
    pred = dict(
        model=bases + fit_model.predict(tt, 1) - 1,
        persistence=np.repeat(b[:, None], len(tt), axis=1),
        aligned=bases + average,
        raw=np.broadcast_to(raw, bases.shape),
    )
    if min(np.min(p) for p in pred.values()) <= 0:
        raise ValueError("A calibração resulta em previsão não física.")
    return pred, bases + np.min(stack, axis=0), bases + np.max(stack, axis=0)


def _residuals(block, t, model):
    keys, b, y, _, bases, w = _block(block, t)
    tt = t[t >= 0]
    pred, lo, hi = _predict(model, tt, b, bases)
    by_animal = {}
    for i, (animal, _, _, batch) in enumerate(keys):
        record = by_animal.setdefault(
            animal, dict(worst=0.0, metrics=defaultdict(float), batches=set())
        )
        record["batches"].add(batch)
        record["worst"] = max(record["worst"], float(np.max(np.maximum(lo[i] - y[i], y[i] - hi[i]))))
        for name, p in pred.items():
            result = metrics(tt, y[i], p[i])
            for field in PRIMARY:
                record["metrics"][name + "_" + field] += w[i] * result[field]
    return by_animal, float(np.average((hi - lo).mean(axis=1), weights=w))


def _summary(block, t, model, radius):
    animals, width = _residuals(block, t, model)
    count = len(animals)
    fields = next(iter(animals.values()))["metrics"]
    scores = {field: fmean(a["metrics"][field] for a in animals.values()) for field in fields}
    gains = {}
    model_ci = None
    if count >= 2:
        rng = np.random.default_rng(314159)
        fields = ("model", "persistence", "aligned", "raw")
        mae = np.array([[a["metrics"][name + "_mae_ns"] for name in fields] for a in animals.values()])
        # Uma única reamostragem pareada por animal atende a todos os contrastes.
        sample = np.asarray(
            [np.mean(mae[rng.integers(0, count, size=count)], axis=0) for _ in range(2000)]
        )
        model_ci = np.quantile(sample[:, 0], [0.025, 0.975]).tolist()
        for i, name in enumerate(fields[1:], start=1):
            d = mae[:, i] - mae[:, 0]
            values = sample[:, i] - sample[:, 0]
            gains[name] = dict(mean_ns=fmean(d), ci95_ns=np.quantile(values, [0.025, 0.975]).tolist())
    intervals = None
    if radius is not None:
        intervals = dict(
            target=0.9,
            mean_width_ns=width + 2 * radius,
            whole_animal_coverage=fmean(int(a["worst"] <= radius) for a in animals.values()),
        )
    return dict(
        animals=count,
        batches=len(set.union(*(a["batches"] for a in animals.values()))),
        scores=scores,
        model_mae_ci95_ns=model_ci,
        gain_over=gains,
        intervals=intervals,
    )


def evaluate_csv(path):
    """Calibração exploratória offline. Sem liberação automática, exportação de IDs ou persistência."""
    data = Path(path).read_bytes()
    curves, kind, ages = _parse(data)
    conditions = defaultdict(lambda: defaultdict(dict))
    for (condition, role, *key), curve in curves.items():
        conditions[condition][role][tuple(key)] = curve
    output = {}
    for condition, blocks in sorted(conditions.items()):
        if not {"train", "test"} <= blocks.keys():
            raise ValueError("Exige treino e teste separados na mesma condição.")
        t = np.array(sorted(next(iter(blocks["train"].values()))))
        window = t[t >= 0]
        if (
            len(t) - len(window) < 3
            or len(window) < 6
            or not np.allclose(np.diff(window), np.diff(window)[0], rtol=1e-4, atol=1e-6)
        ):
            raise ValueError("Exige três basais e pelo menos seis pontos pós-basais uniformes.")
        model, spread = _train(blocks["train"], t)
        radius = None
        ncal = 0
        if "interval" in blocks:
            independent, _ = _residuals(blocks["interval"], t, model)
            ncal = len(independent)
            k = math.ceil(0.9 * (ncal + 1))
            if k <= ncal:
                radius = sorted(a["worst"] for a in independent.values())[k - 1]
        tests = {
            k: _summary(blocks[k], t, model, radius if k == "test" else None)
            for k in ("test", "transfer")
            if k in blocks
        }
        output[condition] = dict(
            fit=model[0].describe(),
            rho_train=model[1],
            training_spread=spread,
            age_weeks={
                role: [min(ages[condition, role]), max(ages[condition, role])]
                for role in sorted(blocks)
            },
            train_animals=len({k[0] for k in blocks["train"]}),
            interval_animals=ncal,
            window_min=[float(window[0]), float(window[-1])],
            evaluations=tests,
        )
    return dict(
        origin=kind,
        fidelity="F1" if kind == "synthetic" else "EXPLORATÓRIO",
        calibrated=False,
        sha256=hashlib.sha256(data).hexdigest(),
        conditions=output,
        notes=[
            "Cada animal e lote só aparece numa partição. Critérios de suficiência e independência requerem revisão.",
            "O hash do controle é declarado no arquivo. A compatibilidade do controle externo deve ser auditada.",
            "Intervalos de bootstrap são condicionais ao ajuste e à independência dos animais, inclusive entre lotes.",
            "Sem margem de erro registrada e confirmação externa, esta análise não libera uso preditivo.",
            "A recuperação exige uma janela própria. Dados de recuperação não participam deste ajuste.",
        ],
    )
