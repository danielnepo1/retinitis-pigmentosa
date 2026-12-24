"""Contagens reproduzíveis. Decisões de triagem editorial por título, condições e primário."""
from indexar import *
def main():
    P=ler('publicacoes')
    T=ler('estudos')
    R=ler('vinculos')
    E=ler('evidencias')
    G=ler('genes_orphanet')
    F=ler('funcoes_go')
    M=ler('mecanismos')
    out=[]
    for r in T:
        if r['tipo']!='INTERVENTIONAL' or r['alocacao']!='RANDOMIZED' or r['estado']!='COMPLETED':continue
        n=r['nct']
        classe='retina'
        if n in 'NCT00717080 NCT02609165'.split():classe='complicacao ocular'
        if n in 'NCT03368027 NCT04141891'.split():classe='psicossocial ou transporte'
        if n in 'NCT03746522 NCT03888716 NCT04966741 NCT05194124'.split():classe='sistemico'
        pub=lista(x['pmid'] for x in R if x['nct']==n and x['vinculo']!='CT_BACKGROUND')
        out.append(dict(nct=n,estrato=classe,titulo=r['titulo'],primarios=r['primarios'],resultados=r['resultados'],pmid_vinculo=pub,fichas=lista(x['id'] for x in E if n in x['nct'].split()),url=r['url']))
    gravar('triagem_randomizados',out)
    for group in ['retina','complicacao ocular','psicossocial ou transporte','sistemico']:
        print(group,Counter((r['resultados'],bool(r['pmid_vinculo'])) for r in out if r['estrato']==group))
    m={g:r for r in M for g in r['genes'].split()}
    f={r['uniprot']:r for r in F}
    a=Counter(g for r in P if r['conjunto']=='principal' and r['retratado']=='nao' for g in r['simbolos_titulo'].split(' | ') if g)
    atlas=[]
    for g in sorted(G,key=lambda x:x['simbolo']):
        if g['orpha']!='791':continue
        s=g['simbolo']; uni=f.get(g['uniprot'],{})
        assert uni.get('simbolo_uniprot',s)==s
        atlas.append(dict(simbolo=s,modulo=m[s]['modulo'],relacao=g['relacao'],titulos_principais=a[s],nome=g['nome'],pmid_orphanet=g['pmid_orphanet'],uniprot=g['uniprot'],processo_GO=uni.get('processo_GO',''),funcao_GO=uni.get('funcao_GO',''),local_GO=uni.get('local_GO',''),url=uni.get('url') or g['url']))
    gravar('atlas',atlas)
    print('Fichas, PMIDs e NCTs',len(E),len({x for r in E for x in r['pmid'].split()}),len({x for r in E for x in r['nct'].split()}))
    print('Títulos',a.most_common(10))
    print('RP com GO UniProt',sum(bool(x['uniprot']) for x in atlas))
    print('Sem títulos',len([x for x in atlas if not x['titulos_principais']]))
    print('Sem fonte PMID',[(x['simbolo'],x['pmid_orphanet']) for x in atlas if not x['pmid_orphanet']])
    print('Conjunto complementar',len({r['pmid'] for r in R if r['conjunto']=='externo'}))
if __name__=='__main__':main()
