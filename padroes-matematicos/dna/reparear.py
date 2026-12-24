"""Varia somente a escolha dos pares. Usa o cache local e não consulta APIs."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'atlas-mutacional'))
import pares as p

N = 500
METRICS = ('grantham','carga','hidro','cisteina')


def pools():
    if not (p.C/'aaindex2').is_file():
        raise FileNotFoundError("Cache do AAindex ausente. Execute antes a etapa do atlas.")
    ms = p.transcripts()
    gran = p.chemical()
    p.annotate(ms)
    p.usage(ms)
    records = p.read(p.D/'variantes.csv')
    excluded = {'-'.join(r[k] for k in ('chr','pos_vcf','ref','alt')) for r in records
                if r['classe'] in p.PLP or r['scv_rp']}
    cases = defaultdict(list)
    for r in records:
        if r['rp']=='estrita' and r['efeito']=='missense':
            g = r['gene']
            cases[g].append(p.classify(ms[g],int(r['pos_vcf']),r['ref'],r['alt'],r['id'],gran))
    out = {}
    for row in p.read(p.D/'gnomad.csv'):
        if int(row['pares_principal'])==0:
            continue
        g = row['gene']
        m = ms[g]
        data = (p.GN/(g+'.json')).read_bytes()
        assert hashlib.sha256(data).hexdigest()==row['sha256'], g
        ctrl = []
        for item in json.loads(data)['data']['gene']['variants']:
            e = item['exome']
            v = item['variant_id']
            if not e or e['filters'] or not e['an'] or not e['ac'] or v in excluded:
                continue
            if e['an']<100000 or e['ac']/e['an']>=.0001 or len(v.split('-'))!=4:
                continue
            chrom,pos,ref,alt = v.split('-')
            if len(ref)==len(alt)==1 and chrom==m['chrom']:
                rec = p.classify(m,int(pos),ref,alt,v,gran)
                if rec:
                    ctrl.append(rec)
        assert len(cases[g])==int(row['casos']) and len(ctrl)==int(row['raras']), g
        out[g] = (m,cases[g],ctrl)
    return out


def gap(vec):
    return np.log1p(np.diff(np.sort(vec))).mean()


def run(data):
    values = defaultdict(list)
    originals = defaultdict(list)
    for row in p.read(HERE/'pares.csv'):
        if row['painel']=='principal':
            originals[row['gene']].append((row['rp_id'],row['ref_id']))
    assert set(data)==set(originals)
    for i in range(N+1):
        groups = defaultdict(list)
        # A chave de p.matching só muda para 3, 5, 7 e aa.
        # Os demais rótulos usam os estratos principais e alteram a semente.
        label = 'principal' if i==0 else f'principal-repareamento-{i}'
        for g,(m,cases,ctrl) in data.items():
            rows = list(p.matching(g,m,cases,ctrl,label))
            assert len(rows)==len(originals[g])==len({r['ref_id'] for r in rows})
            if i==0:
                assert [(r['rp_id'],r['ref_id']) for r in rows]==originals[g],g
            groups['todos'].extend(rows)
            groups[rows[0]['grupo']].extend(rows)
            if len(rows)>=10:
                a,b = ([r[side+'_pos'] for r in rows] for side in ('rp','ref'))
                values[('lacunas',g,len(rows))].append(gap(a)-gap(b))
        for group,rows in groups.items():
            for k in METRICS:
                delta = sum(r['rp_'+k]-r['ref_'+k] for r in rows)/len(rows)
                values[(k,group,len(rows))].append(delta)
    assert len(values)==20
    for (metric,group,n),x in sorted(values.items()):
        primary = x[0]
        trials = np.array(x[1:])
        trials[np.abs(trials)<1e-12] = 0
        assert len(trials)==N
        q = np.quantile(trials,[.025,.50,.975]).round(6)
        yield dict(metrica=metric,grupo=group,pares=n,original=round(primary,6),
                   repeticoes=N,p025=q[0],mediana=q[1],p975=q[2],
                   negativos=int((trials<0).sum()),zeros=int((trials==0).sum()),
                   positivos=int((trials>0).sum()))


if __name__=='__main__':
    results = list(run(pools()))
    expected = {(r['metrica'],r['grupo']):float(r['delta'])
                for r in p.read(HERE/'testes.csv') if r['painel']=='principal'}
    expected.update({('lacunas',r['gene']):float(r['estatistica'])
                     for r in p.read(HERE/'espaco.csv') if r['teste']=='lacunas'})
    for r in results:
        assert expected[(r['metrica'],r['grupo'])]==r['original'], r
    p.write(HERE/'repareamento.csv',results)
