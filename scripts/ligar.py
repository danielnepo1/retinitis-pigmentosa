"""Relações de Orphadata, referências complementares de registros e funções GO."""
from coletar import *
import re, csv,io
from collections import Counter

def estudos():
    return json.loads((C/'ctbig').read_text())['studies']
def lista(s):
    return ' | '.join(sorted(set(t for t in s if t)))
def gravar(file,rows):
    assert rows
    with open(D/(file+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
        wr=csv.DictWriter(f,list(rows[0]))
        wr.writeheader()
        for row in rows:
            wr.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) and not re.fullmatch(r'[-+]?\d+(\.\d+)?',v) else v) for k,v in row.items()})
def genes():
    a=ET.parse(C/'orphan')
    for d in a.findall('.//Disorder'):
        if not re.search('retinitis pigmentosa|Usher syndrome|^Bardet-Biedl syndrome$',d.findtext('Name'),re.I):continue
        for g in d.findall('.//DisorderGeneAssociation'):
            ext={ref.findtext('ExternalReferenceSource/Source'):ref.findtext('Reference') for ref in g.findall('.//GeneExternalReferenceSourceAssociation')}
            yield dict(orpha=d.findtext('OrphaCode'),entidade=d.findtext('Name'),simbolo=g.findtext('Gene/Smb'),nome=g.findtext('Gene/Name'),relacao=g.findtext('Type/Name'),locus=g.findtext('Gene/Locus/Name'),hgnc=ext.get('HGNC',''),uniprot=ext.get('SwissProt',''),pmid_orphanet=lista(re.findall(r'(\d+)\[PMID\]',g.findtext('SourceOfValidation',''))),url='https://www.orpha.net/en/disease/detail/'+d.findtext('OrphaCode'))
def referencias():
    for s in estudos():
        p=s['protocolSection']
        for ref in p.get('referencesModule',{}).get('references',[]):
            if ref.get('pmid'):yield p['identificationModule']['nctId'],ref['pmid'],ref['type']
def ids_extras(gs):
    got={x for name,ids in busca() for x in ids}
    ids=set(x for g in gs for x in g['pmid_orphanet'].split(' | ') if x)
    ids.update(x for n,x,t in referencias())
    # PMID citado pela Orphanet sem registro recuperado no EFetch (24-12-2026).
    return sorted(ids-got-{'28442540'},key=int)
def anotacoes(gs):
    ids=sorted(set(r['uniprot'] for r in gs if r['uniprot']))
    for i in range(0,len(ids),35):
        file=C/f'uniprot-{i}.tsv'
        if not file.exists():
            query='('+' OR '.join('accession:'+n for n in ids[i:i+35])+')'
            url='https://rest.uniprot.org/uniprotkb/search?'+urllib.parse.urlencode(dict(query=query,fields='accession,gene_primary,protein_name,go_p,go_c,go_f',format='tsv',size=100))
            file.write_bytes(get(url))
        stream=csv.reader(io.StringIO(file.read_text()),delimiter='\t')
        next(stream)
        for uni,gene,name,processo,celula,funcao in stream:
            yield dict(uniprot=uni,simbolo_uniprot=gene,proteina=name,processo_GO=processo,local_GO=celula,funcao_GO=funcao,url='https://www.uniprot.org/uniprotkb/'+uni+'/entry')
if __name__=='__main__':
    gs=list(genes())
    print('Genes',len(gs),len({g['simbolo'] for g in gs}))
    gravar('genes_orphanet',gs)
    extra=ids_extras(gs)
    print('Ligados',len(extra))
    for i in range(0,len(extra),240):lote(('refs',i,extra[i:i+240]))
    u=list(anotacoes(gs))
    print('Sem proteína mapeada',sorted(set(g['simbolo'] for g in gs if g['uniprot'] not in [i['uniprot'] for i in u])))
    gravar('funcoes_go',sorted(u,key=lambda x:x['uniprot']))
