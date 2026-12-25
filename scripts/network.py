"""It converts the curatorship into navigable pages, typed network and co-mentions."""
from collections import defaultdict, Counter
from itertools import combinations
import json
from expand import BASE, DEST, rows, save, ler

ROOT='https://pubmed.ncbi.nlm.nih.gov/'
CT='https://clinicaltrials.gov/study/'
CROSS=BASE/'cross-study-analysis'
DESCRICAO={
    'A':'comparação clínica controlada diretamente pertinente ao subtipo ou intervenção em RP',
    'B':'sinal humano indireto ou de estudo inicial, com fundamento retiniano',
    'C':'convergência pré-clínica em mais de um modelo ou estudo',
    'D':'interpretação exploratória, divergente ou resultado ainda pendente',
}


def tables():
    return [rows(BASE/k,'\t') for k in ('hypotheses/questions.tsv','compounds/catalog.tsv',
             'other-diseases/bridges.tsv','negative-results/controls.tsv')]


def cite(r):
    return ' · '.join([f'[PMID {i}]({ROOT}{i}/)' for i in r['pmid'].split()]+
                      [f'[{i}]({CT}{i})' for i in r['nct'].split()])


def pages(h,s,p,c):
    paths={x['id']:x for x in h}
    def related(r):
        return ' · '.join('[%s](../hipoteses/README.md#%s)'%(i,i.lower()) for i in r['hypotheses'].split())
    def group(folder,lines):
        (BASE/folder/'README.md').write_text('\n\n'.join(lines)+'\n',encoding='utf-8')
    grade='\n'.join('- **'+k+'** indica '+v+'.' for k,v in DESCRICAO.items())
    msg='A letra indica o tipo de suporte mais relevante à pergunta. O sentido do resultado é indicado separadamente. Um resultado negativo pode ser A. Nenhuma hipótese nova atingiu A. Esta classificação editorial não é GRADE.'
    hp=['# Dez perguntas que podem mudar de prioridade',msg,grade,
        'A primeira prioridade de preservação é H01. Para a perda avançada, H09 exige demonstrar integração e H10 busca função por outra via. H02 veio da [análise dos organoides](../expressao-genica/README.md). A ordem privilegia uma decisão que possa ser testada, considerando reserva celular, proximidade clínica, função e risco. Não estima probabilidade de cura.',
        '| ID | Pergunta | Objetivo | Suporte |\n|---|---|---|---|\n'+'\n'.join(
          f"| [{i}](#{i.lower()}) | {r['title']} | {r['objective']} | {r['degree']} |" for i,r in paths.items())]
    for r in h:
        hp.extend(['## '+r['id'],f"**{r['title']}** · {r['stage']} · {r['degree']}",r['question'],
                   ' · '.join(r['genes'].split())+' — '+r['bridge'],
                   '**Evidência.** '+r['evidence'],'**Ponto contrário ou incerteza.** '+r['limit'],
                   '**O que mudaria a conclusão.** '+r['falsification'],'**Originalidade.** '+r['novelty'],cite(r)])
    group('hypotheses',hp)
    ids={r['query']:r for r in rows(BASE/'compounds/identifiers.csv')}
    sp=['# Substâncias e limites da evidência',
        'Este catálogo documenta sinais de pesquisa e riscos. **Não orienta uso, compra, dose ou combinação de substâncias.** Um estudo em outra doença não estabelece segurança ocular. “Pré-clínica” descreve o suporte retiniano aqui examinado. A lista inclui moléculas experimentais e comparadores com resultados desfavoráveis.',
        'O [catálogo](catalogo.tsv) contém a interpretação e os estudos. Os [identificadores](identificadores.csv) usam a correspondência química por InChIKey. As consultas abrangeram 19 nomes. A minociclina ficou sem correspondência confirmada no ChEMBL. As demais moléculas sem busca nominal permanecem identificadas pela publicação. Sais e formulações podem divergir dos ensaios.']
    for r in s:
        info=ids.get(r['query'])
        links=[]
        if info:
            for key,label,u in [('cid','PubChem ','pubchem'),('chembl','','registry_chembl')]:
                if info[key]:links.append(f"[{label}{info[key]}]({info[u]})")
        sp.extend(['## '+r['name'],r['context']+' · **'+r['evidence']+'**',r['finding']+' '+r['limit'],
                   related(r)+' · '+cite(r)+''.join(' · '+x for x in links)])
    group('compounds',sp)
    pp=['# O que outras áreas ensinam sobre a retina',
        'Cada comparação identifica uma observação transferível e uma condição que limita a analogia. Os genes são marcadores de contexto. Nem todos foram medidos em todos os estudos citados.',
        '[Tabela das comparações](pontes.tsv) · [Ensaios selecionados](ensaios.csv) · [Alvos associados](alvos.csv) · [Sobreposição com a RP](../cruzamentos/README.md)']
    for r in p:
        pp.extend(['## '+r['context'],r['area']+' · '+' · '.join(r['genes'].split()),r['observation'],
                   '**Limite da comparação.** '+r['caution'],related(r)+' · '+cite(r)])
    group('other-diseases',pp)
    cp=['# Controles, achados desfavoráveis e resultados pendentes',msg,grade,
        'Usamos um controle favorável e exemplos capazes de revelar três erros de interpretação. São eles generalizar um efeito de subgrupo, tomar anatomia por função e confundir falta de informação com efeito nulo. São verificações retrospectivas, sem estimativa de sensibilidade ou especificidade.',
        '[Tabela](controles.tsv) · [Análise dos desfechos originais](../docs/analise.md) · [Resumo oficial de LUMEOS](https://onderzoekmetmensen.nl/en/node/52296/pdf)']
    for r in c:
        cp.extend(['## '+r['name'],r['outcome']+' · **'+r['result']+'** · '+r['degree'],r['reading'],cite(r)])
    group('resultados-negativos',cp)


def graph(h,s,p,c):
    nodes={}
    edges=set()
    def add(kind,name,url=''):
        key=kind+'|'+name
        nodes[key]=dict(id=key,type=kind,name=name,url=url)
        return key
    genes={g['gene']:g['url'] for g in rows(BASE/'mechanisms/genes.csv')}
    for x in h+s+p+c:
        if 'id' in x:
            a=add('Pergunta',x['id'])
            edges.add((a,'investiga',add('Mecanismo',x['title'])))
            edges.add((a,'objective',add('Objetivo',x['objective'])))
        elif 'area' in x:a=add('Contexto',x['context'])
        elif 'query' in x:a=add('Substância',x['name'])
        else:a=add('Controle',x['name'])
        for key in x.get('hypotheses','').split():
            edges.add((a,'relacionado com',add('Pergunta',key)))
        for symbol in x.get('genes','').split():
            edges.add((a,'gene de contexto',add('Gene',symbol,genes[symbol])))
        for pm in x['pmid'].split():
            edges.add((a,'documentado em',add('PMID',pm,ROOT+pm+'/')))
        for n in x['nct'].split():
            edges.add((a,'registro relacionado',add('NCT',n,CT+n)))
    save(CROSS/'nodes.csv',[nodes[k] for k in sorted(nodes)])
    save(CROSS/'edges.csv',[dict(origin=a,relationship=b,destination=c) for a,b,c in sorted(edges)])
    return len(nodes),len(edges)


def mentions(h):
    genes=defaultdict(set)
    title=defaultdict(set)
    for r in rows(DEST/'mentions.csv'):
        genes[r['gene']].add(r['pmid'])
        if r['title']=='1':title[r['gene']].add(r['pmid'])
    for x in h:
        for a,b in combinations(sorted(x['genes'].split()),2):
            both=genes[a]&genes[b]
            yield dict(id=x['id'],gene_a=a,gene_b=b,documents_a=len(genes[a]),documents_b=len(genes[b]),
                       both=len(both),both_no_title=len(title[a]&title[b]),pmids=' '.join(sorted(both,key=int)))


def main():
    h,s,p,c=tables()
    pages(h,s,p,c)
    n,e=graph(h,s,p,c)
    save(CROSS/'pairs.csv',mentions(h))
    a=ler('publicacoes')
    b=rows(DEST/'index.csv')
    tot={x['pmid']:x for x in a+b}
    seen={x['nct'] for x in ler('estudos')+rows(BASE/'other-diseases/trials.csv')}
    m=rows(DEST/'mentions.csv')
    out=dict(data='2026-12-24',pubmed=len(tot),adicionais=len(tot)-len(a),
             retratacoes=sum(x['retracted']=='sim' for x in tot.values()),
             preprints=sum('Preprint' in x['types'] for x in tot.values()),
             registros=len(seen),genes=len(rows(BASE/'mechanisms/genes.csv')),
             pares_gene_documento=len(m),documentos_com_mencao=len({r['pmid'] for r in m}),
             topics=dict(sorted(Counter(k for x in b for k in x['topics'].split()).items())),
             hypotheses=len(h),substancias=len(s),comparacoes=len(p),controls=len(c),nos=n,edges=e)
    (CROSS/'counts.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(out)


if __name__=='__main__':
    main()
