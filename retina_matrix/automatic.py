"""Teste adicional, em pixels, da propagação do erro de segmentação de cortes visíveis.

Requer os TIFFs originais da edição Rasti antiga, obtidos separadamente pelo operador.
Nenhuma imagem ou identificador original integra o relatório.
"""

from collections import Counter, defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, uniform_filter1d, maximum_filter1d

from . import oct

ORIGINAL = "Macular-Dataset-R.Rasti_old"
TMIN, TMAX = 20, 165
STEP = 4
TIFF_SHA256 = "5d817c4acac3120385a55b875ced8e29fb3403f2010eac132f1ba58fba617b44"
ANCHOR_SHA256 = "b2c40f2c674128fb2fe5de9211f5d4ca5c217c37c0eb897044ec1991f78316a4"


def _read(raw):
    with Image.open(io.BytesIO(raw)) as image:
        if (
            image.format != "TIFF"
            or image.n_frames != 1
            or not 100 <= min(image.size) <= max(image.size) <= 4096
        ):
            raise ValueError("TIFF inválido ou multipágina.")
        if image.getexif().get(274, 1) != 1:
            raise ValueError("Orientação não suportada.")
        if image.mode in ("RGB", "RGBA", "P"):
            image = image.convert("L")
        if image.mode not in ("L", "I", "I;16", "I;16B", "F"):
            raise ValueError("Profundidade de leitura não suportada.")
        plane = image.convert("F").resize((oct.WIDTH, oct.WIDTH), Image.Resampling.BILINEAR)
        return np.asarray(plane), image.size


def _path(scores):
    """Maximizar contraste, penalizando variação axial entre blocos de quatro colunas."""
    n, m = scores.shape
    back = np.zeros((m, n), dtype=np.int16)
    costs = scores[:, 0]
    jumps = np.arange(-6, 7)[:, None]
    penalty = 0.025 * jumps**2
    rows = np.arange(n)
    prev = rows[None, :] + jumps
    valid = (prev >= 0) & (prev < n)
    prev = prev.clip(0, n - 1)
    for k in range(1, m):
        table = np.where(valid, costs[prev] - penalty, -np.inf)
        order = np.argmax(table, axis=0)
        costs = scores[:, k] + table[order, rows]
        back[k] = prev[order, rows]
    if not np.isfinite(costs).any():
        raise ValueError("Sem caminho de segmentação válido.")
    result = np.empty(m, dtype=int)
    result[-1] = np.argmax(costs)
    for k in range(m - 1, 0, -1):
        result[k - 1] = back[k, result[k]]
    return result


def segment(plane, paired=False):
    """Extrator independente dos rótulos e dos cortes adjacentes. Grade OCT5k de 512²."""
    if plane.shape != (oct.WIDTH, oct.WIDTH) or not np.isfinite(plane).all():
        raise ValueError("Grade não suportada.")
    lo, hi = np.quantile(plane, [0.02, 0.9975])
    if hi <= lo:
        raise ValueError("Imagem sem contraste.")
    image = np.clip((plane.astype(float) - lo) / (hi - lo), 0, 1)
    image = gaussian_filter(image, (1.0, 1.5))
    image = image.reshape(oct.WIDTH, -1, STEP).mean(axis=2)
    y = np.arange(oct.WIDTH)

    def band(radius, offset):
        smoothed = uniform_filter1d(image, radius * 2 + 1, axis=0, mode="nearest")
        return smoothed[(y + offset).clip(0, oct.WIDTH - 1)]

    # OBRPE. Contraste descendente local e suporte hiper-refletivo logo acima da borda.
    positive = band(2, -3)
    outer = (positive - band(2, 3)) + 0.45 * positive + 0.4 * (band(10, -13) - band(10, 13))
    outer[: TMIN + 4] = -np.inf
    outer[-4:] = -np.inf
    # ILM. Transição ascendente com sinal baixo no vítreo imediatamente anterior.
    inner = band(2, 3) - positive + 0.45 * (band(8, 10) - band(8, -10)) - 0.55 * band(13, -16)
    if paired:
        # Sensibilidade pós-análise. Uma borda descendente isolada pode ser
        # artefato. Buscar suporte em outra borda 35 a 115 px acima.
        support = maximum_filter1d(inner, 81, axis=0, mode="constant", cval=-np.inf)
        outer[75:] += 0.85 * support[:-75]
        outer[:75] = -np.inf
    bottom = _path(outer)
    thickness = bottom[None, :] - y[:, None]
    inner[(thickness < TMIN) | (thickness > TMAX) | (y[:, None] < 4)] = -np.inf
    top = _path(inner)
    x = np.arange(oct.WIDTH)
    centers = np.arange(inner.shape[1]) * STEP + (STEP - 1) / 2
    return np.stack([np.interp(x, centers, trace) for trace in (top, bottom)], axis=-1)


def _files(root, paths):
    """Conferir a correspondência publicada. Só expor TIFFs das âncoras ao segmentador."""
    result = []
    for p in paths:
        tiff = (root / ORIGINAL / (p[:-4] + ".TIFF")).resolve()
        if not tiff.is_relative_to(root) or not tiff.is_file():
            raise ValueError("Coleção incompleta de TIFFs Rasti.")
        result.append(tiff)
    return result


def _verified_anchors(zip_path, originals, volume=None):
    root = Path(originals).resolve()
    with oct._source(zip_path) as archive:
        index = oct._index(archive)
    if volume is not None and volume not in index:
        raise ValueError("Volume desconhecido.")
    anchors = defaultdict(list)
    full_hash, visible_hash = sha256(), sha256()
    for k, paths in index.items():
        for i, filename in enumerate(_files(root, paths)):
            if filename.stat().st_size > 2000000:
                raise ValueError("Tamanho do TIFF inesperado.")
            raw = filename.read_bytes()
            # Na conferência dos alvos ocultos somente os bytes opacos entram
            # no checksum. Nada segue para o decodificador ou normalizador.
            token = sha256(raw).digest()
            full_hash.update(token)
            if i % 2 == 0:
                visible_hash.update(token)
                if volume is None or k == volume:
                    anchors[k].append(raw)
    if full_hash.hexdigest() != TIFF_SHA256 or visible_hash.hexdigest() != ANCHOR_SHA256:
        raise ValueError("Divergência nos TIFFs da edição de referência.")
    return anchors


def _automatic(anchors, dimensions, paired=False):
    paths = []
    for raw in anchors:
        plane, size = _read(raw)
        dimensions[f"{size[0]}×{size[1]}"] += 1
        paths.append(segment(plane, paired))
    return np.array(paths)


def outer_view(zip_path, originals, volume, *, paired=False):
    """Apenas modo local. Contornos extraídos e reconstruídos, sem expor os TIFFs."""
    anchors = _verified_anchors(zip_path, originals, volume)
    samples = oct._load(zip_path)
    target = next(v for v in samples if v.code == volume)
    obs = _automatic(anchors[volume], Counter(), paired)
    ref = target.median[:, :, [0, -1]]
    n = len(ref)
    result = dict(
        layers=["ILM", "OBRPE"],
        unit="px",
        cuts=n,
        count=1,
        width=oct.WIDTH,
        hidden=list(range(1, n, 2)),
    )
    for method, alpha in [("linear", None), ("spline", oct._fit(samples)[volume])]:
        full = np.empty_like(ref)
        full[::2] = obs
        full[1::2] = oct._predict(obs, alpha)[0]
        error = np.abs(oct._distance(full) - oct._distance(ref))
        result[method] = oct._json(full.reshape(n, 128, 4, 2).mean(axis=2).transpose(2, 0, 1))
        result["error_" + method] = oct._json(np.nanmean(error.reshape(n, 128, 4), axis=2))
    return result


def _metric(pred, truth):
    return dict(
        mae=oct._loss(pred, truth),
        p95=float(np.nanquantile(np.abs(oct._distance(pred) - oct._distance(truth)), 0.95)),
        border_p95=np.nanquantile(np.abs(pred - truth), 0.95, axis=(0, 1)).tolist(),
        border_mae=np.nanmean(np.abs(pred - truth), axis=(0, 1)).tolist(),
        bias=float(np.nanmean(oct._distance(pred) - oct._distance(truth))),
    )


def evaluate(zip_path, originals):
    """Avaliar sem usar as imagens ocultas para segmentação, normalização ou seleção."""
    anchors = _verified_anchors(zip_path, originals)
    samples = oct._load(zip_path)
    main = _scores(samples, anchors, False)
    second = _scores(samples, anchors, True)
    main["exploratory"] = {
        "protocol": "paired-support-v1",
        "metrics": second["metrics"],
        "degradation": second["degradation"],
        "caution": "Revisão motivada pelos erros já vistos. Ainda requer dados independentes.",
    }
    return main


def _scores(samples, anchors, paired):
    selected = oct._fit(samples)
    dimensions = Counter()
    scores = defaultdict(list)
    degradation = defaultdict(list)
    for v in samples:
        obs = _automatic(anchors[v.code], dimensions, paired)
        ref = v.median[:, :, [0, -1]]
        scores["anchors"].append(_metric(obs, ref[::2]))
        manual = oct._predictions(v, selected[v.code])
        for method, alpha in [("linear", None), ("spline", selected[v.code])]:
            pred, projected = oct._predict(obs, alpha)
            stats = _metric(pred, ref[1::2])
            scores[method].append(dict(**stats, projected=projected))
            manual_mae = oct._loss(manual[method][0], v.median[1::2])
            degradation[method].append(stats["mae"] - manual_mae)
    return dict(
        protocol="oct5k-rasti-gradient-v1",
        unit="px",
        fidelity="F2",
        layers=["ILM", "OBRPE"],
        volumes=len(samples),
        anchors=sum(dimensions.values()),
        hidden=sum(len(v.median[1::2]) for v in samples),
        annotations=oct.SHA256,
        images_sha256=TIFF_SHA256,
        anchors_sha256=ANCHOR_SHA256,
        dimensions=dict(dimensions),
        metrics={key: oct._aggregate(rows) for key, rows in scores.items()},
        degradation={key: oct._summary(rows) for key, rows in degradation.items()},
        limits=[
            "Extração automática restrita às duas fronteiras externas.",
            "Partição por volume. Orientação física, escala e vínculo entre participantes não confirmados.",
            "Leituras informadas apenas na grade redimensionada de 512 × 512 px.",
        ],
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("originals", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            evaluate(args.zip_path, args.originals),
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
            indent=2,
        )
    )
