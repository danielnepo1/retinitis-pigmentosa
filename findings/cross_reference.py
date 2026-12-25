"""RP and trafficking rhodopsin. Descriptive post-hoc decomposition, no training."""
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
    for r in read(BASE/'mathematical-patterns/dna/pairs.csv'):
        if r['gene']!='RHO' or r['dashboard']!='primary':continue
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
        rows.append(dict(group=source,id=idx,position=p,substitution=change,other=len(others),
            trafficking=round(observed_value,8),background=round(mean(others),8),
            deviation=round(observed_value-mean(others),8)))
    write(D/'rho_pairs.csv',rows)
    out=[]
    for unit in ('allele','position','posicao_exclusiva','posicao_fora_45a55'):
        for source in ('rp','ref'):
            by=defaultdict(list)
            opposite={r['position'] for r in rows if r['group']!=source}
            for r in rows:
                p=r['position']
                if r['group']!=source:continue
                if unit=='posicao_exclusiva' and p in opposite:continue
                if unit=='posicao_fora_45a55' and .45<=(p-.5)/348<.55:continue
                by[r['id'] if unit=='allele' else p].append(r)
            def average(k):
                return round(mean(mean(x[k] for x in rr) for rr in by.values()),6)
            out.append(dict(unit=unit,group=source,n=len(by),
                trafficking=average('trafficking'),background=average('background'),deviation=average('deviation')))
    write(D/'rho_summary.csv',out)

if __name__=='__main__':cross()
