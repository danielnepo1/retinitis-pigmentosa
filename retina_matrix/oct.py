"""OCT5k v4. Interpolação técnica de contornos ocultos, no índice do corte e em pixels.

Os controles da aquisição física e a identidade de participante não constam dos CSVs.
O benchmark é retrospectivo. Nenhuma imagem é extraída ou executada do ZIP.
"""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import io
import json
from pathlib import Path
import re

import numpy as np
from scipy.interpolate import CubicSpline
from zipfile import ZipFile

DOI = "10.5522/04/22128671.v4"
URL = "https://ndownloader.figshare.com/files/44436359"
SHA256 = "ae61b43b11c51f39a755b3b63ba4a6353adb99b1e581792c360caa6740df2611"
SIZE = 50785615
LAYERS = ("ILM", "OPL", "IS-OS", "IBRPE", "OBRPE")
WIDTH = 512
LABELS = "OCT5k/Boundaries/Boundaries_Manual/Grading_"
MAPPING = "OCT5k/Scripts/paths/manual_paths.csv"
TARGET = re.compile(r"Normal Part[12]/Normal \((\d+)\)\.E2E/[^/]+/Image (\d+)\.png")
ALPHAS = (0.0, 0.05, 0.5, 5.0)
SPLIT_SEED = 30219
BOOTSTRAP_SEED = 30220


@dataclass(frozen=True)
class Volume:
    code: str
    # [avaliador, corte, x, fronteira]. NaN conserva lacunas sem imputar o alvo.
    graders: np.ndarray
    median: np.ndarray
    qc: dict


def _index(archive):
    pairs = defaultdict(dict)
    with archive.open(MAPPING) as stream:
        for mapped, source in csv.reader(io.TextIOWrapper(stream, encoding="utf8")):
            target = mapped.removeprefix("../Images/Images_Manual/")
            if not target.startswith("Normal Part"):
                continue
            match = TARGET.fullmatch(target)
            if not match or source != "./Macular-Dataset-R.Rasti_old/" + target[:-4] + ".TIFF":
                raise ValueError("Mapa de imagens OCT5k incompatível.")
            key, pos = map(int, match.groups())
            if pos in pairs[key]:
                raise ValueError("Corte duplicado no mapa OCT5k.")
            pairs[key][pos] = target[:-4] + ".csv"
    if Counter(map(len, pairs.values())) != {19: 12, 25: 2, 31: 3, 37: 1, 61: 2}:
        raise ValueError("Número de volumes ou cortes divergente.")
    for paths in pairs.values():
        if sorted(paths) != list(range(1, len(paths) + 1)):
            raise ValueError("O índice dos cortes deve ser contíguo.")
    for grade in (1, 2, 3):
        prefix = f"{LABELS}{grade}/"
        files = [
            f[len(prefix) :]
            for f in archive.namelist()
            if f.startswith(prefix + "Normal Part") and f.endswith(".csv")
        ]
        if len(files) != 530 or set(files) != {s for p in pairs.values() for s in p.values()}:
            raise ValueError("Perda de correspondência entre avaliadores.")
    return {
        f"V{i:02}": [paths[pos] for pos in sorted(paths)]
        for i, (_, paths) in enumerate(sorted(pairs.items()), 1)
    }


def _source(zip_path):
    path = Path(zip_path)
    if path.stat().st_size != SIZE:
        raise ValueError("Tamanho do OCT5k v4 divergente.")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SHA256:
        raise ValueError("Hash OCT5k v4 divergente.")
    return ZipFile(io.BytesIO(raw))


def volumes(zip_path):
    """Códigos locais opacos ordenados pelo número do volume informado no arquivo."""
    with _source(zip_path) as archive:
        return list(_index(archive))


def _contours(archive, name):
    header, rows = archive.read(name).split(b"\n", 1)
    if header.strip().decode() != "x," + ",".join(LAYERS):
        raise ValueError("Ordem de fronteiras incompatível.")
    a = np.loadtxt(io.BytesIO(rows), delimiter=",")
    if (
        a.shape != (WIDTH, 6)
        or not np.array_equal(a[:, 0], np.arange(WIDTH))
        or not np.all(np.isfinite(a))
        or a.min() < 0
        or a.max() >= WIDTH
    ):
        raise ValueError("Coordenadas fora da grade de anotação.")
    return a[:, 1:]


def _prepare(code, data):
    """Descartar apenas o traçado inválido do próprio avaliador na coluna afetada."""
    graders = data.astype(float, copy=True)
    crossing = np.any(np.diff(graders, axis=-1) < 0, axis=-1)
    zero = np.any(graders == 0, axis=-1)
    valid = ~(crossing | zero)
    graders[~valid] = np.nan
    if np.any(valid.sum(axis=0) == 0):
        raise ValueError("Coluna sem anotação aproveitável.")
    median = np.nanmedian(graders, axis=0)
    median[valid.sum(axis=0) < 2] = np.nan
    if not np.isfinite(median[::2]).all():
        raise ValueError("Âncora sem consenso. Interpolação suspensa.")
    return Volume(
        code,
        graders,
        median,
        dict(
            crossings=int(crossing.sum()),
            zero_border=int(zero.sum()),
            no_consensus=int(np.sum(valid.sum(axis=0) < 2)),
        ),
    )


def _load(zip_path):
    with _source(zip_path) as z:
        return [
            _prepare(
                code,
                np.array(
                    [
                        [_contours(z, f"{LABELS}{grade}/" + path) for path in paths]
                        for grade in (1, 2, 3)
                    ]
                ),
            )
            for code, paths in _index(z).items()
        ]


@lru_cache(maxsize=32)
def _weights(n, alpha):
    """Spline natural no índice ordinal. Penalizar segundas diferenças nas âncoras."""
    if n < 3 or n % 2 != 1:
        raise ValueError("São necessários extremos observados em ambos os lados.")
    anchors = np.arange(0, n, 2)
    eye = np.eye(len(anchors))
    diff = np.diff(eye, n=2, axis=0)
    smooth = np.linalg.solve(eye + alpha * diff.T @ diff, eye)
    return CubicSpline(anchors, smooth, bc_type="natural", axis=0)(np.arange(1, n, 2))


def _predict(anchors, alpha):
    """O único argumento com medidas contém apenas os contornos visíveis."""
    if not np.isfinite(anchors).all() or np.any(np.diff(anchors, axis=-1) < 0):
        raise ValueError("Âncoras incompatíveis.")
    if alpha is None:
        return (anchors[1:] + anchors[:-1]) / 2, 0
    w = _weights(2 * len(anchors) - 1, alpha)
    raw = np.einsum("ij,jkl->ikl", w, anchors).round(8)
    # Retificar somente as previsões, sem usar o alvo como limite geométrico.
    corrected = np.maximum.accumulate(raw.clip(0, WIDTH - 1), axis=-1)
    return corrected, int(np.count_nonzero(np.any(corrected != raw, axis=-1)))


def _distance(geometry):
    return geometry[..., -1] - geometry[..., 0]


def _loss(estimate, truth):
    return float(np.nanmean(np.abs(_distance(estimate) - _distance(truth))))


def _folds(codes):
    order = np.random.default_rng(SPLIT_SEED).permutation(sorted(codes))
    return [frozenset(group) for group in np.array_split(order, 5)]


def _choose(training_losses):
    """Um voto por volume de treino. Em empate, preferir menor suavização."""
    mean = np.mean(training_losses, axis=0)
    return ALPHAS[int(np.argmin(mean))]


def _fit(samples):
    # Os erros internos poderiam ser calculados a cada dobra. Armazenar uma vez e
    # expor ao seletor apenas os vetores dos volumes de treino da dobra atual.
    losses = {
        v.code: [_loss(_predict(v.median[::2], s)[0], v.median[1::2]) for s in ALPHAS] for v in samples
    }
    selected = {}
    for holdout in _folds(list(losses)):
        alpha = _choose([losses[k] for k in sorted(losses) if k not in holdout])
        selected.update({code: alpha for code in holdout})
    return selected


def _predictions(v, alpha):
    result = {}
    for method, s in [("linear", None), ("spline", alpha)]:
        pred, projected = _predict(v.median[::2], s)
        result[method] = (pred, projected)
    return result


def _json(array):
    rounded = np.round(array, 5)
    return np.where(np.isfinite(rounded), rounded, None).tolist()


def _view(samples, selected):
    n = len(samples[0].median)
    if any(len(v.median) != n for v in samples):
        raise ValueError("A vista só admite grades de mesmo tamanho.")
    fields = defaultdict(list)
    for v in samples:
        fields["observed"].append(v.median)
        # Comparar avaliadores na mesma coluna válida antes da agregação visual.
        distance = _distance(v.graders)
        pairs = np.stack([np.abs(distance[i] - distance[j]) for i, j in ((0, 1), (0, 2), (1, 2))])
        counts = np.isfinite(pairs).sum(axis=0)
        fields["disagreement"].append(
            np.divide(
                np.nansum(pairs, axis=0), counts, out=np.full(counts.shape, np.nan), where=counts > 0
            )
        )
        for name, (pred, _) in _predictions(v, selected[v.code]).items():
            full = v.median.copy()
            full[1::2] = pred
            fields[name].append(full)
            fields["error_" + name].append(np.abs(_distance(full) - _distance(v.median)))
    # Índices sem consenso em algum volume da vista, sem expor a chave do volume.
    missing = np.argwhere(np.any([~np.isfinite(v.median[..., 0]) for v in samples], axis=0))
    out = dict(
        missing=missing.tolist(),
        layers=list(LAYERS),
        hidden=list(range(1, n, 2)),
        unit="px",
        count=len(samples),
        width=WIDTH,
        cuts=n,
    )
    for key, stack in fields.items():
        # Agrupar blocos de quatro colunas. Erro absoluto vem antes das médias.
        shape = (len(stack), n, 128, 4) + stack[0].shape[2:]
        reduced = np.nanmean(np.stack(stack).reshape(shape), axis=(0, 3))
        out[key] = _json(reduced if reduced.ndim == 2 else reduced.transpose(2, 0, 1))
    return out


def outer_view(zip_path, volume):
    """Modo local. Não persistir a visualização individual no relatório publicado."""
    samples = _load(zip_path)
    target = next((v for v in samples if v.code == volume), None)
    if not target:
        raise ValueError("Volume desconhecido.")
    return _view([target], _fit(samples))


def _summary(delta):
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    draws = rng.choice(delta, size=(10000, len(delta)), replace=True).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return dict(
        mean=round(float(np.mean(delta)), 6), low=round(float(low), 6), high=round(float(high), 6)
    )


def _metrics(pred, truth, graders, projected):
    errors = pred - truth
    distance_error = _distance(pred) - _distance(truth)
    return dict(
        mae=_loss(pred, truth),
        bias=float(np.nanmean(distance_error)),
        p95=float(np.nanquantile(abs(distance_error), 0.95)),
        border_p95=np.nanquantile(np.abs(errors), 0.95, axis=(0, 1)).tolist(),
        border_mae=np.nanmean(np.abs(errors), axis=(0, 1)).tolist(),
        grader_mae=[_loss(pred, r) for r in graders],
        projected=projected,
    )


def _aggregate(rows):
    return {
        k: int(sum(r[k] for r in rows))
        if k == "projected"
        else np.mean([r[k] for r in rows], axis=0).round(6).tolist()
        for k in rows[0]
    }


def evaluate(zip_path):
    """Relatório livre de volumes individuais, com vista média dos 12 volumes de 19 cortes."""
    samples = _load(zip_path)
    selected = _fit(samples)
    rows = defaultdict(list)
    disagreement = []
    for v in samples:
        graders = v.graders[:, 1::2]
        for name, (pred, projected) in _predictions(v, selected[v.code]).items():
            rows[name].append(_metrics(pred, v.median[1::2], graders, projected))
        disagreement.append(
            float(np.mean([_loss(graders[i], graders[j]) for i, j in ((0, 1), (0, 2), (1, 2))]))
        )
    delta = np.array([x["mae"] - y["mae"] for x, y in zip(rows["linear"], rows["spline"], strict=True)])
    qc = {k: sum(v.qc[k] for v in samples) for k in samples[0].qc}
    return dict(
        doi=DOI,
        sha256=SHA256,
        license="CC0-1.0",
        url=URL,
        fidelity="F2",
        unit="px",
        population="OCT5k · saudáveis",
        volumes=len(samples),
        scans=sum(len(v.median) for v in samples),
        hidden=sum(len(v.median[1::2]) for v in samples),
        graders=3,
        group="volume",
        folds=5,
        seed=SPLIT_SEED,
        qc=qc,
        disagreement=round(float(np.mean(disagreement)), 6),
        alphas=list(ALPHAS),
        selected=[sum(v == a for v in selected.values()) for a in ALPHAS],
        metrics={k: _aggregate(r) for k, r in rows.items()},
        gain=_summary(delta),
        view=_view([v for v in samples if len(v.median) == 19], selected),
        limits=[
            "Índice de corte e pixels redimensionados. Sem escala física ou registro espacial verificado.",
            "Partição por volume. Não há chave inequívoca de participante nos contornos.",
            "Amostra saudável. Não valida retinose pigmentar ou função visual.",
            "Anotações manuais como entrada. Segmentação automática requer as imagens correspondentes.",
        ],
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    out = evaluate(parser.parse_args().zip_path)
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, allow_nan=False, separators=(",", ":")))
