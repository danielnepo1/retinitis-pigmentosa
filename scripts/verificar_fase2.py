"""Verificações determinísticas dos dados publicados. Python padrão, sem baixar fontes."""
from collections import defaultdict, Counter
from math import comb, isclose
import re
from ampliar import BASE, DEST, rows, ler
from rede import CROSS, tables
from painel import html
from triagem import triagem

EX=BASE/'expressao-genica'


def distinct(table,key):
    ids={r[key] for r in table}
    assert len(ids)==len(table) and all(ids),key
    return ids


def hyper(n,k,m,x):
    # Checagem independente da implementação com SciPy.
    if x==0:return 1.
    return sum(comb(k,i)*comb(n-k,m-i) for i in range(x,min(k,m)+1))/comb(n,m)


def check_pathways(causal):
    tests=defaultdict(list)
    for r in rows(CROSS/'vias.csv'):
        n,k,m,x=map(int,[r['universo'],r['tamanho'],r['n_rp'],r['intersecao']])
        assert 10<=k<=500 and len(set(r['genes'].split()))==x and set(r['genes'].split())<=causal
        assert isclose(float(r['esperado']),m*k/n)
        p=hyper(n,k,m,x)
        assert isclose(float(r['p']),p,rel_tol=1e-9)
        tests[r['fonte']].append((p,float(r['q_bh'])))
    assert sorted(len(v) for v in tests.values())==[1406,1431]
    assert sorted(sum(q<.05 for _,q in v) for v in tests.values())==[12,15]
    for values in tests.values():
        prev=1.
        for rank,(p,q) in reversed(list(enumerate(sorted(values),1))):
            prev=min(prev,p*len(values)/rank)
            assert isclose(prev,q,rel_tol=1e-9)
    targets=rows(BASE/'outras-doencas/alvos.csv')
    assert len(targets)==3000
    results=rows(CROSS/'sobreposicao.csv')
    assert len(results)==22
    for row in results:
        limit=int(row['limite'])
        def group(mondo):
            return {t['ensembl']:t['gene'] for t in targets if t['id']==mondo and int(t['posicao'])<=limit}
        a,b=group('MONDO_0019200'),group(row['id'])
        shared=a.keys()&b.keys()
        assert len(a)==len(b)==limit
        assert len(shared)==int(row['comuns'])
        assert round(len(shared)/len(a.keys()|b.keys()),5)==float(row['jaccard'])
        assert set(row['genes'].split())=={a[g] for g in shared}


def check_rna(genes):
    groups=rows(EX/'grupos.csv')
    assert sum(int(r['celulas_brutas']) for r in groups if r['regiao']=='Conjunto')==105073
    meta=rows(EX/'matrizes.csv')+rows(EX/'geo.csv')+rows(EX/'rdh12_fontes.csv')
    assert len(meta)==13 and all(re.fullmatch(r'[a-f0-9]{64}',r['sha256']) for r in meta)
    assert len({r['geo'] for r in meta})==7
    exp=rows(EX/'expressao.csv')
    assert len(exp)==len({tuple(x[k] for k in ('geo','regiao','celula','gene')) for x in exp})==5837
    for x in exp:
        assert x['gene'] in genes and int(x['doadores'])>=max(2,int(x['doadores_com_sinal']))
        assert 0<=float(x['p25'])<=float(x['mediana_cpm'])<=float(x['p75'])
        assert 0<=float(x['mediana_pct_detectado'])<=100
    assert len(rows(EX/'modelos.csv'))==1985
    table=rows(CROSS/'triagem.csv')
    assert len(table)==183 and table==[{k:str(v) for k,v in r.items()} for r in triagem()]
    def passed(k):return {r['gene'] for r in table if r[k]=='1'}
    assert passed('quatro')==set('AGBL5 CLRN1 CLU HIF1A HKDC1 STAT3'.split())
    assert passed('oito')=={'CLRN1','STAT3'} and passed('oito_cpm5')=={'STAT3'}
    marker=rows(EX/'sensibilidade_clrn1.csv')
    assert Counter(r['marcador'] for r in marker if float(r['delta_log2_relativo'])>0)=={'GLUL':7,'RLBP1':5}
    ext={r['gene']:r for r in rows(EX/'rdh12.csv')}
    assert len(ext)==175 and float(ext['CLRN1']['delta_ad'])<0
    assert float(ext['STAT3']['delta_a1'])>0>float(ext['STAT3']['delta_a2'])


def links(active,ncts):
    for file in [*BASE.rglob('*.md'),BASE/'relatorios/cruzamentos.html']:
        s=file.read_text()
        assert set(re.findall(r'pubmed\.ncbi\.nlm\.nih\.gov/(\d+)',s))<=active,file
        assert set(re.findall(r'clinicaltrials\.gov/study/(NCT\d+)',s))<=ncts,file
        for link in re.findall(r'\]\(([^)]+)\)',s):
            if '://' in link:continue
            path,_,frag=link.partition('#')
            target=(file.parent/path).resolve() if path else file
            assert target.is_relative_to(BASE) and target.exists(),(file,link)
            if frag:
                heads=re.findall(r'^#+ (.+)$',target.read_text(),flags=re.M)
                assert frag in {h.lower().replace(' ','-') for h in heads},(file,link)


def main():
    base=ler('publicacoes')
    addon=rows(DEST/'indice.csv')
    old=distinct(base,'pmid')
    ids=old|distinct(addon,'pmid')
    assert len(ids)==26169 and len(addon)==8635
    assert all((r['base_original']=='sim')==(r['pmid'] in old) and r['titulo'] and r['ano'] for r in addon)
    retr={r['pmid'] for r in base+addon if r['retratado']=='sim'}
    assert len(retr)==20
    active=ids-retr
    trials=rows(BASE/'outras-doencas/ensaios.csv')
    ncts=distinct(trials,'nct')|distinct(ler('estudos'),'nct')
    assert len(trials)==36 and len(ncts)==341
    catalog=rows(BASE/'mecanismos/genes.csv')
    genes=distinct(catalog,'gene')
    assert len(genes)==184 and len(distinct(catalog,'hgnc'))==184
    check_pathways({r['gene'] for r in catalog if r['relacao'].startswith('Disease-causing')})
    check_rna(genes)
    matches=rows(DEST/'mencoes.csv')
    assert len(matches)==len({(r['pmid'],r['gene']) for r in matches})==10770
    index=defaultdict(set)
    for x in matches:
        assert x['pmid'] in active and x['gene'] in genes
        index[x['gene']].add(x['pmid'])
    for x in rows(CROSS/'pares.csv'):
        both=index[x['gene_a']]&index[x['gene_b']]
        assert len(both)==int(x['ambos']) and set(x['pmids'].split())==both
    h,s,p,c=tables()
    assert list(map(len,[h,s,p,c]))==[10,27,18,11]
    labels=distinct(h,'id')
    assert all(r['refutacao'] and r['novidade'] and r['limite'] and r['grau'] in 'BCD' for r in h)
    for row in h+s+p+c:
        assert row['pmid'] or row['nct']
        assert set(row['pmid'].split())<=active and set(row['nct'].split())<=ncts
        assert set(row.get('genes','').split())<=genes
        assert set(row.get('hipoteses','').split())<=labels
    chem=rows(BASE/'substancias/identificadores.csv')
    assert len(distinct(chem,'inchikey'))==19 and sum(bool(x['chembl']) for x in chem)==18
    assert {r['consulta'] for r in s if r['consulta']}==distinct(chem,'consulta')
    nodes=distinct(rows(CROSS/'nos.csv'),'id')
    edges=rows(CROSS/'arestas.csv')
    assert len(nodes)==253 and len(edges)==len({tuple(r.values()) for r in edges})==393
    assert nodes=={r[k] for r in edges for k in ('origem','destino')}
    links(active,ncts)
    assert (BASE/'Painel.html').read_text()==html()
    assert (BASE/'relatorios/Cruzamentos.pdf').read_bytes().startswith(b'%PDF')
    print('OK · 26.169 PMIDs, 341 NCTs, 184 genes, 2.837 testes, controle externo, rede, painel e links.')


if __name__=='__main__':
    main()
