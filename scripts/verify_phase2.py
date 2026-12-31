"""Verify published Phase 2 data offline with the Python standard library."""
from collections import defaultdict, Counter
from math import comb, isclose
from zipfile import ZipFile
import json
import re
from expand import BASE, DEST, rows, ler
from network import CROSS, tables
from dashboard import html
from screening import screening

EX=BASE/'gene-expression'


def distinct(table,key):
    ids={r[key] for r in table}
    assert len(ids)==len(table) and all(ids),key
    return ids


def hyper(n,k,m,x):
    # Independent verification of implementation with SciPy.
    if x==0:return 1.
    return sum(comb(k,i)*comb(n-k,m-i) for i in range(x,min(k,m)+1))/comb(n,m)


def check_pathways(causal):
    tests=defaultdict(list)
    for r in rows(CROSS/'pathways.csv'):
        n,k,m,x=map(int,[r['universe'],r['size'],r['n_rp'],r['intersection']])
        assert 10<=k<=500 and len(set(r['genes'].split()))==x and set(r['genes'].split())<=causal
        assert isclose(float(r['expected']),m*k/n)
        p=hyper(n,k,m,x)
        assert isclose(float(r['p']),p,rel_tol=1e-9)
        tests[r['source']].append((p,float(r['q_bh'])))
    assert sorted(len(v) for v in tests.values())==[1406,1431]
    assert sorted(sum(q<.05 for _,q in v) for v in tests.values())==[12,15]
    for values in tests.values():
        prev=1.
        for rank,(p,q) in reversed(list(enumerate(sorted(values),1))):
            prev=min(prev,p*len(values)/rank)
            assert isclose(prev,q,rel_tol=1e-9)
    targets=rows(BASE/'other-diseases/targets.csv')
    assert len(targets)==3000
    results=rows(CROSS/'overlap.csv')
    assert len(results)==22
    for row in results:
        limit=int(row['limit'])
        def group(mondo):
            return {t['ensembl']:t['gene'] for t in targets if t['id']==mondo and int(t['position'])<=limit}
        a,b=group('MONDO_0019200'),group(row['id'])
        shared=a.keys()&b.keys()
        assert len(a)==len(b)==limit
        assert len(shared)==int(row['common'])
        assert round(len(shared)/len(a.keys()|b.keys()),5)==float(row['jaccard'])
        assert set(row['genes'].split())=={a[g] for g in shared}


def check_rna(genes):
    groups=rows(EX/'groups.csv')
    assert sum(int(r['cells_raw']) for r in groups if r['region']=='Combined')==105073
    meta=rows(EX/'matrices.csv')+rows(EX/'geo.csv')+rows(EX/'rdh12_sources.csv')
    assert len(meta)==13 and all(re.fullmatch(r'[a-f0-9]{64}',r['sha256']) for r in meta)
    assert len({r['geo'] for r in meta})==7
    exp=rows(EX/'expression.csv')
    assert len(exp)==len({tuple(x[k] for k in ('geo','region','cell','gene')) for x in exp})==5837
    for x in exp:
        assert x['gene'] in genes and int(x['donors'])>=max(2,int(x['donors_with_signal']))
        assert 0<=float(x['p25'])<=float(x['median_cpm'])<=float(x['p75'])
        assert 0<=float(x['median_pct_detected'])<=100
    assert len(rows(EX/'models.csv'))==1985
    table=rows(CROSS/'screening.csv')
    assert len(table)==183 and table==[{k:str(v) for k,v in r.items()} for r in screening()]
    def passed(k):return {r['gene'] for r in table if r[k]=='1'}
    assert passed('four')==set('AGBL5 CLRN1 CLU HIF1A HKDC1 STAT3'.split())
    assert passed('eight')=={'CLRN1','STAT3'} and passed('eight_cpm5')=={'STAT3'}
    marker=rows(EX/'sensitivity_clrn1.csv')
    assert Counter(r['marker'] for r in marker if float(r['delta_log2_relative'])>0)=={'GLUL':7,'RLBP1':5}
    ext={r['gene']:r for r in rows(EX/'rdh12.csv')}
    assert len(ext)==175 and float(ext['CLRN1']['delta_ad'])<0
    assert float(ext['STAT3']['delta_a1'])>0>float(ext['STAT3']['delta_a2'])


def links(active, ncts, retracted):
    # Later studies cite work outside the frozen Phase 2 publication index.
    # Their registries apply only within their own documentation directories.
    origins = BASE / 'docs/origins'
    continuation = BASE / 'docs/phase5/continuation'
    registered = rows(BASE / 'manifests/origins/sources.csv')
    origins_pmids = distinct(registered, 'pmid')
    assert all(r['url'] == f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/" for r in registered)
    continuation_pmids = {
        match[1] for r in rows(continuation / 'SOURCES.csv')
        if (match := re.fullmatch(r'PMID(\d+)', r['id']))
    }
    # The ERG note has no separate manifest. Verify the original citations
    # against the archived edition and require all three in the English note.
    erg = BASE / 'docs/matrix/ERG.md'
    pubmed = re.compile(r'pubmed\.ncbi\.nlm\.nih\.gov/(\d+)')
    with ZipFile(BASE / 'archive/pt-9dd0de9.zip') as archive:
        erg_pmids = set(pubmed.findall(archive.read('docs/matrix/ERG.md').decode('utf-8')))
    assert len(erg_pmids) == 3 and len(erg_pmids - active) == 2
    assert erg_pmids <= set(pubmed.findall(erg.read_text()))
    # Later documentation cites PubMed IDs outside the frozen Phase 2 index.
    # Register them per directory, as already done for Origins and the Phase 5
    # continuation: from the later source manifests, plus the citations that
    # those manifests do not list. Each added ID was checked against PubMed.
    # Any other unknown ID still fails.
    consultation = BASE / 'docs/consultation'
    discovery = BASE / 'docs/discovery'
    consultation_pmids = {'25741868'}  # ACMG/AMP variant interpretation, cited by the guides.
    discovery_pmids = {r['pmid'] for r in json.loads((BASE / 'manifests/discovery/cycle3/papers.json').read_text())['records']}
    discovery_pmids |= {r['pmid'] for r in json.loads((BASE / 'manifests/discovery/observatory/sources.json').read_text())['papers']}
    cohorts = json.loads((BASE / 'manifests/discovery/cycle3/cohorts.json').read_text())
    pending = [cohorts]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            discovery_pmids |= set(item.get('pmids', []))
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
    # Cited in discovery documents but absent from those manifests:
    # Gngt1/Gngt2 gamma subunits, SoupX ambient RNA, Pde6h, cone CNG channel, Muller promoters.
    discovery_pmids |= {'35939447', '33367645', '25739440', '18665891', '18437242'}
    for file in [*BASE.rglob('*.md'),BASE/'reports/cross-study-analysis.html']:
        s=file.read_text()
        extra = set()
        if file.is_relative_to(origins):
            extra = origins_pmids
        elif file.is_relative_to(continuation):
            extra = continuation_pmids
        elif file == erg:
            extra = erg_pmids
        elif file.is_relative_to(consultation):
            extra = consultation_pmids
        elif file.is_relative_to(discovery):
            extra = discovery_pmids
        invalid = set(pubmed.findall(s)) - (active | (extra - retracted))
        assert not invalid, (file, invalid)
        assert set(re.findall(r'clinicaltrials\.gov/study/(NCT\d+)',s))<=ncts,file
        for link in re.findall(r'\]\(([^)]+)\)',s):
            if '://' in link:continue
            path,_,frag=link.partition('#')
            target=(file.parent/path).resolve() if path else file
            assert target.is_relative_to(BASE) and target.exists(),(file,link)
            if frag:
                text=target.read_text()
                if line := re.fullmatch(r'L(\d+)(?:-L(\d+))?', frag):
                    # A GitHub line anchor must name existing lines of the target.
                    start, end = int(line[1]), int(line[2] or line[1])
                    assert 1 <= start <= end <= len(text.splitlines()), (file, link)
                    continue
                heads=re.findall(r'^#+ (.+)$',text,flags=re.M)
                anchors=set(re.findall(r'<a\s+(?:id|name)="([^"]+)"',text))
                assert frag in {h.lower().replace(' ','-') for h in heads} | anchors,(file,link)


def main():
    base=ler('publications')
    addon=rows(DEST/'index.csv')
    old=distinct(base,'pmid')
    ids=old|distinct(addon,'pmid')
    assert len(ids)==26169 and len(addon)==8635
    assert all(r['retracted'] in {'yes', 'no'} for r in base + addon)
    assert all(r['base_original'] in {'yes', 'no'} for r in addon)
    assert all((r['base_original']=='yes')==(r['pmid'] in old) and r['title'] and r['year'] for r in addon)
    retr={r['pmid'] for r in base+addon if r['retracted']=='yes'}
    assert len(retr)==20
    active=ids-retr
    trials=rows(BASE/'other-diseases/trials.csv')
    ncts=distinct(trials,'nct')|distinct(ler('studies'),'nct')
    assert len(trials)==36 and len(ncts)==341
    catalog=rows(BASE/'mechanisms/genes.csv')
    genes=distinct(catalog,'gene')
    assert len(genes)==184 and len(distinct(catalog,'hgnc'))==184
    check_pathways({r['gene'] for r in catalog if r['relationship'].startswith('Disease-causing')})
    check_rna(genes)
    matches=rows(DEST/'mentions.csv')
    assert len(matches)==len({(r['pmid'],r['gene']) for r in matches})==10770
    index=defaultdict(set)
    for x in matches:
        assert x['pmid'] in active and x['gene'] in genes
        index[x['gene']].add(x['pmid'])
    for x in rows(CROSS/'pairs.csv'):
        both=index[x['gene_a']]&index[x['gene_b']]
        assert len(both)==int(x['both']) and set(x['pmids'].split())==both
    h,s,p,c=tables()
    assert list(map(len,[h,s,p,c]))==[10,27,18,11]
    labels=distinct(h,'id')
    assert all(r['falsification'] and r['novelty'] and r['limit'] and r['degree'] in 'BCD' for r in h)
    for row in h+s+p+c:
        assert row['pmid'] or row['nct']
        assert set(row['pmid'].split())<=active and set(row['nct'].split())<=ncts
        assert set(row.get('genes','').split())<=genes
        assert set(row.get('hypotheses','').split())<=labels
    chem=rows(BASE/'compounds/identifiers.csv')
    assert len(distinct(chem,'inchikey'))==19 and sum(bool(x['chembl']) for x in chem)==18
    assert {r['query'] for r in s if r['query']}==distinct(chem,'query')
    nodes=distinct(rows(CROSS/'nodes.csv'),'id')
    edges=rows(CROSS/'edges.csv')
    assert len(nodes)==253 and len(edges)==len({tuple(r.values()) for r in edges})==393
    assert nodes=={r[k] for r in edges for k in ('origin','destination')}
    links(active, ncts, retr)
    assert (BASE/'Dashboard.html').read_text()==html()
    assert (BASE/'reports/Cross-study-analysis.pdf').read_bytes().startswith(b'%PDF')
    print('OK · 26,169 PMIDs, 341 NCTs, 184 genes, 2,837 tests, external control, network, dashboard and links.')


if __name__=='__main__':
    main()
