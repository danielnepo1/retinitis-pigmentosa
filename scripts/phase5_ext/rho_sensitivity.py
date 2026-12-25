"""Post-result diagnostics, they don't replace the main protocol."""
from collections import defaultdict
from statistics import median

import numpy as np
from scripts.phase4.rho_refitting import draw_indices
from scripts.phase4.rho_validate import by_position
from scripts.phase5_ext.rho import M, OUT, designs, predict_grouped, read, reference, write


def refit(data):
    y = np.array([float(r['response']) for r in data])
    p = np.array([int(r['position']) for r in data])
    x = designs([r['substitution'] for r in data],reference()[1])
    rng = np.random.default_rng(5106)
    results = []
    for _ in range(2000):
        i, weights = draw_indices(p,rng)
        loss = {}
        for key in x:
            pred = predict_grouped(x[key][i],y[i],p[i])
            loss[key] = np.average(by_position(abs(y[i]-pred),p[i]), weights=weights)
        results.append([loss['B']-loss['M3'],loss['M0']-loss['T']])
    q = np.quantile(results,[.025,.5,.975],axis=0)
    return [dict(base=a,expanded=b,n=2000,seed=5106,p025=q[0,i],median=q[1,i],
                 p975=q[2,i]) for i,(a,b) in enumerate([('B','M3'),('M0','T')])]


def main():
    rows = read(OUT/'pairs.csv')
    direct = [r for r in rows if r['dashboard']=='directed']
    margins = []
    for r in direct:
        t,s,y,c = map(float,[r['T'],r['EP_T'],r['response'],r['semi_IC95']])
        margins.append(dict(substitution=r['substitution'],t_minus=t-1.96*s,t_plus=t+1.96*s,
            signal_minus=y-c,signal_plus=y+c,discordance_margins=int(
                (t-1.96*s>=.7 and y+c<.7) or (t+1.96*s<.7 and y-c>=.7))))
    write(OUT/'margins.csv',margins)
    print('Disagreements beyond both margins',
          [r['substitution'] for r in margins if r['discordance_margins']])
    scales = []
    source = read(M/'rho_colonies.csv')
    t = {r['substitution']:float(r['T']) for r in rows}
    for omit in [False,True]:
        for f in (min,median,max):
            wt = {r['table']:f(float(s['signal']) for s in source
                  if s['substitution']=='WT' and s['table']==r['table']) for r in source}
            group = defaultdict(list)
            for r in read(OUT/'normalization.csv'):
                k = r['substitution']
                if omit and k in ('I75T','N111I'):
                    continue
                group[k].append(float(r['median'])/wt[r['table']])
            scales.append(dict(reference=f.__name__,without_growth_low=int(omit),n=len(group),
                T_high_signal_low=sum(t[k]>=.7>median(v) for k,v in group.items()),
                T_low_signal_high=sum(t[k]<.7<=median(v) for k,v in group.items())))
    write(OUT/'scale.csv',scales)
    write(OUT/'refitting.csv',refit(direct))


if __name__ == '__main__':
    main()
