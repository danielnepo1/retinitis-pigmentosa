"""Expand the index by theme. Reuse PubMed XML when available."""
import csv
import gzip
import json
import re
import urllib.parse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree as ET

from collect import BASE, C, E, get
from index import ler, tx

DEST = BASE / 'literature'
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
    topic=row['topic']
    file=CACHE/(topic+'.esearch')
    if not file.exists():
        params={'db':'pubmed','term':row['expression'],'retmax':9999,'retmode':'json'}
        raw=get(E+'esearch.fcgi?'+urllib.parse.urlencode(params))
        if 'esearchresult' not in json.loads(raw):
            raise ValueError(topic)
        file.write_bytes(raw)
    res=json.loads(file.read_text())['esearchresult']
    if len(res['idlist'])!=int(res['count']) or not res['idlist']:
        raise ValueError((topic,res['count']))
    print(topic,res['count'],res.get('errorlist',{}),flush=True)
    return topic,res['idlist']


def batch(ids):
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
    print('PMIDs in additional search',len(novos),flush=True)
    with ThreadPoolExecutor(3) as pool:
        result.extend(pool.map(batch,[novos[i:i+200] for i in range(0,len(novos),200)]))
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
            name=(author.findtext('LastName') or author.findtext('CollectiveName') or '') if author is not None else ''
            j=tx(a.find('Book/BookTitle' if book else 'Journal/ISOAbbreviation'))
            online=a.findtext('ArticleDate/Year','')
            ids_art={x.get('IdType'):x.text for x in art.findall(('BookDocument' if book else 'PubmedData')+'/ArticleIdList/ArticleId')}
            year=a.findtext('ContributionDate/Year' if book else 'Journal/JournalIssue/PubDate/Year','')
            year=year or a.findtext('Journal/JournalIssue/PubDate/MedlineDate','')[:4] or a.findtext('Book/PubDate/Year','')
            abs_text=' '.join(tx(i) for i in a.findall('Abstract/AbstractText'))
            doi=ids_art.get('doi','')
            ptype=sorted({x.text for x in a.findall('PublicationType' if book else 'PublicationTypeList/PublicationType')})
            retr='Retracted Publication' in ptype or m.find('CommentsCorrectionsList/CommentsCorrections[@RefType="RetractionIn"]') is not None
            nct=' '.join(sorted(set(re.findall(r'NCT[0-9]{8}(?![0-9])',(t+' '+abs_text+' '+' '.join(tx(x) for x in a.findall('.//AccessionNumber'))).upper()))))
            yield dict(pmid=pm,year=year,online=online,title=t,first_author=name,journal=j,doi=doi,pmc=ids_art.get('pmc',''),types=' | '.join(ptype),retracted='sim' if retr else 'nao',nct=nct,url=f'https://pubmed.ncbi.nlm.nih.gov/{pm}/'), abs_text


def main():
    topics=defaultdict(set)
    with ThreadPoolExecutor(3) as pool:
        for topic,ids in pool.map(buscar,rows(DEST/'queries.tsv','\t')):
            for pm in ids:topics[pm].add(topic)
    manual=DEST/'selection.txt'
    if manual.exists():
        for pm in manual.read_text().split():topics[pm].add('selection')
    antigos={r['pmid'] for r in ler('publicacoes')}
    files=arquivos(set(topics)|antigos)
    vistos=set()
    index={}
    with gzip.open(CACHE/'texto.jsonl.gz','wt',encoding='utf-8') as f:
        for info,abstract in extrair(files,set(topics)|antigos):
            pm=info['pmid']
            if pm in vistos:continue
            vistos.add(pm)
            if info['retracted']=='nao':
                f.write(json.dumps([pm,info['title'],abstract],ensure_ascii=False)+'\n')
            if pm in topics:
                index[pm]=dict(**info,topics=' '.join(sorted(topics[pm])),base_original='sim' if pm in antigos else 'nao')
    assert vistos==set(topics)|antigos
    assert set(index)==set(topics)
    save(DEST/'index.csv',(index[pm] for pm in sorted(index,key=int,reverse=True)))
    print('Recuperados',len(index),'additions',len(set(index)-antigos))


if __name__=='__main__':
    main()
