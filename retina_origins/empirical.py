"""Contrastes exploratórios. Nenhum conjunto é uma reserva externa."""

import csv
import json
from statistics import fmean, stdev

import numpy as np
from scipy.stats import ttest_ind

from retina_lab import ROOT
from retina_lab.adapters import rho
from retina_matrix.validation import check

from . import DATA


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def holdout(x, y, groups):
    """Ridge de penalidade 1. Padronização por treino e intercepto livre."""
    predictions = np.empty(len(y))
    check(len(set(groups)) > 1, "Um único bloco")
    for g in sorted(set(groups)):
        train = groups != g
        a, b = x[train], y[train]
        center, scale = a.mean(axis=0), a.std(axis=0)
        scale[scale == 0] = 1
        z = (a - center) / scale
        coef = np.linalg.solve(z.T @ z + np.eye(x.shape[1]), z.T @ (b - b.mean()))
        predictions[~train] = b.mean() + ((x[~train] - center) / scale) @ coef
    return predictions


def compare(rows, block):
    y = np.array([float(r["resposta"]) for r in rows])
    positions = np.array([r["posicao"] for r in rows])
    groups = np.array([r[block] for r in rows])
    keys = sorted(set(positions), key=int)
    errors = {}
    for name, fields in {"media": (), "T": ("T",), "escuro": ("escuro_UA",),
                         "ambos": ("T", "escuro_UA")}.items():
        x = np.array([[float(row[f]) for f in fields] for row in rows])
        residual = abs(y - holdout(x, y, groups))
        errors[name] = np.array([residual[positions == k].mean() for k in keys])
    gain = errors["T"] - errors["ambos"]
    # As posições são os votos, mesmo quando um segmento inteiro ficou de fora.
    result = dict(n=len(y), positions=len(keys), blocks=len(set(groups)),
                  mae={k: v.mean() for k, v in errors.items()}, gain=gain.mean())
    if block == "posicao":
        rng = np.random.Generator(np.random.PCG64(4701))
        boot = rng.choice(gain, (10000, len(keys))).mean(axis=1)
        result["ci_fixed"] = np.quantile(boot, [.025, .975]).tolist()
    return result


def p1():
    historical = rho.analyze(ROOT)["details"]
    rows = [r for r in read_rows(ROOT / "resultados/fase5_ext/rho/pares.csv")
            if r["painel"] == "dirigido"]
    check(len(rows) == len({r["troca"] for r in rows}) == 34, "Painel de Scott")
    position, segment = (compare(rows, k) for k in ("posicao", "segmento"))
    minus = compare([r for r in rows if r["troca"] != "L125R"], "posicao")
    mae = position["mae"]
    check(abs(mae["T"] - historical["Scott por posição"]["MAE"]["T"]) < 1e-8,
          "Baseline de tráfego divergente")
    passes = (position["ci_fixed"][0] > 0 and min(segment["gain"], minus["gain"]) > 0
              and mae["ambos"] < min(mae["media"], mae["escuro"]))
    return dict(position=position, segment=segment, without_L125R=minus,
                incremental_gain_supported=bool(passes), unit="razão WT do repórter",
                archived_transfer=historical["Transferência"]["MAE"],
                chen=historical["Chen"])


def p2(groups):
    wt, mutant = groups
    check(len(wt) == len(mutant) == 3, "Denominador de Megaw")
    ratios = [fmean(mutant) / fmean(wt[:i] + wt[i + 1:]) for i in range(len(wt))]
    ratios += [fmean(mutant[:i] + mutant[i + 1:]) / fmean(wt) for i in range(len(mutant))]
    return dict(unit="PRCD/α-tubulina", mean=list(map(fmean, groups)),
                sd=list(map(stdev, groups)), ratio=fmean(mutant) / fmean(wt),
                leave_one=[min(ratios), max(ratios)],
                # log N = log entrada + log duração em equilíbrio local
                stock_rank=int(np.linalg.matrix_rank([[1., 1.]])), parameters=2)


def contrast(groups, endpoint):
    control, treated = groups
    result = dict(n=list(map(len, groups)), mean=list(map(fmean, groups)),
                  sd=list(map(stdev, groups)), delta=fmean(treated) - fmean(control))
    if endpoint != "onl_um":
        test = ttest_ind(treated, control, equal_var=False)
        result["welch95"] = list(test.confidence_interval())
        if endpoint == "cone_uV":
            result["review_bonferroni"] = list(test.confidence_interval(1 - .05 / 3))
    return result


def p4(block):
    """Desafio de direção. Um DP é um cenário, nunca um intervalo da diferença."""
    rows = []
    for label in ("3PG", "Pyruvate", "Lactate"):
        for time in ("30", "90"):
            row = {"m3": label, "seconds": int(time)}
            for tissue in ("retina", "epr_coroide"):
                (c, sc), (k, sk) = block[tissue][label][time]
                row[tissue] = dict(delta=k-c, sensitivity=[max(0, k-sk)-(c+sc),
                                                          k+sk-max(0, c-sc)])
            row["predicted_signs"] = row["retina"]["delta"] > 0 > row["epr_coroide"]["delta"]
            row["stable"] = (row["retina"]["sensitivity"][0] > 0
                             > row["epr_coroide"]["sensitivity"][1])
            rows.append(row)
    # Mesmo acúmulo dL = entrada - saída se somarmos a mesma taxa a ambas.
    return dict(unit="pmol/µg de proteína", contrasts=rows,
                common_direction=all(row["predicted_signs"] for row in rows),
                balance_rank=int(np.linalg.matrix_rank([[1., -1.]])), parameters=2)


def p5(rows):
    out = {}
    for r in rows:
        name = r["modelo"]
        check(name not in out, "Modelo repetido")
        out[name] = {}
        for key in ("cGMP", "calpaina", "TUNEL"):
            check(0 <= float(r[key]) <= 100 and float(r["ep_" + key]) >= 0
                  and int(r["n_" + key]) >= 2, "Marginal inválida")
        for key in ("cGMP", "calpaina"):
            t, m = float(r["TUNEL"]), float(r[key])
            lower = max(0, t - 2 * float(r["ep_TUNEL"]))
            upper = min(100, m + 2 * float(r["ep_" + key]))
            # Sensibilidade pós-revisão ao arredondamento das quatro marginais.
            out[name][key] = dict(gap=t-m, adverse=lower-upper,
                                  adverse_minus_rounding=lower-upper-0.030)
    return dict(unit="pontos percentuais da ONL", models=out)


def analyze():
    data = json.loads((DATA / "medidas.json").read_bytes())
    return {
        "P1": p1(),
        "P2": p2(data["PRCD"]),
        "P3": {key: {age: contrast(arms, key) for age, arms in data[key].items()}
               for key in ("cone_uV", "rod_uV", "onl_um")},
        "P4": p4(data["m3_pmol_ug"]),
        "P5": p5(read_rows(DATA / "picos.csv")),
    }
