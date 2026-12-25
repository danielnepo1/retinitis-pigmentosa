"""Extensão declaradamente pós-hoc. Repetir validação com posições reamostradas."""
import numpy as np

from scripts.fase4.rho_dados import matrix, OUT, write
from scripts.fase4.rho_validar import by_position, predict_grouped


def draw_indices(positions, rng):
    unique, inverse = np.unique(positions, return_inverse=True)
    count = rng.multinomial(len(unique), np.full(len(unique), 1/len(unique)))
    # Multiplicar linhas nunca multiplica IDs de grupo.
    return np.repeat(np.arange(len(positions)), count[inverse]), count[count > 0]


def ols(x, y, groups):
    result = np.empty_like(y)
    design = np.c_[np.ones(len(y)), x]
    for g in np.unique(groups):
        held = groups == g
        coef, _, rank, _ = np.linalg.lstsq(design[~held], y[~held], rcond=None)
        if rank < design.shape[1]:
            raise ValueError('Ajuste singular')
        result[held] = design[held] @ coef
    return result


def score(x, y, positions, weights):
    out = []
    for method in (predict_grouped, ols):
        errors = []
        for name, n in [('M3', 1), ('S', 2)]:
            z = x[name] if method is predict_grouped else x[name][:, -n:]
            pred = method(z, y, positions)
            errors.append(np.average(by_position(abs(y-pred), positions), weights=weights))
        out.extend([*errors, errors[0]-errors[1]])
    return out


def run():
    _, pos, _, _, _, targets, designs = matrix()
    mask = np.isfinite(targets['Roushar'])
    x = {k: designs[k][mask] for k in ('M3', 'S')}
    y, p = targets['Roushar'][mask], pos[mask]
    rng = np.random.default_rng(4711)
    obs = score(x, y, p, None)
    result = []
    for _ in range(2000):
        i, counts = draw_indices(p, rng)
        result.append(score({k: v[i] for k, v in x.items()}, y[i], p[i], counts))
    low, high = np.quantile(result, [.025, .975], axis=0)
    rows = []
    for j, method in [(0, 'ridge_com_B'), (3, 'ols_sem_B')]:
        rows.append(dict(ensaio='Roushar', metodo=method, n_posicoes=len(set(p)),
                         mae_T=obs[j], mae_F_D=obs[j+1], ganho=obs[j+2],
                         li95=low[j+2], ls95=high[j+2], repeticoes=len(result), seed=4711))
    write(OUT/'retreino_exploratorio.csv', rows)
    print(rows)


if __name__ == '__main__':
    run()
