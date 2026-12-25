"""G6. Second implementation of surface contrast. Does not use the adjustment of analysis."""
import csv
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/phase4/rho'
CACHE = ROOT.parent/'rhocache'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def refit(x, y, group):
    pred = np.empty(len(y))
    for fold in set(group):
        test = group == fold
        tr = ~test
        sd = x[tr].std(0)
        sd[sd <= 1e-8] = 1
        z = (x-x[tr].mean(0))/sd
        center = y[tr].mean()
        # Unitary penalty as pseudoline, SVD solution.
        design = np.vstack((z[tr], np.eye(z.shape[1])))
        rhs = np.r_[y[tr]-center, np.zeros(z.shape[1])]
        pred[test] = z[test] @ np.linalg.lstsq(design, rhs, rcond=None)[0] + center
    return pred


def check():
    a = read(OUT/'matrix.csv')
    source = {r['protein']:float(r['composite_score']) for r in read(CACHE/'supplementary-table-1.csv')
              if r['consequence']=='missense'}
    data = read(CACHE/'Roushar_McKee_2022.csv')
    col = next(k for k in data[0] if '(Apo) Mean' in k)
    surface = {r['Mutation']:float(r[col]) for r in data if r['Mutation'] in source}
    ids = np.array([r['substitution'] for r in a])
    pos = np.array([int(r['position']) for r in a])
    t = np.array([source[k] for k in ids])
    background = {p: np.mean([v for k,v in source.items() if int(k[1:-1])==p and k not in surface])
                  for p in set(pos)}
    f = np.array([background[p] for p in pos])
    np.testing.assert_allclose(f, [float(r['background_without_Roushar']) for r in a], rtol=0, atol=1e-8)
    aa = sorted(set(k[0] for k in ids))
    regions = sorted({r['region'] for r in a})
    base = np.array([[int(k[0]==v) for v in aa]+[int(r['region']==v) for v in regions]+
                     [int(k[1:-1])/348]+[int(k[-1]==v) for v in aa]+
                     [float(r[c]) for c in ('grantham','hydro_abs','load_abs')] for k,r in zip(ids,a)])
    x = {'M3':np.c_[base,t], 'S':np.c_[base,f,t-f]}
    y = np.array([np.log10(surface[k]) if k in surface else np.nan for k in ids])
    seg = np.array([int(r['segment']) for r in a])
    both = np.array([r['two_methods']=='1' for r in a])
    prior = {int(r['position']) for r in read(ROOT/'findings/rho_pairs.csv')}
    valid = np.isfinite(y)
    masks = dict(total=valid, segment=valid, sem_janela=valid&~(((pos-.5)/348>=.45)&((pos-.5)/348<.55)),
                 both=valid&both, sem_pares=valid&~np.isin(pos,list(prior)))
    original = read(OUT/'predictions.csv')
    contrasts = read(OUT/'gain.csv')
    for name, use in masks.items():
        target, positions = y[use], pos[use]
        groups = seg[use] if name=='segment' else positions
        losses = {}
        for model, features in x.items():
            pred = refit(features[use], target, groups)
            saved = {r['substitution']:float(r[model]) for r in original
                     if r['assay']=='Roushar' and r['subset']==name}
            np.testing.assert_allclose(pred, [saved[k] for k in ids[use]], rtol=0, atol=1e-8)
            losses[model] = np.array([np.mean(abs(target[positions==v]-pred[positions==v]))
                                      for v in sorted(set(positions))])
        delta = losses['M3']-losses['S']
        draw = np.random.Generator(np.random.PCG64(4701)).integers(0,len(delta),(10000,len(delta)))
        quant = np.quantile(delta[draw].mean(1),[.025,.975,.025/3,1-.025/3])
        row = next(r for r in contrasts if r['assay']=='Roushar' and r['subset']==name
                   and r['comparator']=='M3' and r['expanded']=='S')
        np.testing.assert_allclose([delta.mean(), *quant], [float(row[c]) for c in
                                   ('gain_mae','li95','ls95','li_bonf','ls_bonf')], rtol=0, atol=1e-8)
        print(name, len(delta), round(float(delta.mean()),9), 'OK')


if __name__ == '__main__':
    check()
