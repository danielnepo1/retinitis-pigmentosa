"""Cria um arquivo HTML independente, sem dependência de rede para as buscas."""
from indexar import *
def main():
    P=ler('publicacoes')
    T=ler('estudos')
    V=ler('vinculos')
    G=ler('atlas')
    M=ler('mecanismos')
    E=ler('evidencias')
    for g in G:
        m=next(m for m in M if m['modulo']==g['modulo'])
        g.update({k:m[k] for k in ['hipotese','limite','leituras']})
    for t in T:
        t['pmid']=' '.join(r['pmid'] for r in V if r['nct']==t['nct'] and r['vinculo']!='CT_BACKGROUND')
        t['evidencia']=' '.join(e['id'] for e in E if t['nct'] in e['nct'].split())
    pubs=[[x[k] for k in ['pmid','ano','online','titulo','primeiro_autor','revista','tipos','doi','conjunto','retratado','nct','pmc']] for x in P]
    data=json.dumps([E,G,T,pubs],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    template=Path(__file__).with_name('painel.html').read_text()
    (BASE/'Painel.html').write_text(template.replace('__DADOS__',data))
if __name__=='__main__':main()
