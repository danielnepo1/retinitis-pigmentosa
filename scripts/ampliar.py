"""Expande o índice por tema. Reutiliza XML do PubMed quando disponível."""
import csv
import gzip
import json
import re
import urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

from coletar import BASE, C, E, get
from indexar import ler, tx

DEST = BASE / "literatura"
CACHE = BASE.parent / "fase2cache"
CACHE.mkdir(exist_ok=True)


def rows(path, delimiter=','):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f,delimiter=delimiter))


def save(path, entries):
    entries=list(entries)
    if not entries:
        raise ValueError(f'Tabela vazia {path}')
    tmp=path.with_suffix('.part')
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n')
        w.writeheader()
        for row in entries:
            w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','@','+','-')) and not re.fullmatch(r'[-+]?\d+(\.\d+)?([eE][-+]?\d+)?',v) else v) for k,v in row.items()})
    tmp.replace(path)


def buscar(row):
    tema=row['tema']
    arquivo=CACHE/(tema+'.esearch')
    if not arquivo.exists():
        params={'db':'pubmed','term':row['expressao'],'retmax':9999,'retmode':'json'}
        raw=get(E+'esearch.fcgi?'+urllib.parse.urlencode(params))
        if 'esearchresult' not in json.loads(raw):
            raise ValueError(tema)
        arquivo.write_bytes(raw)
    res=json.loads(arquivo.read_text())['esearchresult']
    if len(res['idlist'])!=int(res['count']) or not res['idlist']:
        raise ValueError((tema,res['count']))
    print(tema,res['count'],res.get('errorlist',{}),flush=True)
    return tema,res['idlist']


def lote(ids):
    folder=CACHE/'artigos'
    folder.mkdir(exist_ok=True)
    import hashlib
    chave=hashlib.sha256(','.join(ids).encode()).hexdigest()
    file=folder/(chave+'.gz')
    if not file.exists():
        xml=get(E+'efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(ids))
        root=ET.fromstring(xml)
        got={art[0].findtext('PMID') for art in root}
        if set(ids)!=got:
            raise ValueError(set(ids)-got)
        file.write_bytes(gzip.compress(xml,compresslevel=2))
    return file


def arquivos(ids):
    result=[]
    needed=set(ids)
    for file in sorted(C.glob('*.xml.gz')):
        with gzip.open(file) as f:
            contents={art[0].findtext('PMID') for art in ET.parse(f).getroot()}
        if needed.intersection(contents):
            result.append(file)
            needed.difference_update(contents)
    novos=sorted(needed,key=int)
    print('PMIDs em busca adicional',len(novos),flush=True)
    with ThreadPoolExecutor(3) as pool:
        result.extend(pool.map(lote,[novos[i:i+200] for i in range(0,len(novos),200)]))
    return result


def extrair(arquivos,ids):
    for file in arquivos:
        with gzip.open(file) as src:
            root=ET.parse(src).getroot()
        for art in root:
            m=art[0]
            pm=m.findtext('PMID')
            if pm not in ids:continue
            book=art.tag=='PubmedBookArticle'
            a=m if book else m.find('Article')
            t=tx(a.find('ArticleTitle')) or tx(a.find('VernacularTitle')) or tx(a.find('Book/BookTitle'))
            author=a.find('AuthorList/Author')
            nome=(author.findtext('LastName') or author.findtext('CollectiveName') or '') if author is not None else ''
            j=tx(a.find('Book/BookTitle' if book else 'Journal/ISOAbbreviation'))
            online=a.findtext('ArticleDate/Year','')
            ids_art={x.get('IdType'):x.text for x in art.findall(('BookDocument' if book else 'PubmedData')+'/ArticleIdList/ArticleId')}
            ano=a.findtext('ContributionDate/Year' if book else 'Journal/JournalIssue/PubDate/Year','')
            ano=ano or a.findtext('Journal/JournalIssue/PubDate/MedlineDate','')[:4] or a.findtext('Book/PubDate/Year','')
            abs_text=' '.join(tx(i) for i in a.findall('Abstract/AbstractText'))
            doi=ids_art.get('doi','')
            ptype=sorted({x.text for x in a.findall('PublicationType' if book else 'PublicationTypeList/PublicationType')})
            retr='Retracted Publication' in ptype or m.find('CommentsCorrectionsList/CommentsCorrections[@RefType="RetractionIn"]') is not None
            nct=' '.join(sorted(set(re.findall(r'NCT[0-9]{8}(?![0-9])',(t+' '+abs_text+' '+' '.join(tx(x) for x in a.findall('.//AccessionNumber'))).upper()))))
            yield dict(pmid=pm,ano=ano,online=online,titulo=t,primeiro_autor=nome,revista=j,doi=doi,pmc=ids_art.get('pmc',''),tipos=' | '.join(ptype),retratado='sim' if retr else 'nao',nct=nct,url=f'https://pubmed.ncbi.nlm.nih.gov/{pm}/'), abs_text


def main():
    temas=defaultdict(set)
    with ThreadPoolExecutor(3) as pool:
        for tema,ids in pool.map(buscar,rows(DEST/'consultas.tsv','\t')):
            for pm in ids:temas[pm].add(tema)
    manual=DEST/'selecao.txt'
    if manual.exists():
        for pm in manual.read_text().split():temas[pm].add('selecao')
    antigos={r['pmid'] for r in ler('publicacoes')}
    files=arquivos(set(temas)|antigos)
    vistos=set()
    index={}
    with gzip.open(CACHE/'texto.jsonl.gz','wt',encoding='utf-8') as f:
        for info,abstract in extrair(files,set(temas)|antigos):
            pm=info['pmid']
            if pm in vistos:continue
            vistos.add(pm)
            if info['retratado']=='nao':
                f.write(json.dumps([pm,info['titulo'],abstract],ensure_ascii=False)+'\n')
            if pm in temas:
                index[pm]=dict(**info,temas=' '.join(sorted(temas[pm])),base_original='sim' if pm in antigos else 'nao')
    assert vistos==set(temas)|antigos
    assert set(index)==set(temas)
    save(DEST/'indice.csv',(index[pm] for pm in sorted(index,key=int,reverse=True)))
    print('Recuperados',len(index),'acréscimos',len(set(index)-antigos))


if __name__=='__main__':
    main()
