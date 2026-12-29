"""Independent integer checks of D02-F1-C3 by minors and inclusion–exclusion."""

import json
from itertools import combinations, permutations
from math import prod
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1] / "manifests/discovery/cycle3/bench.json"
ROWS = [[1, 1, 1, 1], [1, 0, 0, 0], [0, 1, 1, 1], [0, 0, 0, 1], [0, 0, 1, 0]]
LATENTS = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1], [0, 1, 1, 0]]
GRID = [(0, 0), (1, 1), (2, 2), (4, 4), (4, 2)]  # Eighths


def require(ok, label):
    if not ok:
        raise ValueError(f"Bench discrepancy in {label}")


def determinant(matrix):
    total = 0
    for order in permutations(range(len(matrix))):
        sign = (-1)**sum(i > j for i, j in combinations(order, 2))
        total += sign * prod(matrix[k][v] for k, v in enumerate(order))
    return total


def rank(matrix):
    for n in range(min(len(matrix), 4), 0, -1):
        for rows in combinations(matrix, n):
            for cols in combinations(range(4), n):
                if determinant([[r[i] for i in cols] for r in rows]):
                    return n
    return 0


def coverage(e, a, total):
    # Convolve the three signed error supports for Y - K - Z.
    ways = {0: 1}
    for _ in range(3):
        updated = {}
        for error, count in ways.items():
            for step in {-e, e, 0}:
                updated[error + step] = updated.get(error + step, 0) + count
        ways = updated
    return sum(w for error, w in ways.items() if abs(error) <= 3*a) * total // sum(ways.values())


def boxes(expected, n, e, a):
    # Count Cartesian intersections one dimension at a time, without enumerating observations.
    correct = wrong = covered = union = 0
    for truth, values in expected.items():
        choices = [{x-e, x, x+e} for x in values]
        for k in range(1, 6):
            for subset in combinations("ABCDE", k):
                points = prod(sum(all(abs(p - expected[s][i]) <= a for s in subset) for p in vals)
                              for i, vals in enumerate(choices))
                if subset == (truth,):
                    covered += points
                signed = (-1)**(k-1) * points
                union += signed
                # Singletons subtract every intersection with other accepted labels.
                correct += signed * int(truth in subset)
                wrong += signed * (k - int(truth in subset))
    total = 5 * (3 if e else 1)**n
    return dict(error_radius=e/8, assumed_radius=a/8, total=total, correct=correct, wrong=wrong,
                ambiguous=union-correct-wrong, empty=total-union, covered=covered,
                residual_covered=coverage(e, a, total) if n >= 4 else None)


def review(data):
    require((data["level"], data["clinical_n"], data["eligible"]) == ("F1", 0, False), "scope")
    require(len(data["designs"]) == 5 and len(data["precision"]) == 9, "completeness")
    for n, design in enumerate(data["designs"], 1):
        rows = ROWS[:n]
        require(rank(rows) == design["rank"], "rank")
        require([key for key, x in zip("CUMBR", LATENTS) if rank(rows+[x]) == rank(rows)]
                == design["identified"], "identified targets")
        require(design["channels"] == list("YKXZW"[:n]), "observation order")
        scaled = {}
        for label, (c, u, m, b) in data["templates"].items():
            expected = [c+u+m+b, c, u+m+b, b, m][:n]
            require(design["expected"][label] == expected, "template readings")
            scaled[label] = [int(8*x) for x in expected]
            require(expected == [v/8 for v in scaled[label]], "integer scaling")
        groups = {}
        for key in "ABCDE":
            groups.setdefault(tuple(scaled[key]), []).append(key)
        require([group for group in groups.values() if len(group) > 1] == design["collisions"], "collisions")
        require(design["stress"] == [boxes(scaled, n, e, a) for e, a in GRID], "stress grid")
    for row in data["precision"]:
        h, b, j = [row[k] for k in ("half_width_sd", "bias_fraction", "per_arm")]
        require(j is None if b >= 1 else (j-1)*(h-h*b)**2 < 2*1.96**2 <= j*(h-h*b)**2, "precision")
    for name, bounds in (("envelope", [-0.75, -0.25]), ("wider_envelope", [-1.125, 0.125])):
        require(data[name]["state"] == "BLOCKED" and data[name]["bounds"] == bounds, "residual")


if __name__ == "__main__":
    review(json.loads(BENCH.read_text()))
    print("PASS · five designs, exact ranks and collisions, 25 grids, nine precision rows, two blocked envelopes")
