"""Diagnósticos pós-resultado. Não substituem o protocolo principal."""
from collections import defaultdict
from statistics import median

import numpy as np
from scripts.fase4.rho_retreino import draw_indices
from scripts.fase4.rho_validar import by_position
from scripts.fase5_ext.rho import M, OUT, designs, predict_grouped, read, reference, write


def refit(data):
    y = np.array([float(r['resposta']) for r in data])
    p = np.array([int(r['posicao']) for r in data])
    x = designs([r['troca'] for r in data],reference()[1])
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
    return [dict(base=a,ampliado=b,n=2000,semente=5106,p025=q[0,i],mediana=q[1,i],
                 p975=q[2,i]) for i,(a,b) in enumerate([('B','M3'),('M0','T')])]


def main():
    rows = read(OUT/'pares.csv')
    direct = [r for r in rows if r['painel']=='dirigido']
    margins = []
    for r in direct:
        t,s,y,c = map(float,[r['T'],r['EP_T'],r['resposta'],r['semi_IC95']])
        margins.append(dict(troca=r['troca'],t_menos=t-1.96*s,t_mais=t+1.96*s,
            sinal_menos=y-c,sinal_mais=y+c,discordancia_margens=int(
                (t-1.96*s>=.7 and y+c<.7) or (t+1.96*s<.7 and y-c>=.7))))
    write(OUT/'margens.csv',margins)
    print('Discordâncias além de ambas as margens',
          [r['troca'] for r in margins if r['discordancia_margens']])
    scales = []
    source = read(M/'rho_colonias.csv')
    t = {r['troca']:float(r['T']) for r in rows}
    for omit in [False,True]:
        for f in (min,median,max):
            wt = {r['tabela']:f(float(s['sinal']) for s in source
                  if s['troca']=='WT' and s['tabela']==r['tabela']) for r in source}
            group = defaultdict(list)
            for r in read(OUT/'normalizacao.csv'):
                k = r['troca']
                if omit and k in ('I75T','N111I'):
                    continue
                group[k].append(float(r['mediana'])/wt[r['tabela']])
            scales.append(dict(referencia=f.__name__,sem_crescimento_baixo=int(omit),n=len(group),
                T_alto_sinal_baixo=sum(t[k]>=.7>median(v) for k,v in group.items()),
                T_baixo_sinal_alto=sum(t[k]<.7<=median(v) for k,v in group.items())))
    write(OUT/'escala.csv',scales)
    write(OUT/'retreino.csv',refit(direct))


if __name__ == '__main__':
    main()
