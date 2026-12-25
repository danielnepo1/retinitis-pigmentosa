"""RUSH2A · ensaio de software restrito à coorte artificial gerada neste módulo."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
import random
from statistics import fmean

import numpy as np

from scripts.fase4 import rush_contract as contract
from . import ROOT

_KIND = "synthetic"
_FILES = {
    "docs/fase4/PROTOCOLOS/RUSH2A.md": "33e9159f7fa3e8baad1cde932b4206ced943b250abb35c8fba5f095af55f0b5b",
    "scripts/fase4/rush_contract.py": "5aebdcc929dd19dc472dccc3c1001f825696312f07eb35c20b0d98f6b0158e4d",
}
# Grade didática com seis locais internos e dois periféricos por local.
# O centro é medido duas vezes. Nenhuma inferência sobre a grade do RUSH2A.
_GRID = {f"I{i}": (f"P{i}", f"Q{i}") for i in range(6)}
_LOCI = {"C", *_GRID, *(x for pair in _GRID.values() for x in pair)}


def _fixtures():
    """Gerar casos com erro, perdas, censura e empates. Valores sem origem clínica."""
    rng = random.Random(3048)
    rows = []
    for index in range(84):
        code = f"sintetico-{index:03}"
        baseline = 0.0 if index % 18 == 0 else rng.uniform(0.1, 8)
        ring = rng.uniform(8.5, 15)
        center = rng.uniform(2.0, 19.0)
        repeats = []
        for k in range(3):
            readings = [("C", center - 0.5), ("C", center + 0.5)]
            for inner, (left, right) in _GRID.items():
                value = ring + rng.uniform(-0.2, 0.2)
                outer = ring - 1 if index == 5 else rng.uniform(0.0, 0.9)
                readings.extend([(inner, value), (left, outer), (right, outer + 0.2)])
            if index == 4:
                readings[1] = ("C", None)
            repeats.append(
                dict(
                    repeat_id=k + 1,
                    month=0,
                    grid_ok=True,
                    complete=True,
                    approved=index != 3,
                    reliability=35.0 if k == 2 and index % 11 == 0 else 10.0,
                    false_positive=15.0 if k == 1 and index % 13 == 0 else 3.0,
                    readings=readings,
                )
            )
        meta = dict(participant_id=code, eye_id="L", ez_unit="mm2")
        base = dict(
            **meta,
            nominal="baseline",
            month=0,
            ez=baseline,
            ez_gradable=index != 6,
            sp_unit="dB",
            repeats=repeats,
        )
        response = max(0.0, 0.65 * baseline + 0.15 * (ring - 12) + rng.uniform(-0.35, 0.35))
        visits = [
            dict(
                **meta,
                visit_id="v48",
                nominal="48m",
                month=55 if index == 8 else 48 + index % 9 - 4,
                ez=response,
                ez_gradable=index != 7,
            )
        ]
        if index == 9:
            visits = []
        rows.append(
            dict(
                kind=_KIND,
                code=code,
                primary=index != 0,
                age=20,
                ush2a=True,
                rod_cone=True,
                bcva=59,
                meridians=[11.0] * 8,
                stable=index != 1,
                eyes=[
                    dict(eye_id="L", original_study_eye=index != 2),
                    dict(eye_id="R", original_study_eye=False),
                ],
                baseline=base,
                visits=visits,
            )
        )
    return rows


def _points(readings):
    groups = defaultdict(list)
    for key, value in readings:
        if key not in _LOCI or type(value) not in (float, int) or not math.isfinite(value):
            raise ValueError("Local desconhecido ou censura sem dicionário")
        groups[key].append(value)
    if set(groups) != _LOCI or any(
        len(values) != (2 if key == "C" else 1) for key, values in groups.items()
    ):
        raise ValueError("Mapa sintético ou duplicação central incompatível")
    return {key: fmean(values) for key, values in groups.items()}


def _perimetry(base, strict):
    if base["nominal"] != "baseline" or base["month"] != 0 or base["sp_unit"] != "dB":
        raise ValueError("Tempo ou unidade basal incompatível")
    raw = base["repeats"]
    ids = [r["repeat_id"] for r in raw]
    if len(raw) != 3 or len(set(ids)) != 3 or not all(ids):
        raise ValueError("Repetições basais inválidas")
    valid = []
    for r in raw:
        if r["month"] != 0:
            raise ValueError("Repetição de seguimento no basal")
        if any(r.get(key) is not True for key in ("grid_ok", "complete", "approved")):
            continue
        if type(r.get("reliability")) not in (int, float) or not 0 <= r["reliability"] <= 30:
            continue
        if strict and (
            type(r.get("false_positive")) not in (int, float) or not 0 <= r["false_positive"] < 15
        ):
            continue
        record = dict(r)
        record["points"] = _points(record.pop("readings"))
        valid.append(record)
    if strict and len(valid) != 3:
        raise ValueError("Sensibilidade exige três repetições válidas")
    averaged = contract.baseline_mean(valid, kind=_KIND)
    return dict(base, repeats=valid, sp_mean=fmean(averaged.values())), averaged


def _eligible(row):
    return (
        row["primary"] is True
        and row["age"] >= 8
        and row["ush2a"] is True
        and row["rod_cone"] is True
        and row["bcva"] >= 54
        and row["stable"] is True
        and len(row["meridians"]) == 8
        and min(row["meridians"]) >= 10
    )


def _followup(visits, code, eye):
    pool = [
        v
        for v in visits
        if v["nominal"] == "48m" and v["participant_id"] == code and v["eye_id"] == eye
    ]
    if (
        not pool
        or any(not v.get("visit_id") for v in pool)
        or len(set(v["visit_id"] for v in pool)) != len(pool)
    ):
        raise ValueError("Visita ausente ou ambígua")
    if not all(math.isfinite(v["month"]) for v in pool):
        raise ValueError("Mês de visita desconhecido")
    # Escolher pela data antes de examinar a área observada.
    candidate = min(pool, key=lambda v: (abs(v["month"] - 48), v["visit_id"]))
    if abs(candidate["month"] - 48) > 6:
        return None
    contract.validate_visit_contract(candidate, kind=_KIND)
    return candidate


def _selection(rows, strict=False):
    if len({r["code"] for r in rows}) != len(rows):
        raise ValueError("Chave sintética repetida")
    flow = dict(
        total=len(rows),
        eligible=0,
        eye=0,
        quality=0,
        transition=0,
        baseline=0,
        followup=0,
        window=0,
        complete=0,
    )
    lost = Counter()
    diagnostics = defaultdict(list)
    cohort = []
    flagged = readings = 0
    for row in rows:
        contract.require_synthetic(row["kind"])
        code = row["code"]
        if not code.startswith("sintetico-"):
            raise PermissionError(contract.STATUS)
        if not _eligible(row):
            lost["eligibility"] += 1
            continue
        flow["eligible"] += 1
        b = row["baseline"]
        stage = "eye"
        info = {}
        complete = False
        try:
            eye = contract.study_eye(row["eyes"], kind=_KIND)
            if b["participant_id"] != code or b["eye_id"] != eye:
                raise ValueError("Vínculo basal ambíguo")
            flow["eye"] += 1
            stage = "quality"
            for r in b["repeats"]:
                flagged += sum(v is None for _, v in r["readings"])
                readings += len(r["readings"])
            if (
                b["ez_gradable"] is True
                and b["ez_unit"] == "mm2"
                and type(b.get("ez")) in (float, int)
                and math.isfinite(b["ez"])
                and b["ez"] >= 0
            ):
                info["ez"] = b["ez"]
            base, points = _perimetry(b, strict)
            info.update(sp=base["sp_mean"], quality=len(base["repeats"]), ftp=0)
            flow["quality"] += 1
            stage = "transition"
            loci, feature = contract.transition(points, _GRID, kind=_KIND)
            info["ftp"] = 1
            flow["transition"] += 1
            stage = "baseline"
            contract.validate_visit_contract(base, kind=_KIND)
            flow["baseline"] += 1
            stage = "followup"
            end = _followup(row["visits"], code, eye)
            flow["followup"] += 1
            if end is None:
                stage = "window"
                raise ValueError("Nenhuma visita na janela")
            flow["window"] += 1
            flow["complete"] += 1
            complete = True
            cohort.append(
                (code, (base["ez"], base["sp_mean"], feature), end["ez"], end["month"], len(loci))
            )
        except ValueError:
            lost[stage] += 1
        for name, value in info.items():
            diagnostics[("complete" if complete else "excluded", name)].append(value)
    baseline_summary = {
        label: {k: dict(n=len(a), mean=fmean(a)) for (g, k), a in diagnostics.items() if g == label}
        for label in ("complete", "excluded")
    }
    return cohort, dict(
        flow=flow,
        exclusions=dict(lost),
        comparison=baseline_summary,
        censored=flagged,
        readings=readings,
        censored_fraction=flagged / readings if readings else None,
    )


def _ols(train_x, train_y, test_x):
    mean = train_x.mean(axis=0)
    scale = train_x.std(axis=0)
    if np.any(scale == 0):
        raise ValueError("Matriz singular")

    def design(x):
        return np.column_stack((np.ones(len(x)), (x - mean) / scale))

    coef, _, rank, _ = np.linalg.lstsq(design(train_x), train_y, rcond=None)
    if rank != train_x.shape[1] + 1:
        raise ValueError("Matriz singular")
    return design(test_x) @ coef


def _predict(cohort):
    if len(cohort) < 50:
        raise ValueError("Menos de 50 casos completos")
    ids, x, y, _, _ = zip(*cohort)
    if len(set(ids)) != len(cohort):
        raise ValueError("Repetição de unidade sintética")
    splits = contract.participant_folds(ids, kind=_KIND)
    groups = np.array([splits[k] for k in ids])
    x, y = np.asarray(x, float), np.asarray(y, float)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Matriz não finita")
    values = {"P": x[:, 0].copy(), "B": np.empty_like(y), "A": np.empty_like(y)}
    quartiles = np.empty(len(y), int)
    for k in range(5):
        test = groups == k
        if test.sum() < 10:
            raise ValueError("Menos de dez casos por partição de teste")
        train = ~test
        cutoffs = np.quantile(x[train, 0], [0.25, 0.50, 0.75])
        quartiles[test] = np.searchsorted(cutoffs, x[test, 0])
        for name, columns in (("B", 2), ("A", 3)):
            values[name][test] = _ols(x[train, :columns], y[train], x[test, :columns])
    return values, groups, quartiles


def _metrics(y, pred):
    rows = []
    for name, values in pred.items():
        if np.ptp(values) > 0:
            intercept, slope = np.linalg.lstsq(
                np.column_stack((np.ones(len(y)), values)), y, rcond=None
            )[0]
        else:
            intercept = slope = None
        residual = y - values
        rows.append(
            dict(
                name=name,
                mae=abs(residual).mean(),
                bias=residual.mean(),
                intercept=intercept,
                slope=slope,
                sd=values.std(),
                negative=int((values < 0).sum()),
            )
        )
    return rows


def _contrasts(y, pred):
    return [
        dict(
            name="A−" + model,
            **contract.paired_errors(
                y.tolist(), pred["A"].tolist(), pred[model].tolist(), kind=_KIND, draws=2000
            ),
        )
        for model in ("B", "P")
    ]


def _evaluate(rows, strict=False):
    cohort, details = _selection(rows, strict)
    try:
        pred, folds, bins = _predict(cohort)
    except ValueError as error:
        return dict(state="blocked", reason=str(error), n=len(cohort), **details)
    _, x, y, months, loci = zip(*cohort)
    x, y = np.asarray(x, float), np.asarray(y, float)
    regions = {f"Q{i + 1}": bins == i for i in range(4)}
    regions.update(
        {"EZ>3": x[:, 0] > 3, "EZ≤3": x[:, 0] <= 3, "SP>4": x[:, 1] > 4, "SP≤4": x[:, 1] <= 4}
    )
    subgroups = [
        dict(
            label=name,
            n=int(mask.sum()),
            models=_metrics(y[mask], {k: v[mask] for k, v in pred.items()}) if mask.any() else [],
        )
        for name, mask in regions.items()
    ]
    clipped = {name: np.maximum(0, values) for name, values in pred.items()}
    return dict(
        state="synthetic",
        n=len(y),
        folds=np.bincount(folds).tolist(),
        months=dict(sorted(Counter(map(str, months)).items())),
        transition_loci=[min(loci), max(loci)],
        baseline_zero=int((x[:, 0] == 0).sum()),
        followup_zero=int((y == 0).sum()),
        models=_metrics(y, pred),
        contrasts=_contrasts(y, pred),
        subgroups=subgroups,
        floor_zero=dict(models=_metrics(y, clipped), contrasts=_contrasts(y, clipped)),
        **details,
    )


def _round(obj):
    if isinstance(obj, dict):
        return {k: _round(v) for k, v in obj.items()}
    if isinstance(obj, (tuple, list)):
        return [_round(v) for v in obj]
    if isinstance(obj, (float, np.floating)):
        return round(float(obj), 8)
    return obj


def report():
    """Sem argumento, arquivo de participantes, imagem, autorização ou modo clínico."""
    for path, expected in _FILES.items():
        if sha256((ROOT / path).read_bytes()).hexdigest() != expected:
            raise ValueError("Revisar versão do contrato RUSH2A")
    rows = _fixtures()
    return _round(
        dict(
            title="Progressão estrutural · teste sintético do protocolo RUSH2A",
            summary="Verificação do cálculo da área da zona elipsoide aos 48 meses em uma grade inventada. Nenhum participante real foi analisado.",
            status=contract.STATUS,
            synthetic=True,
            clinical_n=0,
            eligible=False,
            fidelity="F1",
            unit="mm²",
            primary=_evaluate(rows),
            sensitivity=_evaluate(rows, strict=True),
            bootstrap=dict(draws=2000, seed=4702),
            fixture_seed=3048,
            limitations=[
                "Os valores, a grade com 19 locais e a relação entre preditores e resposta são artificiais.",
                "Uso real exige autorização, governança, determinação ética, dicionário e verificação da grade e dos denominadores originais.",
                "A área estrutural não equivale a visão. O teste é interno e não autoriza decisões clínicas.",
            ],
            sources=list(_FILES),
            dataset_hashes=_FILES,
        )
    )


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))
