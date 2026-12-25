"""Dimensionamento exploratório para o critério de ganho em MAE da Matrix."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np
from scipy.special import betaincinv

HEADER = ("partition", "unit", "group", "reference_mae", "candidate_mae")
# Mesma regra de reamostragem do avaliador de reservas.
BOOTSTRAPS = 2000
BOOT_SEED = 3001


def _pilot(data):
    reader = csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(next(reader, [])) != HEADER:
        raise ValueError("Cabeçalho inválido. Use " + ",".join(HEADER))
    groups = set()
    gains = []
    domain = None
    for row in reader:
        if len(row) != len(HEADER) or not all(x and x == x.strip() for x in row):
            raise ValueError("Linha incompleta ou ambígua no piloto.")
        partition, unit, group, ref, model = row
        if partition not in ("pilot", "synthetic") or not unit.isprintable() or len(unit) > 32:
            raise ValueError("Exige piloto ou demonstração sintética com unidade explícita.")
        if domain is None:
            domain = partition, unit
        if domain != (partition, unit) or group in groups or not group.isprintable():
            raise ValueError("Grupo repetido, unidade inválida ou partições distintas.")
        groups.add(group)
        try:
            a, b = float(ref), float(model)
        except ValueError:
            raise ValueError("MAEs inválidos no piloto.") from None
        if not all(math.isfinite(x) and x >= 0 for x in (a, b)):
            raise ValueError("MAEs devem ser finitos e não negativos.")
        gains.append(a - b)
    if len(gains) < 2:
        raise ValueError("São necessárias ao menos duas unidades independentes no piloto.")
    return domain, np.asarray(sorted(gains))


def _weights(n):
    """Contagens dos índices sorteados pelo bootstrap fixo de validation.evaluate."""
    rng = np.random.default_rng(BOOT_SEED)
    weights = np.empty((BOOTSTRAPS, n))
    for row in weights:
        row[:] = np.bincount(rng.integers(n, size=n), minlength=n)
    return weights


def _rate(hits, simulations, tail):
    # Intervalo exato de Clopper–Pearson, inclusive em 0 e 100% de sucessos.
    low = betaincinv(hits, simulations - hits + 1, tail) if hits else 0.0
    high = betaincinv(hits + 1, simulations - hits, 1 - tail) if hits < simulations else 1.0
    return dict(hits=hits, estimate=hits / simulations, mc_ci95=[float(low), float(high)])


def _scenario(residuals, n, effect, margin, simulations, seed, tail):
    # Cada tamanho preserva o mesmo sorteio mesmo se mudar a grade de planejamento.
    rng = np.random.default_rng([seed, n])
    weights = _weights(n)
    hits = boundary = 0
    for start in range(0, simulations, 128):
        count = min(128, simulations - start)
        studies = rng.choice(residuals, size=(count, n), replace=True)
        bootstrap = np.einsum("ig,bg->ib", studies, weights) / n
        lower = np.quantile(bootstrap, 0.025, axis=1)
        # Transladar todas as diferenças desloca o percentil na mesma quantidade.
        hits += int(np.count_nonzero(lower > margin - effect))
        boundary += int(np.count_nonzero(lower > 0))
    null = _rate(boundary, simulations, tail)
    return dict(
        groups=n,
        power=_rate(hits, simulations, tail),
        at_margin=null,
        excess_at_margin=null["mc_ci95"][0] > 0.025,
    )


def estimate(path, *, effect, margin, sizes, target=0.8, simulations=2000, seed=3049):
    """Apenas diferenças por grupo de um piloto. Nenhum banco de reserva é aberto."""
    if not all(type(x) in (int, float) and math.isfinite(x) for x in (effect, margin, target)):
        raise ValueError("Parâmetros numéricos inválidos.")
    if not (effect > margin >= 0 and 0 < target < 1):
        raise ValueError("Exige efeito maior que a margem não negativa e potência entre 0 e 1.")
    if type(seed) is not int or seed < 0 or type(simulations) is not int or simulations < 1:
        raise ValueError("Semente não negativa e número positivo de simulações obrigatórios.")
    if not sizes or not all(type(n) is int and 2 <= n <= 5000 for n in sizes):
        raise ValueError("Use tamanhos inteiros de 2 a 5.000 grupos por estudo.")
    if len(set(sizes)) != len(sizes):
        raise ValueError("Grade com tamanho duplicado.")
    data = Path(path).read_bytes()
    (partition, unit), gains = _pilot(data)
    with np.errstate(over="raise", invalid="raise"):
        center = float(gains.mean())
        sd = float(gains.std(ddof=1))
        if sd == 0 or gains[0] == gains[-1]:
            raise ValueError("Dispersão nula no piloto. Não é possível dimensionar.")
        # Corrigir a variância da distribuição empírica para reproduzir o desvio amostral.
        residuals = (gains - center) * math.sqrt(len(gains) / (len(gains) - 1))
        tail = 0.05 / (4 * len(sizes))  # Duas caudas, duas taxas e todos os tamanhos.
        rows = [_scenario(residuals, n, effect, margin, simulations, seed, tail) for n in sorted(sizes)]
    first = next((r["groups"] for r in rows if r["power"]["mc_ci95"][0] >= target), None)
    return dict(
        status="PLANEJAMENTO EXPLORATÓRIO",
        criterion="Limite inferior do IC de 95% do ganho em MAE acima da margem",
        partition=partition,
        unit=unit,
        pilot_sha256=hashlib.sha256(data).hexdigest(),
        pilot_groups=len(gains),
        pilot_mean_gain=center,
        pilot_sd_gain=sd,
        effect=effect,
        margin=margin,
        target=target,
        simulations=simulations,
        seed=seed,
        bootstrap_replicates=BOOTSTRAPS,
        bootstrap_seed=BOOT_SEED,
        first_power_size=first,
        scenarios=rows,
        limits=[
            "A primeira opção considera somente potência para ganho. Confira o risco na margem.",
            "Os intervalos de Monte Carlo não incluem a incerteza do piloto ou do efeito.",
            "Exige grupos independentes e dispersão transportável. Sem liberação de modelo.",
        ],
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pilot", type=Path, help="CSV de piloto por grupo independente")
    p.add_argument("--effect", required=True, type=float, help="Ganho médio esperado em MAE")
    p.add_argument("--margin", required=True, type=float, help="Ganho mínimo aceitável em MAE")
    p.add_argument("--sizes", nargs="+", required=True, type=int, help="Números de grupos avaliáveis")
    p.add_argument("--target", type=float, default=0.8, help="Potência desejada (padrão 0,80)")
    p.add_argument("--simulations", type=int, default=2000, help="Estudos por tamanho (padrão 2000)")
    p.add_argument("--seed", type=int, default=3049, help="Semente da simulação")
    args = vars(p.parse_args())
    path = args.pop("pilot")
    try:
        print(json.dumps(estimate(path, **args), ensure_ascii=False, allow_nan=False, indent=2))
    except (ValueError, OSError, ArithmeticError, csv.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
