"""Cria um painel independente. O arquivo final não depende de uma conexão."""
from collections import defaultdict
from pathlib import Path
import json
from indexar import BASE, ler
from ampliar import rows
from rede import tables, CROSS

HERE=Path(__file__).parent
FIELDS='pmid ano online titulo primeiro_autor revista tipos doi conjunto retratado nct pmc'.split()


def initial():
    papers=ler('publicacoes')
    trials=ler('estudos')
    links=ler('vinculos')
    genes=ler('atlas')
    modules=ler('mecanismos')
    evidence=ler('evidencias')
    for g in genes:
        m=next(m for m in modules if m['modulo']==g['modulo'])
        g.update({k:m[k] for k in ['hipotese','limite','leituras']})
    for t in trials:
        t['pmid']=' '.join(r['pmid'] for r in links if r['nct']==t['nct'] and r['vinculo']!='CT_BACKGROUND')
        t['evidencia']=' '.join(e['id'] for e in evidence if t['nct'] in e['nct'].split())
    return [evidence,genes,trials,[[x[k] for k in FIELDS] for x in papers]]


def extra(base):
    papers=rows(BASE/'literatura/indice.csv')
    known={t['nct'] for t in base[2]}
    refs=[x for x in rows(BASE/'outras-doencas/ensaios.csv') if x['nct'] not in known]
    for x in refs:
        x.update(tipo='Comparador externo',inscritos=x['participantes'])
    h,s,p,c=tables()
    ids={x['consulta']:x for x in rows(BASE/'substancias/identificadores.csv')}
    for x in s:x.update(ids.get(x['consulta'],{}))
    expr=defaultdict(list)
    for r in rows(BASE/'expressao-genica/expressao.csv'):
        if r['regiao']=='Conjunto':
            expr[r['gene']].append([r[k] for k in ('geo','celula','mediana_cpm','doadores_com_sinal','doadores')])
    models=defaultdict(list)
    for r in rows(BASE/'expressao-genica/modelos.csv'):
        models[r['gene']].append([r[k] for k in ('matriz','contraste','log2_razao','ambas_ge_1','sinal_estavel')])
    test={r['gene']:r for r in rows(BASE/'expressao-genica/rdh12.csv')}
    genes=rows(BASE/'mecanismos/genes.csv')
    for r in genes:
        g=r['gene']
        r.update(expr=expr[g],modelos=models[g],rdh=test.get(g,{}))
    nodes=rows(CROSS/'nos.csv')
    nodes.sort(key=lambda n:(n['tipo']!='Pergunta',n['tipo'],n['nome']))
    return dict(pubs=[[dict(x,conjunto='expansao')[k] for k in FIELDS] for x in papers if x['base_original']=='nao'],
                themes={x['pmid']:x['temas'] for x in papers},trials=refs,collections=[h,s,p,genes,c,nodes],
                edges=rows(CROSS/'arestas.csv'))


def pack(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')


def fase3():
    def table(p):return rows(BASE/p)
    h=tables()[0]
    a=table('atlas-mutacional/rp.csv')
    data=dict(genes=table('atlas-mutacional/cobertura.csv'),
        controles={x['gene']:x for x in table('atlas-mutacional/gnomad.csv')},
        sites=[[x['gene'],x['id'],x['efeito'] or x['tipo'],x['proteina'][1:-1],x['proteina']] for x in a],
        titulos={x['id']:x['titulo'] for x in h},
        motivos={x['id']:x['motivo'] for x in table('simulacoes/criterios.csv')},
        espaciais=table('padroes-matematicos/dna/espaco.csv'),
        stats=table('padroes-matematicos/dna/testes.csv')+table('padroes-matematicos/dna/sensibilidade.csv'),
        **{k:table('simulacoes/'+k+'.csv') for k in ('cenarios','interacoes','prioridades')})
    return (HERE/'fase3.html').read_text().replace('__DADOS3__',pack(data))

def fase5():
    dados = dict(rotas=rows(BASE/'docs/fase5/MECANISMOS.csv'),
                 perguntas=rows(BASE/'docs/fase5/ESTADO_FINAL.csv'))
    return (HERE/'fase5/painel.html').read_text().replace('__DADOS5__', pack(dados))


def html():
    base=initial()
    template=(HERE/'painel.html').read_text()
    return (template.replace('__FASE5__',fase5()).replace('__FASE3__',fase3()).replace('__MAPA__',(HERE/'mapa.js').read_text())
            .replace('__EXTRA__',pack(extra(base))).replace('__DADOS__',pack(base)))


if __name__=='__main__':
    (BASE/'Painel.html').write_text(html())
