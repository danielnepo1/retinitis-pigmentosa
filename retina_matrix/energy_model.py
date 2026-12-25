"""Modelo efetivo do sinal ATeam1.03, sem inversão para concentração de ATP."""

from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np
from scipy.optimize import least_squares


def _integral(y, t):
    """Quadratura trapezoidal em intervalos físicos possivelmente desiguais."""
    return float(np.dot((y[1:] + y[:-1]) / 2, np.diff(t)) / (t[-1] - t[0]))


def metrics(t, measured, predicted):
    t, y, z = (np.asarray(x, dtype=float) for x in (t, measured, predicted))
    if (
        t.ndim != 1
        or t.shape != y.shape
        or y.shape != z.shape
        or len(t) < 2
        or not np.isfinite([t, y, z]).all()
        or np.any(np.diff(t) <= 0)
    ):
        raise ValueError("Curvas incompatíveis ou instantes inválidos.")
    error = z - y
    centered = t - t.mean()
    return dict(
        mae_ns=_integral(abs(error), t),
        bias_ns=_integral(error, t),
        rmse_ns=math.sqrt(_integral(error**2, t)),
        slope_error_ns_min=float(centered @ error / (centered @ centered)),
    )


def step(available, minutes, supply, demand):
    """Balanço normalizado exato numa fase de taxas constantes por minuto.

    Estado A disponível e reserva D=1-A. Consumo d*A, reposição s*D. O total
    de entrada e o de saída são integrais, não taxas instantâneas.
    """
    if not all(map(math.isfinite, (available, minutes, supply, demand))) or not (
        0 <= available <= 1 and minutes >= 0 and supply >= 0 and demand >= 0
    ):
        raise ValueError("Reserva, tempo ou taxa fora do domínio.")
    rate = supply + demand
    if not math.isfinite(rate * (minutes + 1)):
        raise ValueError("Intervalo ou taxa fora de escala.")
    if not rate:
        return dict(available=available, reserve=1 - available, inflow=0.0, outflow=0.0)
    target = supply / rate
    relaxation = -math.expm1(-rate * minutes)
    offset = (available - target) * relaxation / rate
    final = (1 - relaxation) * available + relaxation * target
    incoming = max(0.0, supply * ((demand / rate) * minutes - offset))
    outgoing = max(0.0, demand * (target * minutes + offset))
    if not 0 <= final <= 1 or abs(math.fsum([final, -available, -incoming, outgoing])) > 1e-10:
        raise ArithmeticError("Balanço energético incompatível.")
    return dict(available=final, reserve=1 - final, inflow=incoming, outflow=outgoing)


@dataclass(frozen=True)
class Sensor:
    """Variações referidas ao basal. O ganho e a curvatura exigem controle independente."""

    gain_ns: float
    saturation: float = 0.0
    drift_ns_min: float = 0.0

    def __post_init__(self):
        if (
            not all(map(math.isfinite, (self.gain_ns, self.saturation, self.drift_ns_min)))
            or self.gain_ns <= 0
            or self.saturation < 0
        ):
            raise ValueError("Parâmetro do leitor inválido.")

    def read(self, available, baseline_ns, elapsed_min):
        a = np.asarray(available, float)
        t = np.asarray(elapsed_min, float)
        if (
            not np.isfinite(a).all()
            or np.any((a < 0) | (a > 1))
            or not np.isfinite(t).all()
            or not math.isfinite(baseline_ns)
            or baseline_ns <= 0
        ):
            raise ValueError("Fora do domínio do sensor.")
        deficit = 1 - a
        signal = (
            baseline_ns
            + self.drift_ns_min * t
            + self.gain_ns * deficit / (1 + self.saturation * deficit)
        )
        if np.any(signal <= 0) or not np.isfinite(signal).all():
            raise ValueError("Leitura não física.")
        return signal


def _predict(t, params):
    amplitude, rate, delay = params
    return amplitude * (-np.expm1(-rate * np.maximum(t - delay, 0)))


@dataclass(frozen=True)
class Fit:
    amplitude_ns: float
    rate_min_inv: float
    lag_min: float
    constrained: bool
    jacobian_rank: int
    alternatives: tuple
    duration: float

    def predict(self, t, base, alternative=None):
        t = np.asarray(t, dtype=float)
        if (
            not np.isfinite(t).all()
            or (t < 0).any()
            or (t > self.duration + 1e-9).any()
            or not math.isfinite(base)
            or base <= 0
        ):
            raise ValueError("Previsão fora da janela de ajuste ou basal inválido.")
        params = (
            (self.amplitude_ns, self.rate_min_inv, self.lag_min)
            if alternative is None
            else self.alternatives[alternative]
        )
        return base + _predict(t, params)

    def describe(self):
        return dict(
            amplitude_ns=self.amplitude_ns,
            rate_min_inv=self.rate_min_inv,
            lag_min=self.lag_min,
            constrained=self.constrained,
            jacobian_rank=self.jacobian_rank,
            similar_solutions=len(self.alternatives),
        )


def fit(t, delta, sigma=None, rho=0.0, weights=None):
    """Ajustar a trajetória média de depleção. Cada linha é uma série basalizada.

    Sem ganho e curva de calibração, só são estimáveis a amplitude efetiva,
    a taxa de relaxação conjunta e o atraso total. Não identificar demanda,
    ganho instrumental, influxo ou atraso do leitor separadamente.
    """
    t = np.asarray(t, float)
    d = np.atleast_2d(np.asarray(delta, float))
    if (
        t.ndim != 1
        or d.ndim != 2
        or len(t) < 6
        or d.shape[1] != len(t)
        or not len(d)
        or not np.isfinite(t).all()
        or not np.isfinite(d).all()
        or t[0] < 0
        or np.any(np.diff(t) <= 0)
        or not 0 <= rho < 1
    ):
        raise ValueError("Dados insuficientes, não finitos, sem ordem ou correlação inválida.")
    sigma = np.ones_like(d) if sigma is None else np.asarray(sigma, float)
    if sigma.shape != d.shape or not np.isfinite(sigma).all() or np.min(sigma) <= 0:
        raise ValueError("Incerteza de leitura inválida.")
    w = np.ones(len(d)) if weights is None else np.asarray(weights, float)
    if w.shape != (len(d),) or not np.isfinite(w).all() or np.min(w) <= 0:
        raise ValueError("Pesos de ajuste inválidos.")
    dt = np.diff(t)
    ar = rho ** (dt / np.median(dt))

    def residuals(params):
        r = (_predict(t, params) - d) / sigma
        r[:, 1:] = (r[:, 1:] - ar * r[:, :-1]) / np.sqrt(1 - ar**2)
        return (r * np.sqrt(w[:, None])).ravel()

    duration = float(t[-1])
    amplitude = float(np.average(d[:, -max(2, len(t) // 5) :].mean(axis=1), weights=w))
    if amplitude <= 0:
        raise ValueError("O treino não sustenta a direção de depleção.")
    solutions = []
    bounds = ([0.0, 0.01 / duration, 0.0], [np.inf, 10 / dt.min(), duration / 2])
    for rate in (1 / duration, 5 / duration, 14 / duration):
        for lag in (0.01, 0.125, 0.25):
            result = least_squares(
                residuals,
                [amplitude, rate, duration * lag],
                bounds=bounds,
                max_nfev=500,
                ftol=1e-11,
                xtol=1e-11,
                gtol=1e-11,
            )
            if result.success and np.isfinite(result.cost):
                solutions.append(result)
    if not solutions:
        raise ValueError("Ajuste não convergiu.")
    best = min(solutions, key=lambda sol: sol.cost)
    # Somente diagnóstico numérico entre pontos de partida, sem interpretação probabilística.
    candidates = []
    for s in sorted(solutions, key=lambda sol: sol.cost):
        if s.cost <= best.cost * 1.01 + 1e-14 and not any(
            np.allclose(q, s.x, rtol=1e-4, atol=1e-5) for q in candidates
        ):
            candidates.append(tuple(map(float, s.x)))
    return Fit(
        *map(float, best.x),
        bool(np.any(best.active_mask)),
        int(np.linalg.matrix_rank(best.jac)),
        tuple(candidates),
        duration,
    )
