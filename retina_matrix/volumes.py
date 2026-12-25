"""Local OCT Table, by volume and method. CSV output contains restricted evaluation data."""

import argparse
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

from . import automatic, oct, release
from .validation import check


def _partition(samples):
    codes = [v.code for v in samples]
    check(len(codes) == 20 and len(set(codes)) == 20, "Missing or duplicate volumes.")
    groups = oct._folds(codes)
    check(
        len(groups) == 5 and all(len(g) == 4 for g in groups) and set().union(*groups) == set(codes),
        "Partition by volume is invalid.",
    )
    return {code: i for i, g in enumerate(groups, 1) for code in g}


def _measure(pred, ref, graders):
    check(
        pred.shape == ref.shape and pred.ndim == 3 and pred.shape[-1] in (2, 5), "Grade incompatível."
    )
    check(np.isfinite(pred).all() and np.all(np.diff(pred, axis=-1) >= 0), "Invalid prediction.")
    valid = np.isfinite(ref).all(axis=-1)
    check(valid.any() and np.array_equal(np.isnan(ref).all(axis=-1), ~valid), "Invalid reference.")
    observed = oct._distance(ref)[valid]
    predicted = oct._distance(pred)[valid]
    delta = predicted - observed
    stats = dict(
        cuts=len(pred),
        columns=valid.size,
        evaluable=int(valid.sum()),
        reference_px=float(observed.mean()),
        prediction_px=float(predicted.mean()),
        mae_px=float(np.mean(abs(delta))),
        bias_px=float(delta.mean()),
        p95_px=float(np.quantile(abs(delta), 0.95)),
    )
    for i, grader in enumerate(graders, 1):
        check(np.isfinite(oct._distance(grader)).any(), "No measurements from this grader.")
        stats[f"grader_{i}_mae_px"] = oct._loss(pred, grader)
    errors = np.abs(pred[valid] - ref[valid])
    for i, name in enumerate(oct.LAYERS):
        index = i if pred.shape[-1] == 5 else {0: 0, 4: 1}.get(i)
        values = errors[:, index] if index is not None else None
        stats[f"{name}_mae_px"] = float(values.mean()) if values is not None else None
        stats[f"{name}_p95_px"] = float(np.quantile(values, 0.95)) if values is not None else None
    return stats


def _rows(volume, fold, alpha, anchors):
    manual = {}
    modes = ["manual"] if anchors is None else ["manual", "auto", "paired"]
    for mode in modes:
        ref = volume.median
        if mode == "manual":
            obs = ref[::2]
        else:
            ref = ref[:, :, [0, -1]]
            obs = automatic._automatic(anchors, Counter(), paired=mode == "paired")
        estimates = {"anchors": (obs, 0)} if mode != "manual" else {}
        estimates.update(linear=oct._predict(obs, None), spline=oct._predict(obs, alpha))
        for method, (pred, projected) in estimates.items():
            start = int(method != "anchors")
            metrics = _measure(pred, ref[start::2], volume.graders[:, start::2])
            if mode == "manual":
                manual[method] = metrics["mae_px"]
            base = manual.get(method)
            yield dict(
                volume=volume.code,
                fold=fold,
                mode=mode,
                method=method,
                alpha=alpha if method == "spline" else None,
                projected=projected,
                **metrics,
                manual_mae_px=base,
                degradation_px=metrics["mae_px"] - base if base is not None else None,
            )


def _verify(rows, expected):
    for mode, methods in expected.items():
        for method, target in methods.items():
            group = [r for r in rows if r["mode"] == mode and r["method"] == method]
            check(len(group) == len({r["volume"] for r in group}) == 20, "Incomplete coverage.")
            anchors = method == "anchors"
            check(
                sum(r["cuts"] for r in group) == (275 if anchors else 255)
                and sum(r["evaluable"] for r in group) == (275 * 512 if anchors else 255 * 512 - 1),
                "Número de medidas divergente.",
            )
            for metric in ("mae", "bias", "p95"):
                if metric in target:
                    mean = np.mean([r[metric + "_px"] for r in group]).round(6)
                    check(mean == target[metric], "Aggregate error mismatch.")
            check(
                sum(r["projected"] for r in group) == target.get("projected", 0),
                "Projeções divergentes.",
            )


def evaluate(zip_path, originals=None):
    """First validate the entire table without producing a partial output."""
    expected = {"manual": release.published("oct")["metrics"]}
    images = None
    if originals is not None:
        auto = release.published("oct_auto")
        expected.update(auto=auto["metrics"], paired=auto["exploratory"]["metrics"])
        images = automatic._verified_anchors(zip_path, originals)
    samples = oct._load(zip_path)
    folds = _partition(samples)
    selected = oct._fit(samples)
    rows = []
    for v in samples:
        anchors = images[v.code] if images is not None else None
        rows.extend(_rows(v, folds[v.code], selected[v.code], anchors))
    _verify(rows, expected)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_path", type=Path)
    parser.add_argument("--originals", type=Path)
    args = parser.parse_args()
    try:
        rows = evaluate(args.zip_path, args.originals)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 9) if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
