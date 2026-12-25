"""Comparações agrupadas especificadas em docs/fase4/PROTOCOLOS/RHO.md."""
import numpy as np
from scipy.stats import spearmanr

from scripts.fase4.rho_dados import matrix, old, OUT, write


def predict_grouped(x, y, groups):
    """Predições fora da amostra. Sem rótulos do teste na padronização ou no ajuste."""
    if len(np.unique(groups)) < 2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Partições ou valores inválidos')
    pred = np.full(len(y), np.nan)
    for fold in np.unique(groups):
        test = groups == fold
        train = ~test
        pred[test] = old.predict(x, y, train, test) if x.shape[1] else y[train].mean()
    if not np.isfinite(pred).all():
        raise ValueError('Falha na cobertura de teste')
    return pred


def by_position(values, pos):
    labels, index, counts = np.unique(pos, return_inverse=True, return_counts=True)
    return np.bincount(index, weights=values, minlength=len(labels))/counts


def boot(scores):
    """Mesmos índices em todos os modelos e contrastes de uma análise."""
    rng = np.random.default_rng(4701)
    n = len(scores)
    return scores[rng.integers(0, n, (10000, n))].mean(axis=1)


def evaluate(y, pred, pos):
    ae = by_position(abs(y-pred), pos)
    rmse = np.sqrt(by_position((y-pred)**2, pos).mean())
    rho = spearmanr(y, pred).statistic if np.ptp(y) and np.ptp(pred) else ''
    lo, hi = np.quantile(boot(ae), [.025, .975])
    return dict(mae=ae.mean(), li95=lo, ls95=hi, rmse=rmse, spearman=rho), ae


def contrast(a, b, family=False):
    delta = a-b
    draws = boot(delta)
    low, high = np.quantile(draws, [.025, .975])
    l, h = np.quantile(draws, [.025/3, 1-.025/3]) if family else ('', '')
    return dict(ganho_mae=delta.mean(), li95=low, ls95=high, li_bonf=l, ls_bonf=h)


def run():
    ids, pos, seg, both, prior, targets, designs = matrix()
    performance, gains, predictions, coverage = [], [], [], []
    valid = np.isfinite(designs['M4'][:, -1])
    for name, target in targets.items():
        available = np.isfinite(target)
        subsets = {'total': available, 'segmento': available}
        if name == 'Roushar':
            subsets.update(sem_janela=available & (abs((pos-.5)/348-.5) > .05),
                           ambos=available & both, sem_pares=available & ~prior)
        if name != 'Manian':
            subsets['estrutura'] = available & valid
        for subset, use in subsets.items():
            p, y = pos[use], target[use]
            groups = seg[use] if subset == 'segmento' else (p % 5 if name == 'Manian' else p)
            meta = dict(ensaio=name, recorte=subset, trocas=len(y), posicoes=len(set(p)),
                        folds=len(set(groups)))
            eligible = len(set(p)) >= 20 and len(set(groups)) >= 2
            coverage.append(dict(**meta, removidas=int(available.sum()-use.sum()),
                                 estado='avaliado' if eligible else 'insuficiente'))
            if not eligible:
                continue
            models, pairs = ['M0', 'M1', 'M2', 'B'], [('M0','B'), ('M1','B'), ('M2','B')]
            if name != 'Manian':
                models += ['M3']
                pairs += [('B','M3')]
            if name == 'Roushar':
                models += ['F','D','S']
                pairs += [('M3','S'), ('F','S'), ('D','S')]
            if subset == 'estrutura':
                models, pairs = ['M3','M4'], [('M3','M4')]
            losses, fitted = {}, {}
            for model in models:
                pred = predict_grouped(designs[model][use], y, groups)
                fitted[model] = pred
                stats, losses[model] = evaluate(y, pred, p)
                performance.append(dict(**meta, modelo=model, **stats))
            for first, second in pairs:
                diff = contrast(losses[first], losses[second], second == 'S')
                gains.append(dict(**meta, comparador=first, ampliado=second, **diff))
            for i, key in enumerate(ids[use]):
                predictions.append(dict(ensaio=name, recorte=subset, troca=key,
                                        posicao=p[i], fold=groups[i], observado=y[i],
                                        **{k: fitted[k][i] if k in fitted else ''
                                           for k in designs}))
    for file, rows in [('cobertura', coverage), ('desempenho', performance),
                       ('ganho', gains), ('predicoes', predictions)]:
        write(OUT / (file+'.csv'), rows)
    print(f'RHO · {len(coverage)} recortes, {len(performance)} modelos, {len(gains)} contrastes')


if __name__ == '__main__':
    run()
