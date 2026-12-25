"""Scott em levedura × Manian em HEK293T. Ensaio distinto de Light de Chen."""
import argparse
import hashlib
import re
import subprocess
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import median
from urllib.request import urlopen
from xml.etree import ElementTree as ET

import numpy as np
from scipy.stats import spearmanr
from scripts.fase4.rho_dados import read, write, old, variant
from scripts.fase4.rho_validar import predict_grouped, evaluate, contrast

ROOT = Path(__file__).resolve().parents[2]
M = ROOT / 'manifests/fase5_ext'
OUT = ROOT / 'resultados/fase5_ext/rho'
CACHE = ROOT.parent / 'scratch/rho'
F4 = ROOT / 'resultados/fase4/rho/matriz.csv'
F5 = ROOT / 'resultados/fase5/rho/pares.csv'
TABLE = 'https://ndownloader.figshare.com/files/13722851'
THESIS = 'https://utoronto.scholaris.ca/server/api/core/bitstreams/7d6f90ab-5fcf-4737-a3e1-9011ed5492b8/content'


def source(path, url, digest, fetch=True):
    if not path.exists() and not fetch:
        raise FileNotFoundError(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=60) as response:
            body = response.read(15000000)
        if hashlib.sha256(body).hexdigest() != digest:
            raise ValueError(f'Arquivo diferente da versão registrada em {url}')
        path.write_bytes(body)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def figshare(book):
    # G é normalizada por experimento, não pela razão de médias E e F.
    with zipfile.ZipFile(book) as xls:
        texts = [''.join(i.itertext()) for i in ET.fromstring(xls.read('xl/sharedStrings.xml'))]
        sheet = ET.fromstring(xls.read('xl/worksheets/sheet1.xml'))
    data = {}
    for row in sheet.findall('.//{*}row'):
        cols = {}
        for cell in row.findall('{*}c'):
            v = cell.find('{*}v')
            if v is not None:
                cols[cell.get('r')[0]] = texts[int(v.text)] if cell.get('t') == 's' else v.text
        data[int(row.get('r'))] = cols
    assert 'Normalized Yeast Light' in data[2]['G'] and 'Dark' in data[2]['E']
    assert data[3]['C'] == 'WT' and data[3]['G'] == '1' and data[4]['G'] == '0'
    assert [data[i]['D'] for i in [16,38]] == ['V81Δ','Q344-']
    assert set(i for i, r in data.items() if 'G' in r and i > 4) == set(range(5,41))
    for i in range(5,41):
        row = data[i]
        if i in (16,38):
            continue
        k = row['D']
        assert int(k[1:-1]) == int(row['C'])
        yield dict(troca=k, linha=i, escuro_UA=float(row['E']), luz_UA=float(row['F']),
                   resposta=float(row['G']), semi_IC95=float(row['H']))


def extract(fetch=True):
    book = source(CACHE/'scott.xlsx', TABLE,
                  '2d727e906a8174819e1b6fa75fbf35c7a7e2e4f96722ad416922b5dd25aa3f77',fetch)
    thesis = source(CACHE/'sco_thesis', THESIS,
                    'a8fdfd1c6102ca8f40a518c3725a4b6ab349d07111eb81e9ae6f1f053a274cc3',fetch)
    lines = subprocess.check_output(['pdftotext','-f','98','-l','99','-layout',str(thesis),'-'],
                                    text=True).splitlines()
    # S2.2 quebra três nomes e seus valores em linhas consecutivas.
    turn = next(j for j,line in enumerate(lines) if 'V137M' in line)
    text = '\n'.join(line[:80] if i < turn else line[:58] for i,line in enumerate(lines))
    rows = list(figshare(book))
    for row in rows:
        match = re.findall(r'\b'+row['troca']+r'\b[^0-9]{1,95}(\d\.\d\d)\s+(\d\.\d\d)',text)
        if len(match) != 1 or tuple(map(float, match[0])) != (row['resposta'],row['semi_IC95']):
            raise ValueError((row['troca'], match))
    write(M/'rho_s2.csv', rows)
    ref = read(ROOT/'padroes-matematicos/proteinas/fontes.tsv')[0]
    manian = source(ROOT.parent/'rhocache'/ref['arquivo'],ref['url'],ref['sha256'],fetch)
    wanted = {r['troca'] for r in rows + read(M/'rho_colonias.csv')}
    write(M/'rho_manian.csv', (
        dict(troca=r['protein'], T=float(r['composite_score']), EP=float(r['composite_SE']),
             delta_YC001='' if r['YC-001 minus Vehicle'] in ('NA','') else float(r['YC-001 minus Vehicle']))
        for r in read(manian) if r['protein'] in wanted and r['consequence']=='missense'))
    print('Scott S2 conferida com S2.2 e Manian verificado por SHA-256.')


def colonies(rows):
    by_table = defaultdict(lambda: defaultdict(list))
    seen = set()
    for r in rows:
        key = r['tabela'], r['colonia']
        if key in seen or not np.isfinite(float(r['sinal'])):
            raise ValueError(key)
        seen.add(key)
        if r['observacao'] != 'mistura':
            by_table[r['tabela']][r['troca']].append(float(r['sinal']))
    groups = defaultdict(list)
    for table, readings in by_table.items():
        if not {'WT','VETOR'} <= readings.keys():
            raise ValueError('Controles ausentes')
        wt, blank = median(readings.pop('WT')), median(readings.pop('VETOR'))
        if wt <= blank:
            raise ValueError('Controles inválidos')
        for k, values in readings.items():
            signal = median(values)
            groups[k].append((table,len(values),wt,blank,signal,signal/wt,(signal-blank)/(wt-blank)))
    return groups


def reference():
    ref = read(F4)
    residues = {int(r['posicao']):r['troca'][0] for r in ref}
    seq = ''.join(residues[i] for i in range(1,349))
    valid = {f'{a}{i}{b}' for i,a in enumerate(seq,1) for b in old.AA if a != b}
    assert len(ref) == len(valid) == 6612
    assert {r['troca'] for r in ref} == valid
    return seq, {r['troca']:r for r in ref}


def designs(keys, ref):
    regions = sorted({r['regiao'] for r in ref.values()})
    wt = np.array([[int(k[0]==a) for a in old.AA] for k in keys])
    other = np.array([[int(ref[k]['regiao']==r) for r in regions]+[int(k[1:-1])/348]+
                      [int(k[-1]==a) for a in old.AA]+[float(ref[k][x]) for x in
                      ['grantham','hidro_abs','carga_abs']] for k in keys])
    base = np.c_[wt,other]
    t = np.array([[float(ref[k]['Manian_T'])] for k in keys])
    return dict(M0=np.empty((len(keys),0)),T=t,B=base,M3=np.c_[base,t])


def model(panels, ref):
    metrics, gains, preds = [], [], []
    for name, data in panels.items():
        direct = panels['dirigido']
        for mode in ['posição','segmento','transferência']:
            external = mode == 'transferência'
            if external and name == 'dirigido':
                continue
            skip = {r['posicao'] for r in direct} if external else set()
            test = [r for r in data if r['posicao'] not in skip]
            full = direct+test if external else test
            pos = np.array([r['posicao'] for r in test])
            group = np.array([r['segmento'] for r in test]) if mode == 'segmento' else pos
            if len(np.unique(pos)) < 20 or len(np.unique(group)) < 2:
                print('Sem cobertura',name,mode,len(np.unique(pos)))
                continue
            y = np.array([r['resposta'] for r in full])
            target = y[-len(test):]
            meta = dict(painel=name,particao=mode,n=len(test),posicoes=len(set(pos)),
                        dobras=1 if external else len(set(group)))
            losses = {}
            for which,x in designs([r['troca'] for r in full],ref).items():
                if external:
                    train = np.arange(len(y)) < len(direct)
                    assert not set(pos) & skip
                    hat = old.predict(x,y,train,~train) if x.shape[1] else np.full(len(test),y[train].mean())
                else:
                    hat = predict_grouped(x,y,group)
                stats, losses[which] = evaluate(target,hat,pos)
                metrics.append(dict(**meta,modelo=which,**stats))
                preds.extend(dict(painel=name,particao=mode,modelo=which,troca=r['troca'],
                                  posicao=r['posicao'],segmento=r['segmento'],observado=r['resposta'],
                                  previsto=h) for r,h in zip(test,hat,strict=True))
            for first,second in [('B','M3'),('M0','M3'),('M0','T'),('T','M3')]:
                gains.append(dict(**meta,base=first,ampliado=second,**contrast(losses[first],losses[second])))
    for name,results in [('desempenho',metrics),('ganhos',gains),('predicoes',preds)]:
        write(OUT/(name+'.csv'),results)


def run():
    seq, ref = reference()
    manian = {r['troca']:r for r in read(M/'rho_manian.csv')}
    ret = {r['troca']:r for r in read(F5)}
    directed = read(M/'rho_s2.csv')
    assert len({r['troca'] for r in directed}) == len(directed) == 34
    col = colonies(read(M/'rho_colonias.csv'))
    write(OUT/'normalizacao.csv',(
        dict(troca=k,tabela=t,n=n,WT=wt,vetor=b,mediana=s,razao=q,razao_corrigida=v)
        for k,lines in col.items() for t,n,wt,b,s,q,v in lines))
    panels, summaries = {}, []
    for name,index in [('dirigido',None),('colônias',5),('colônias sem fundo',6)]:
        raw = directed if index is None else [
            dict(troca=k,resposta=median(i[index] for i in items)) for k,items in col.items()]
        rows = []
        for r in raw:
            k = variant(r['troca'],seq)
            m, ext = manian[k], ret.get(k,{})
            t, y = float(m['T']),float(r['resposta'])
            assert np.isfinite(t+y) and abs(t-float(ref[k]['Manian_T'])) < 1e-8
            ci = float(r['semi_IC95']) if index is None else None
            dark, light = r.get('escuro_UA',''), r.get('luz_UA','')
            rows.append(dict(painel=name,troca=k,posicao=int(k[1:-1]),segmento=int(ref[k]['segmento']),
                T=t,EP_T=m['EP'],resposta=y,semi_IC95=ci,escuro_UA=dark,luz_UA=light,
                diferenca_UA=float(light)-float(dark) if light else '',
                T_ge070=int(t>=.70),sinal_ge070=int(y>=.70),
                intervalo_cruza070=int(y-ci<=.70<=y+ci) if ci is not None else '',
                delta_YC001=m['delta_YC001'],Roushar_log2_ret_apo=ext.get('Roushar',''),
                McKee_log2_ret_apo=ext.get('McKee','')))
        rows.sort(key=lambda r:(r['posicao'],r['troca']))
        panels[name] = rows
        summaries.append(dict(painel=name,n=len(rows),posicoes=len({r['posicao'] for r in rows}),
            spearman=spearmanr([r['T'] for r in rows],[r['resposta'] for r in rows]).statistic,
            **{f'T{i}_sinal{j}':sum(r['T_ge070']==i and r['sinal_ge070']==j for r in rows)
               for i in (0,1) for j in (0,1)}))
    write(OUT/'pares.csv',[r for rows in panels.values() for r in rows])
    write(OUT/'concordancia.csv',summaries)
    model(panels, ref)
    for row in summaries:
        print(row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--obter', action='store_true',help='Verificar fontes e reextrair entradas')
    parser.add_argument('--cache',action='store_true',help='Reextrair sem acesso à rede')
    args = parser.parse_args()
    if args.obter or args.cache:
        extract(fetch=args.obter and not args.cache)
    run()
