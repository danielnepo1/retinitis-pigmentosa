"""RUSH2A contract: synthetic checks only; never load clinical participant data.

The official grid and release remain unavailable. No modeling or clinical validation.
"""
import math
import random
import statistics
from fractions import Fraction

STATUS = "BLOQUEADO POR ACESSO"


def require_synthetic(kind):
    if kind != "synthetic":
        raise PermissionError(STATUS + ": contrato aceita apenas fixtures sintéticas")


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def study_eye(eyes, *, kind):
    """Use original study-eye flag; never choose by follow-up or measured EZ."""
    require_synthetic(kind)
    if not eyes or any(type(eye.get("original_study_eye")) is not bool for eye in eyes):
        raise ValueError("original study-eye flag missing")
    if len({eye["eye_id"] for eye in eyes}) != len(eyes):
        raise ValueError("duplicate eye identifier")
    selected = [eye for eye in eyes if eye["original_study_eye"]]
    if len(selected) != 1:
        raise ValueError("exactly one original study eye is required")
    return selected[0]["eye_id"]


def baseline_mean(repeats, *, kind):
    """Each repeat: month, grid_ok, complete, approved, reliability, points.

    Points must already represent unique official loci; no guessed grid here.
    """
    require_synthetic(kind)
    if not 2 <= len(repeats) <= 3:
        raise ValueError("expected two or three baseline repeats")
    accepted = []
    for r in repeats:
        if r["month"] != 0:
            raise ValueError("follow-up prohibited in baseline features")
        if not _finite(r["reliability"]) or not 0 <= r["reliability"] <= 100:
            raise ValueError("unknown reliability")
        if all(r[k] is True for k in ("grid_ok", "complete", "approved")) and r["reliability"] <= 30:
            p = r["points"]
            if not p or not all(_finite(v) for v in p.values()):
                raise ValueError("missing/censored points need the official dictionary")
            accepted.append(p)
    if len(accepted) < 2:
        raise ValueError("fewer than two valid baseline repeats")
    if any(set(p) != set(accepted[0]) for p in accepted):
        raise ValueError("inconsistent official loci")
    return {k: statistics.mean(p[k] for p in accepted) for k in sorted(accepted[0])}


def transition(points, peripheral_neighbors, *, kind):
    """One baseline-only rule, >=8 dB, outward drop >=7 dB, >=5 loci.

    Adjacency MUST come from the authorized official grid before real use.
    Equal qualifying fractions are kept together; no OCT argument is accepted.
    """
    require_synthetic(kind)
    if not points or not all(_finite(v) for v in points.values()):
        raise ValueError("invalid basal values")
    groups = {}
    for inner, neighbors in peripheral_neighbors.items():
        if inner not in points or not 1 <= len(neighbors) <= 4:
            raise ValueError("invalid grid")
        if len(set(neighbors)) != len(neighbors) or inner in neighbors or any(n not in points for n in neighbors):
            raise ValueError("invalid adjacency")
        fraction = Fraction(sum(points[inner] - points[n] >= 7 for n in neighbors), len(neighbors))
        if points[inner] >= 8 and fraction:
            groups.setdefault(fraction, []).append(inner)
    selected = []
    for fraction in sorted(groups, reverse=True):
        selected.extend(sorted(groups[fraction]))
        if len(selected) >= 5:
            break
    if len(selected) < 5:
        raise ValueError("fewer than five functional transition loci")
    return tuple(selected), statistics.mean(points[k] for k in selected)


def participant_folds(ids, *, kind, k=5):
    require_synthetic(kind)
    ids = sorted(set(ids))
    if k < 2 or len(ids) < k:
        raise ValueError("insufficient participants")
    random.Random(4702).shuffle(ids)
    return {identifier: index % k for index, identifier in enumerate(ids)}


def paired_errors(observed, augmented, base, *, kind, draws=2000):
    """Conditional paired bootstrap of fixed out-of-fold participant errors."""
    require_synthetic(kind)
    n = len(observed)
    if n < 2 or len(augmented) != n or len(base) != n or draws < 100:
        raise ValueError("paired predictions required")
    if not all(_finite(v) for a in (observed, augmented, base) for v in a):
        raise ValueError("finite observations required")
    diff = [abs(y-a) - abs(y-b) for y, a, b in zip(observed, augmented, base)]
    rng = random.Random(4702)
    boot = sorted(statistics.mean(diff[rng.randrange(n)] for _ in range(n)) for _ in range(draws))
    return {"delta_mae": statistics.mean(diff), "ci95": (boot[int(.025*draws)], boot[min(draws-1, int(.975*draws))]), "conditional": True}


def validate_visit_contract(visit, *, kind):
    """Schema check only. Fail closed if units, repeat IDs or study visit are unclear."""
    require_synthetic(kind)
    if not visit.get('participant_id') or not visit.get('eye_id'):
        raise ValueError('missing synthetic keys')
    if visit.get('ez_unit') != 'mm2' or visit.get('ez_gradable') is not True:
        raise ValueError('expected gradable EZ area in mm2')
    if not _finite(visit.get('ez')) or visit['ez'] < 0:
        raise ValueError('missing or invalid EZ area')
    if not _finite(visit.get('month')):
        raise ValueError('unknown elapsed time')
    if visit.get('nominal') == '48m':
        if abs(visit['month']-48) > 6 or 'repeats' in visit:
            raise ValueError('outside window or follow-up features supplied')
    elif visit.get('nominal') == 'baseline' and visit['month'] == 0:
        repeats = visit.get('repeats', [])
        ids = [r.get('repeat_id') for r in repeats]
        if not all(ids) or len(ids) != len(set(ids)):
            raise ValueError('missing or duplicate repeat identifier')
        if visit.get('sp_unit') != 'dB' or not _finite(visit.get('sp_mean')):
            raise ValueError('invalid static perimetry summary')
        baseline_mean(repeats, kind=kind)
    else:
        raise ValueError('only baseline and nominal 48m visits accepted')


if __name__ == "__main__":
    print(STATUS + " — somente contrato e testes sintéticos; nenhuma análise clínica executada")
