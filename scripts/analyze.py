"""Reprintable counts. Editorial sorting decisions by title, conditions and primary."""
from index import *
def main():
    P=ler('publicacoes')
    T=ler('estudos')
    R=ler('vinculos')
    E=ler('evidencias')
    G=ler('genes_orphanet')
    F=ler('funcoes_go')
    M=ler('mechanisms')
    out=[]
    for r in T:
        if r['type']!='INTERVENTIONAL' or r['allocation']!='RANDOMIZED' or r['status']!='COMPLETED':continue
        n=r['nct']
        classe='retina'
        if n in 'NCT00717080 NCT02609165'.split():classe='complicacao ocular'
        if n in 'NCT03368027 NCT04141891'.split():classe='psicossocial ou transporte'
        if n in 'NCT03746522 NCT03888716 NCT04966741 NCT05194124'.split():classe='sistemico'
        pub=lista(x['pmid'] for x in R if x['nct']==n and x['link']!='CT_BACKGROUND')
        out.append(dict(nct=n,stratum=classe,title=r['title'],primary=r['primary'],results=r['results'],pmid_link=pub,records=lista(x['id'] for x in E if n in x['nct'].split()),url=r['url']))
    gravar('triagem_randomizados',out)
    for group in ['retina','complicacao ocular','psicossocial ou transporte','sistemico']:
        print(group,Counter((r['results'],bool(r['pmid_link'])) for r in out if r['stratum']==group))
    m={g:r for r in M for g in r['genes'].split()}
    f={r['uniprot']:r for r in F}
    a=Counter(g for r in P if r['set']=='primary' and r['retracted']=='nao' for g in r['symbols_title'].split(' | ') if g)
    atlas=[]
    for g in sorted(G,key=lambda x:x['symbol']):
        if g['orpha']!='791':continue
        s=g['symbol']; uni=f.get(g['uniprot'],{})
        assert uni.get('symbol_uniprot',s)==s
        atlas.append(dict(symbol=s,module=m[s]['module'],relationship=g['relationship'],titles_main=a[s],name=g['name'],pmid_orphanet=g['pmid_orphanet'],uniprot=g['uniprot'],process_GO=uni.get('process_GO',''),function_GO=uni.get('function_GO',''),local_GO=uni.get('local_GO',''),url=uni.get('url') or g['url']))
    gravar('atlas',atlas)
    print('Data sheets, PMIDs and NCTs',len(E),len({x for r in E for x in r['pmid'].split()}),len({x for r in E for x in r['nct'].split()}))
    print('Securities',a.most_common(10))
    print('RP with GO UniProt',sum(bool(x['uniprot']) for x in atlas))
    print('No titles',len([x for x in atlas if not x['titles_main']]))
    print('No PMID font',[(x['symbol'],x['pmid_orphanet']) for x in atlas if not x['pmid_orphanet']])
    print('Conjunto complementar',len({r['pmid'] for r in R if r['set']=='externo'}))
if __name__=='__main__':main()
