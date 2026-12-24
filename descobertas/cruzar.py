"""RP e tráfego da rodopsina. Decomposição descritiva pós-hoc, sem treino."""
import csv
from pathlib import Path
from collections import defaultdict
from statistics import mean
import hashlib

D=Path(__file__).resolve().parent
BASE=D.parent

def read(f):
    with f.open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))

def write(f, rows):
    with f.open('w', newline='',encoding='utf8') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def cross():
    data=BASE.parent/'rhocache'/'supplementary-table-1.csv'
    assert hashlib.sha256(data.read_bytes()).hexdigest()=='36f6ea2982859321057e3d595cb6eb86a6e23d3d33dad318b8ab4f715fff9be9'
    scores=defaultdict(dict)
    for r in read(data):
        if r['consequence']=='missense':
            scores[int(r['protein'][1:-1])][r['protein']]=float(r['composite_score'])
    observed=defaultdict(set)
    events=[]
    for r in read(BASE/'padroes-matematicos/dna/pares.csv'):
        if r['gene']!='RHO' or r['painel']!='principal':continue
        for source in ('rp','ref'):
            p=int(r[source+'_pos'])
            a,b=r[source+'_aa']
            change=a+str(p)+b
            observed[p].add(change)
            events.append((source,r[source+'_id'],p,change))
    rows=[]
    for source,idx,p,change in events:
        observed_value=scores[p][change]
        others=[value for key,value in scores[p].items() if key not in observed[p]]
        assert len(others)==19-len(observed[p])>0
        rows.append(dict(grupo=source,id=idx,posicao=p,troca=change,outras=len(others),
            trafego=round(observed_value,8),fundo=round(mean(others),8),
            desvio=round(observed_value-mean(others),8)))
    write(D/'rho_pares.csv',rows)
    out=[]
    for unit in ('alelo','posicao','posicao_exclusiva','posicao_fora_45a55'):
        for source in ('rp','ref'):
            by=defaultdict(list)
            opposite={r['posicao'] for r in rows if r['grupo']!=source}
            for r in rows:
                p=r['posicao']
                if r['grupo']!=source:continue
                if unit=='posicao_exclusiva' and p in opposite:continue
                if unit=='posicao_fora_45a55' and .45<=(p-.5)/348<.55:continue
                by[r['id'] if unit=='alelo' else p].append(r)
            def average(k):
                return round(mean(mean(x[k] for x in rr) for rr in by.values()),6)
            out.append(dict(unidade=unit,grupo=source,n=len(by),
                trafego=average('trafego'),fundo=average('fundo'),desvio=average('desvio')))
    write(D/'rho_resumo.csv',out)

if __name__=='__main__':cross()
