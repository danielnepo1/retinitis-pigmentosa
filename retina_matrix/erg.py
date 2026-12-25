"""Avaliação técnica sobre exemplo publicado do Celeris. Apenas métricas agregadas."""

import csv
import io
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np

from .validation import check

SOURCE = "https://github.com/afeola2/ERGAssist/blob/509d1f129c83d9d06df55cf3115c0ef9297d9130/Example%205%20Loading%20Celeris/PRAC1.TXT"
SHA256 = "071fabe4e8110e91a7101c87bba0e66a7b9c7a035a9cf4aec07fd1bd6d51825f"


def read(path):
    raw = Path(path).read_bytes()
    check(sha256(raw).hexdigest() == SHA256, "Arquivo Celeris desconhecido.")
    rows = list(csv.reader(io.StringIO(raw.decode("latin1")), delimiter="\t"))
    check(rows[1][19:21] == ["uV", "ms"] and rows[1][34] == "cd.s/m²", "Escala divergente.")
    traces = {}
    marks = {}
    for row in rows[3:]:
        if row[18] == "a":
            key = tuple(map(int, row[14:17]))
            check(key not in marks, "Marca em duplicata.")
            marks[key] = [float(row[19]), float(row[20])]
        if not row[36] or int(row[38]) not in (1, 2):
            continue
        step, _, ch, rep, col = map(int, row[36:41])
        ti = rows[1].index("Step " + str(step))
        check(rows[2][ti] == "Time (ms)" and rows[2][col - 1] == "Result (nV)", "Escala inesperada.")
        points = np.array([(float(r[ti]), float(r[col - 1]) / 1000) for r in rows[3:] if r[ti]])
        key = (step, ch, rep)
        check(key not in traces, "Canal em duplicata.")
        traces[key] = points
    check(set(traces) == set(marks) and len(marks) == 20, "Vínculo incompleto.")
    return traces, marks


def extract(points):
    x, y = points.T
    check(np.isfinite(points).all() and np.allclose(np.diff(x), 0.5), "Amostragem irregular.")
    baseline = y[(x < 0) & (x >= -20)]
    mask = (x >= 0) & (x <= 40)
    check(len(baseline) == 40 and mask.sum() == 81, "Janela truncada.")
    residual = y[mask] - np.median(baseline)
    window = x[mask]
    j = np.argmin(residual[window >= 5]) + 10
    return residual, [float(residual[j]), float(window[j])]


def report(path):
    traces, marks = read(path)
    series = defaultdict(list)
    errors = []
    repeat = []
    for key, pts in sorted(traces.items()):
        signal, mark = extract(pts)
        errors.append(np.array(mark) - marks[key])
        previous = series[key[:2]]
        if previous:
            repeat.append(
                [
                    np.mean(np.abs(signal)),
                    np.mean(np.abs(signal - previous[0])),
                    np.mean(np.abs(signal - np.mean(previous, axis=0))),
                ]
            )
        previous.append(signal)
    err = np.array(errors)
    values = np.mean(repeat, axis=0)
    return dict(
        title="Eletrorretinografia",
        fidelity="F2",
        unit="µV e ms",
        source=SOURCE,
        sha256=SHA256,
        summary="Auditoria de leitura da onda a no exemplo animal Celeris do projeto ERGAssist.",
        calibrated=False,
        clinical_n=0,
        independent_files=1,
        markers=len(err),
        steps=7,
        dt_ms=0.5,
        window_ms=[5, 40],
        mae_uv=round(float(np.mean(abs(err[:, 0]))), 5),
        mae_ms=round(float(np.mean(abs(err[:, 1]))), 5),
        p95_ms=round(float(np.percentile(abs(err[:, 1]), 95)), 5),
        repeats=len(repeat),
        repeat_mae_uv={
            k: round(float(v), 5) for k, v in zip(["zero", "first", "mean"], values, strict=True)
        },
        limitations=[
            "Um arquivo de exemplo animal. Espécie, condições de adaptação e independência não estabelecidas para inferência.",
            "Os mínimos de 5 a 40 ms são uma regra técnica. As marcações do software não são uma referência clínica independente.",
            "As repetições vêm dos mesmos canais nos dois primeiros estímulos. Não há generalização demonstrada a outra unidade.",
            "O campo total não localiza atividade. A ligação à geometria requer medidas locais corregistradas.",
        ],
    )
