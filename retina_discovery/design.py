"""F1 identifiability of the D01 measurement equation, without study data."""

import numpy as np

from .transfer import simulate


def _example(cell_ratio, per_cell):
    # All inputs are synthetic log2 changes at two unspecified ages.
    bulk = [simulate(2 ** (c + r), 1) for c, r in zip(cell_ratio, per_cell, strict=True)]
    return dict(cell_ratio=cell_ratio, per_cell=per_cell, bulk=bulk)


def _sensitivity(rows):
    """Per-age sensitivity and worst-case amplification for bounded absolute errors."""
    matrix = np.array(rows, dtype=float)
    rank = int(np.linalg.matrix_rank(matrix))
    result = dict(rows=rows, rank=rank, condition_2=None, error_factors=None)
    if rank == 2:
        factors = np.abs(np.linalg.inv(matrix)).sum(axis=1)
        result.update(condition_2=round(float(np.linalg.cond(matrix)), 8),
                      error_factors=factors.round(8).tolist())
    return result


def analyze():
    """Return deterministic synthetic controls and design diagnostics per age."""
    bulk = [1, 1]
    designs = {
        "bulk": _sensitivity([bulk]),
        "repeat_bulk": _sensitivity([bulk, bulk]),
        "counts": _sensitivity([bulk, [1, 0]]),
        "per_cell": _sensitivity([bulk, [0, 1]]),
        "near_duplicate": _sensitivity([bulk, [1, 0.9]]),
    }
    return dict(
        level="F1", clinical_n=0, eligible=False, unit="log2 contrast",
        ages=["early", "late"], bulk_rank=designs["bulk"]["rank"],
        joint_rank=designs["counts"]["rank"], designs=designs,
        examples=dict(null=_example([0, 0], [0, 0]),
                      composition=_example([-1, -2], [0, 0]),
                      expression=_example([0, 0], [-1, -2]),
                      cancellation=_example([-1, -2], [1, 2])),
        next="Match regional rod and cone counts with cell-resolved RNA at each stage. "
             "Measure electrical response separately.",
    )
