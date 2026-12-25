"""Extracts metadata and aggregates links without redistributing abstracts."""
from link import *
from collections import defaultdict
from datetime import datetime, timezone

def tx(el):
    return ' '.join(''.join(el.itertext()).split()) if el is not None else ''
def ler(file):
    with open(D/(file+'.csv'),encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def arts(gs):
    genes_re=re.compile(r'(?<![A-Za-z0-9])(?:'+'|'.join(sorted({re.escape(g['symbol']) for g in gs},key=len,reverse=True))+r')(?![A-Za-z0-9])')
    for file in sorted(C.glob('*.xml.gz')):
        cat={'old':'primary','new':'primary','core':'complementar','refs':'reference'}[file.name.split('-')[0]]
        for art in ET.fromstring(gzip.decompress(file.read_bytes())):
            book=art.tag=='PubmedBookArticle'
            m=art[0]
            a=m if book else m.find('Article')
            pm=m.findtext('PMID')
            tit=tx(a.find('ArticleTitle')) or tx(a.find('VernacularTitle'))
            ab=tx(a.find('Abstract'))
            author=a.find('AuthorList/Author')
            name=(author.findtext('LastName') or author.findtext('CollectiveName') or '') if author is not None else ''
            j=tx(a.find('Book/BookTitle' if book else 'Journal/ISOAbbreviation'))
            year=a.findtext('ContributionDate/Year' if book else 'Journal/JournalIssue/PubDate/Year','')
            if book and not tit:
                tit=j
                j=tx(a.find('Book/Publisher/PublisherName'))
            if book and not year:year=a.findtext('Book/PubDate/Year','')
            if not year: year=a.findtext('Journal/JournalIssue/PubDate/MedlineDate','')[:4]
            online=a.findtext('ArticleDate/Year','')
            ia={x.get('IdType'):x.text for x in art.findall(('BookDocument' if book else 'PubmedData')+'/ArticleIdList/ArticleId')}
            type=lista(x.text for x in a.findall('PublicationType' if book else 'PublicationTypeList/PublicationType'))
            retr='sim' if 'Retracted Publication' in type or m.find('CommentsCorrectionsList/CommentsCorrections[@RefType="RetractionIn"]') is not None else 'nao'
            ncts=re.findall(r'NCT[0-9]{8}(?![0-9])',' '.join((tit,ab,' '.join(tx(z) for z in a.findall('DataBankList/DataBank/AccessionNumberList/AccessionNumber')))).upper())
            mesh=[x.text for x in m.findall('MeshHeadingList/MeshHeading/DescriptorName')]
            yield dict(pmid=pm,set=cat,year=year,online=online,title=tit,first_author=name,journal=j,doi=ia.get('doi',''),pmc=ia.get('pmc',''),language=lista(x.text for x in a.findall('Language')),types=type,retracted=retr,mesh_rp='sim' if 'Retinitis Pigmentosa' in mesh else 'nao',symbols_title=lista(genes_re.findall(tit)),nct=lista(ncts),url='https://pubmed.ncbi.nlm.nih.gov/'+pm+'/')
def trials():
    for s in estudos():
        p=s['protocolSection']
        i=p['identificationModule']; st=p['statusModule']
        g=p['designModule']; d=g.get('designInfo',{}); pop=g.get('enrollmentInfo',{})
        c=st.get('primaryCompletionDateStruct',{})
        countries=lista(l.get('country') for l in p.get('contactsLocationsModule',{}).get('locations',[]))
        v=p.get('outcomesModule',{}).get('primaryOutcomes',[])
        yield dict(nct=i['nctId'],title=i['briefTitle'],type=g['studyType'],phase=lista(g.get('phases',[])),status=st['overallStatus'],results='sim' if s.get('hasResults') else 'nao',enrollment=pop.get('count',''),count=pop.get('type',''),allocation=d.get('allocation',''),masking=d.get('maskingInfo',{}).get('masking',''),conditions=lista(p.get('conditionsModule',{}).get('conditions',[])),interventions=lista(r.get('name') for r in p.get('armsInterventionsModule',{}).get('interventions',[])),primary=' | '.join(x.get('measure','')+' ['+x.get('timeFrame','')+']' for x in v),sponsor=p.get('sponsorCollaboratorsModule',{}).get('leadSponsor',{}).get('name',''),countries=countries,inclusion=st['studyFirstPostDateStruct']['date'],conclusion_primary=c.get('date',''),date_type=c.get('type',''),updated=st['lastUpdatePostDateStruct']['date'],reason_interruption=st.get('whyStopped',''),url='https://clinicaltrials.gov/study/'+i['nctId'])

def cross_reference(A,T):
    idx={a['pmid']:a for a in A}
    ns={t['nct'] for t in T}
    rel=defaultdict(set)
    for n,x,orig in referencias():rel[(n,x)].add('CT_'+orig)
    for a in A:
        for n in a['nct'].split(' | '):
            if n in ns:rel[(n,a['pmid'])].add('PUBMED_NCT')
    out=[]
    for (n,x),orig in sorted(rel.items()):
        out.append(dict(nct=n,pmid=x,link=lista(orig),set=idx.get(x,{}).get('set','externo'),title=idx.get(x,{}).get('title',''),url='https://pubmed.ncbi.nlm.nih.gov/'+x+'/'))
    return out

def main():
    gs=ler('genes_orphanet')
    A=sorted(arts(gs),key=lambda a:-int(a['pmid']))
    T=sorted(trials(),key=lambda a:a['nct'])
    R=cross_reference(A,T)
    expected={pm for _,ids in busca() for pm in ids}|set(ids_extras(gs))
    assert len(expected)==len(A) and expected=={a['pmid'] for a in A}
    assert len(T)==len({t['nct'] for t in T})
    gravar('publicacoes',A)
    gravar('estudos',T)
    gravar('vinculos',R)
    nctpub={r['nct'] for r in R if r['link']!='CT_BACKGROUND'}
    stat={'data_coleta_utc':datetime.now(timezone.utc).date().isoformat(),'clinicaltrials':json.loads((C/'version').read_text()),'orphanet_xml':ET.parse(C/'orphan').getroot().get('date'),'publicacoes':len(A),'por_conjunto':Counter(a['set'] for a in A),'retratacoes':sum(a['retracted']=='sim' for a in A),'estudos':len(T),'type':Counter(t['type'] for t in T),'status':Counter(t['status'] for t in T),'pairs':len(R),'orpha_791':Counter(g['relationship'] for g in gs if g['orpha']=='791'),'proteinas':len(ler('funcoes_go'))}
    for name,items in [('total',T),('intervencao',[t for t in T if t['type']=='INTERVENTIONAL']),('concluida',[t for t in T if t['type']=='INTERVENTIONAL' and t['status']=='COMPLETED']),('randomizada_concluida',[t for t in T if t['type']=='INTERVENTIONAL' and t['status']=='COMPLETED' and t['allocation']=='RANDOMIZED'])]:
        stat[name]=dict(n=len(items),com_resultados=sum(t['results']=='sim' for t in items),com_vinculo=sum(t['nct'] in nctpub for t in items),both=sum(t['nct'] in nctpub and t['results']=='sim' for t in items))
    print(json.dumps(stat,indent=2,ensure_ascii=False))
    (D/'counts.json').write_text(json.dumps(stat,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
