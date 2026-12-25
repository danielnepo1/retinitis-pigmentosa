"""Validates the relationships and counts of the December 24, 2026 edition, without network."""
from index import ler, D, BASE
from collections import Counter
import re,json

def unicos(table,col):
    values=[r[col] for r in table]
    assert all(values) and len(values)==len(set(values)),col
    return set(values)
def main():
    A=ler('publications');T=ler('studies');R=ler('links');G=ler('genes_orphanet')
    E=ler('evidence');M=ler('mechanisms');U=ler('functions_go');H=ler('atlas')
    V=ler('values_by_group');B=ler('primary_outcomes');X=ler('screening_randomized')
    pm=unicos(A,'pmid');nct=unicos(T,'nct')
    s=json.loads((D/'counts.json').read_text())
    assert len(pm)==s['publications']==18829 and len(nct)==s['studies']==330
    assert Counter(x['set'] for x in A)==s['by_set']==dict(primary=16589,complementary=1970,reference=270)
    assert all(r['title'] and r['year'] and r['url'].endswith('/'+r['pmid']+'/') for r in A)
    assert all(r['url'].endswith('/'+r['nct']) for r in T)
    assert len(R)==len({(r['nct'],r['pmid']) for r in R})==672
    assert all(r['nct'] in nct and r['pmid'] in pm for r in R)
    ret={r['pmid'] for r in A if r['retracted']=='yes'}
    assert len(ret)==9
    assert len(unicos(E,'id'))==38
    pe={i for r in E for i in r['pmid'].split()}
    ne={i for r in E for i in r['nct'].split()}
    assert len(pe)==45 and pe<=pm-ret and len(ne)==22 and ne<=nct
    assert all(x['source'] and x['finding'] and x['limit'] for x in E)
    assert all(i in r['source'] for r in E for i in (r['pmid']+' '+r['nct']).split())
    assert len(G)==151 and len({r['symbol'] for r in G})==140
    assert len(unicos(U,'uniprot'))==131
    assert {r['uniprot'] for r in G if r['uniprot']}=={r['uniprot'] for r in U}
    assert {i for r in G for i in r['pmid_orphanet'].split(' | ') if i}-pm=={'28442540'}
    assert len(unicos(M,'id'))==13
    symbols=[i for r in M for i in r['genes'].split()]
    assert len(symbols)==98 and set(symbols)==unicos(H,'symbol')=={r['symbol'] for r in G if r['orpha']=='791'}
    assert {i for r in M for i in r['readings'].split()}<=pm-ret
    assert len(B)==148 and len(V)==1000
    assert {r['nct'] for r in B}=={r['nct'] for r in T if r['results']=='yes'}
    primary={(r['nct'],r['number']) for r in B}
    assert len(primary)==91 and all((r['nct'],r['number']) in primary for r in V)
    assert primary-{(r['nct'],r['number']) for r in V}=={('NCT05158296','1'),('NCT05176717','1')}
    assert [r['value'] for r in V if r['nct']=='NCT00999609']==['1.8','0.2']
    assert [r['value'] for r in V if r['nct']=='NCT03073733']==['3.9','1.3','2.6']
    assert [r['value'] for r in B if r['nct']=='NCT03073733']==['-2.2','-0.1']
    assert [r['p'] for r in B if r['nct']=='NCT03116113' and r['p']]==['0.3181','0.5177']
    assert len(unicos(X,'nct'))==36
    counts=Counter((r['results'],bool(r['pmid_link'])) for r in X if r['stratum']=='retina')
    assert counts=={('yes',True):9,('yes',False):3,('no',True):11,('no',False):5}
    for file in [BASE/'README.md',*list((BASE/'docs').glob('*.md')),BASE/'docs/summary.html']:
        st=file.read_text()
        for id in re.findall(r'pubmed\.ncbi\.nlm\.nih\.gov/(\d+)',st):
            assert id in pm-ret,(file,id)
        for id in re.findall(r'clinicaltrials\.gov/study/(NCT\d+)',st):
            assert id in nct,(file,id)
        for link in re.findall(r'\]\(([^)]+)\)',st):
            if '://' not in link:assert (file.parent/link.split('#',1)[0]).exists(),(file,link)
    payload=(BASE/'Dashboard.html').read_text().split('id="base" type="application/json">')[1].split('</script>')[0]
    tabs=json.loads(payload)
    assert [len(t) for t in tabs]==[38,98,330,18829]
    assert tabs[0]==E and {r[0] for r in tabs[3]}==pm
    assert (BASE/'Summary.pdf').read_bytes().startswith(b'%PDF')
    print('OK · sources, tables, numerical comparisons, dashboard and edition files.')
if __name__=='__main__':main()
