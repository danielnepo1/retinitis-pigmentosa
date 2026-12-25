"""Matrix 3 · reanalysis of Wögenstein curves and series intake per animal."""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
from pathlib import Path

import numpy as np

from .energy_model import fit, metrics
from .energy_series import evaluate_csv as evaluate_csv

from retina_english import source
ROOT = source()
TRACE = "manifests/matrix/energy_traces.json"
SUPPLEMENT = "manifests/matrix/energy_supplement.json"
POINTS = "manifests/fase5/metab_leituras.csv"
INVENTORY = "manifests/fase5/metab_dryad.csv"
HASHES = {
    SUPPLEMENT: "3743c524ad5c0d77435be92ba4110d27edfabeb10b735c7c02cdedba346c68b0",
    TRACE: "46011a9d5512e92ed86c137ab0be02e49720047846962b07b8a1670009a0faae",
    POINTS: "370ea641d79f8bea2fa475b89809b203104592922eea4debd91616fdbe7bcc0e",
    INVENTORY: "55476fedb9aa1c654bb4fdb24f5b93cd472539616cd3bf20d5d7ec55bcbce721",
}
SWITCH_MIN = 3.5


def _read(name):
    data = (ROOT / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Fonte de energia divergente: {name}")
    return data.decode("utf-8")


def _points(panel, source=2):
    y14, y24 = panel["y_1p4_2p4ns"]
    points = np.asarray(panel["points"], dtype=float)
    if points.shape != (54, 5) or not np.all(points[:, 0] == np.arange(3, 57) * 25):
        raise ValueError("Time grid incompatible with editing.")
    t = points[:, 0] / 60
    y = 1.4 + (points[:, source] - y14) / (y24 - y14)
    return t, y


def _slopes():
    records = list(csv.DictReader(io.StringIO(_read(POINTS))))
    groups = []
    for i in range(0, len(records), 2):
        a, b = records[i : i + 2]
        if a["painel"] != b["painel"] or a["y_zero"] != b["y_zero"]:
            raise ValueError("Origin of incompatible scale.")
        y0 = float(a["y_zero"])
        mult = float(a["escala_topo"]) / (y0 - float(a["y_topo"]))
        s, t = float(a["y_media"]), float(b["y_media"])
        sensitivity = [
            1 - (y0 + p - t - q) / (y0 + p - s - r) for p, q, r in itertools.product((-2, 2), repeat=3)
        ]
        groups.append(
            dict(
                panel=a["painel"],
                group=a["genotipo"] + " · " + a["classe"],
                minutes=int(a["aglicemia_min"]),
                slices=[int(x["cortes"]) for x in (a, b)],
                animals=[int(x["animais"]) for x in (a, b)],
                without_ns_min=(y0 - s) * mult,
                with_ns_min=(y0 - t) * mult,
                reduction=1 - (y0 - t) / (y0 - s),
                pixel_sensitivity=[min(sensitivity), max(sensitivity)],
            )
        )
    return groups


def _forecast(t, wt, baseline):
    """Adjustment and predictions of not receive post-base values from the test group."""
    if not np.isfinite(baseline).all() or len(baseline) != np.sum(t < SWITCH_MIN):
        raise ValueError("Baseball incomplete or contaminated.")
    train = wt[t >= SWITCH_MIN]
    time = t[t >= SWITCH_MIN] - SWITCH_MIN
    wt_baseline = wt[t < SWITCH_MIN].mean()
    base = float(np.mean(baseline))
    template = train - wt_baseline
    candidate = fit(time, template)
    estimates = candidate.predict(time, base)
    solutions = np.array([candidate.predict(time, base, i) for i in range(len(candidate.alternatives))])
    return dict(
        predicted=estimates,
        persistence=np.full(len(time), base),
        raw=train,
        aligned=base + template,
        fit=candidate.describe(),
        max_solution_spread_ns=np.ptp(solutions, axis=0).max(),
    )


def _curve(panels, train, test, condition):
    t, wt = _points(panels[train])
    tt, disease = _points(panels[test])
    if not np.array_equal(t, tt):
        raise ValueError("Incompatible times.")
    pre = t < SWITCH_MIN
    prediction = _forecast(t, wt, disease[pre])
    pred = prediction["predicted"]
    actual = disease[~pre]
    time = t[~pre]
    scores = {
        key: metrics(time, actual, prediction[key])
        for key in ("predicted", "persistence", "raw", "aligned")
    }
    # Alternative reading by the center of the standard deviation range. Refit the entire pipeline.
    _, wt_alt = _points(panels[train], 3)
    _, alt = _points(panels[test], 3)
    alternative = _forecast(t, wt_alt, alt[pre])

    def mae(algo):
        return scores[algo]["mae_ns"]

    return dict(
        condition=condition,
        panels=[train, test],
        time_min=time,
        wt_ns=prediction["raw"],
        observed_ns=actual,
        predicted_ns=pred,
        control_ns=prediction["persistence"],
        aligned_wt_ns=prediction["aligned"],
        mae_ns=mae("predicted"),
        persistence_mae_ns=mae("persistence"),
        wt_mae_ns=mae("raw"),
        aligned_wt_mae_ns=mae("aligned"),
        fit=prediction["fit"],
        scores=scores,
        max_solution_spread_ns=prediction["max_solution_spread_ns"],
        sensitivity=dict(
            band_center_mae_ns=metrics(time, alt[~pre], alternative["predicted"])["mae_ns"],
            band_center_aligned_wt_mae_ns=metrics(time, alt[~pre], alternative["aligned"])["mae_ns"],
            largest_readout_shift_ns=float(max(np.max(abs(wt_alt - wt)), np.max(abs(alt - disease)))),
        ),
        baseline=dict(time_min=t[pre], wt_ns=wt[pre], p23h_ns=disease[pre]),
    )


def _vector(panel):
    x0, x30 = panel["x_0_30min"]
    y14, y24 = panel["y_1p4_2p4ns"]
    x, y = np.asarray(panel["points"], float).T
    t = 30 * (x - x0) / (x30 - x0)
    if abs(t[0]) > 0.001 or np.max(abs(np.diff(t) * 60 - 25)) > 2:
        raise ValueError("Instants of the incompatible supplement.")
    # Discard the first three vertices for compatibility with the main window.
    return t[3:], 1.4 + (y[3:] - y14) / (y24 - y14)


def _supplement(wt_panel):
    source = json.loads(_read(SUPPLEMENT))
    tc, c = _vector(source["panels"]["S2A"])
    tc, c = tc[tc < 23.5], c[tc < 23.5]
    slope, intercept = np.polyfit(tc, c, 1)
    t, y = _vector(source["panels"]["S2C"])
    pre = t < SWITCH_MIN
    challenge = (~pre) & (t < 21.5)
    recovery = t >= 21.5
    base = float(y[pre].mean())
    amplitude = float(y[challenge][-3:].mean() - base)
    threshold = base + amplitude / 2
    crossings = np.flatnonzero((t[:-1] >= 21.5) & (y[:-1] >= threshold) & (y[1:] < threshold))
    half = None
    if amplitude > 0 and len(crossings):
        i = crossings[0]
        half = float(t[i] - 21.5 + (t[i + 1] - t[i]) * (threshold - y[i]) / (y[i + 1] - y[i]))
    # Another panel of the same publication, without guarantee of independence of the animals.
    # Evaluate without resetting kinetics using only the basal itself.
    u, wt = _points(wt_panel)
    post = u >= SWITCH_MIN
    model = fit(u[post] - SWITCH_MIN, wt[post] - wt[~post].mean())
    predicted = model.predict(t[challenge] - SWITCH_MIN, base)
    return dict(
        citation=source["citation"],
        pdf_sha256=source["sha256"],
        control=dict(
            panel="S2A",
            slices=3,
            animals=3,
            time_min=tc,
            observed_ns=c,
            slope_ns_min=slope,
            detrended_rms_ns=np.sqrt(np.mean((c - intercept - slope * tc) ** 2)),
        ),
        recovery=dict(
            panel="S2C",
            slices=5,
            animals=2,
            return_min=21.5,
            time_min=t,
            observed_ns=y,
            challenge_min=t[challenge],
            predicted_ns=predicted,
            mae_ns=metrics(t[challenge], y[challenge], predicted)["mae_ns"],
            persistence_mae_ns=metrics(t[challenge], y[challenge], np.full(len(predicted), base))[
                "mae_ns"
            ],
            half_recovery_min=half,
            baseline_ns=base,
            threshold_ns=threshold,
            final_shift_ns=y[recovery][-3:].mean() - base,
        ),
        limitations="Curvas de médias WT. A estabilidade inclui a variação da amostra. O tempo de meia recuperação descreve o sinal observado, sem ajuste da fase de retorno.",
    )


def _round(obj):
    if isinstance(obj, dict):
        return {k: _round(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, np.ndarray)):
        return [_round(x) for x in obj]
    if isinstance(obj, (float, np.floating)):
        return round(float(obj), 7)
    return obj


def report():
    """Observações de gráficos, sem identificação animal. Sempre F2."""
    traces = json.loads(_read(TRACE))
    panels = traces["panels"]
    inventory = list(csv.DictReader(io.StringIO(_read(INVENTORY))))
    selected = [
        r for r in inventory if r["arquivo"] in ("Figure_2.zip", "Supp._Fig._2.zip", "Figure_5.zip")
    ]
    curves = [_curve(panels, "2Da", "5B", "Sem lactato"), _curve(panels, "2Db", "5D", "Com lactato")]
    points = [p for g in panels.values() for p in g["points"]]
    return _round(
        dict(
            title="Dinâmica energética dos bastonetes",
            fidelity="F2",
            calibrated=False,
            summary="Ajuste das curvas médias de ATeam1.03 em bastonetes WT de camundongo. A transferência usa apenas o basal do grupo P23H/+ e um relógio em minutos.",
            limitations=[
                "Leituras gráficas de médias publicadas. Não há séries vinculadas por animal nem intervalos de previsão individuais.",
                "O aumento do tempo de vida de fluorescência acompanha queda de ATP. A conversão em concentração está bloqueada.",
                "Os grupos diferem em idade e fundo genético. Não atribuir a diferença à mutação isolada nem inferir função visual.",
                "O ajuste de uma curva agregada não valida as taxas metabólicas do motor v1.",
            ],
            unit="ns",
            time_unit="min",
            switch_min=SWITCH_MIN,
            curves=curves,
            scopes={
                "observed_ns": "Rho P23H/+ · média gráfica",
                "predicted_ns": "Modelo WT ancorado no basal P23H/+",
                "control_ns": "Persistência do basal P23H/+",
                "wt_ns": "Média gráfica WT",
                "aligned_wt_ns": "Média WT deslocada ao basal P23H/+",
            },
            slopes=_slopes(),
            supplement=_supplement(panels["2Da"]),
            sources=HASHES,
            citation=traces["citation"],
            doi="10.1126/sciadv.aeg8687",
            digitization=dict(
                pdf_sha256=traces["sha256"],
                license=traces["license"],
                points=len(points),
                center_fallback=sum(p[-1] for p in points),
                max_center_difference_px=max(abs(p[2] - p[3]) for p in points),
            ),
            dryad=dict(
                doi="10.5061/dryad.gxd25482w",
                version=463784,
                bytes=sum(int(r["bytes"]) for r in selected),
                files=[r["arquivo"] for r in selected],
                status="Somente inventário. Download indisponível na consulta.",
            ),
            status="BLOQUEADO POR AUSÊNCIA DE TRAJETÓRIAS POR ANIMAL",
        )
    )


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, allow_nan=False, indent=2))
