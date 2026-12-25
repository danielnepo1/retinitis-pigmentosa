"""Public collection. Raw cache is out of the versioned folder. Python >= 3.10."""
import json, time, gzip, threading, urllib.request, urllib.parse, concurrent.futures
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import date

BASE=Path(__file__).resolve().parents[1]
C=BASE.parent/'sources'
D=BASE/'data'
E='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
Q='retinitis pigmentosa'
EXTRA='("rod cone dystrophy"[tiab] OR "rod-cone dystrophies"[tiab] OR "Usher syndrome"[tiab] OR RPE65[tiab] OR RPGR[tiab] OR USH2A[tiab]) NOT (retinitis pigmentosa)'
CT='https://clinicaltrials.gov/api/v2/studies?query.cond=Retinitis%20Pigmentosa&pageSize=1000&countTotal=true&fields=NCTId,BriefTitle,Condition,Phase,OverallStatus,PrimaryOutcomeMeasure,PrimaryOutcomeTimeFrame,LastUpdatePostDate,InterventionName,StudyType,HasResults,ReferencePMID,ReferenceType,EnrollmentCount,EnrollmentType,StudyFirstPostDate,PrimaryCompletionDate,PrimaryCompletionDateType,DesignAllocation,DesignMasking,LeadSponsorName,LocationCountry,WhyStopped'
ORPHA='https://www.orphadata.com/data/xml/en_product6.xml'
timer=0.
lock=threading.Lock()

def get(url):
    global timer
    for n in range(5):
        with lock:
            time.sleep(max(0,timer-time.monotonic()))
            timer=time.monotonic()+0.42
        try:
            with urllib.request.urlopen(url,timeout=120) as f: return f.read()
        except OSError as e:
            print(str(e)[:90],n,flush=True)
            if n==4: raise
            time.sleep(4*2**n)
def busca():
    C.mkdir(exist_ok=True)
    for key,url in [('ctbig',CT),('orphan',ORPHA),('version','https://clinicaltrials.gov/api/v2/version')]:
        if not (C/key).exists(): (C/key).write_bytes(get(url))
    c=json.loads((C/'ctbig').read_text())
    assert len(c['studies'])==c['totalCount'], 'Paginar ClinicalTrials.gov'
    seen=set()
    for name,term in [('old',Q+' AND 1800:2015[edat]'),('new',Q+f' AND 2016:{date.today().year}[edat]'),('core',EXTRA)]:
        f=C/name
        if not f.exists():f.write_bytes(get(E+'esearch.fcgi?db=pubmed&term='+urllib.parse.quote_plus(term)+'&retmax=9999&retmode=json'))
        a=json.loads(f.read_text())['esearchresult']
        assert int(a['count'])==len(a['idlist']), 'Subdividir a janela de entrada no PubMed'
        assert not seen.intersection(a['idlist']), 'Rever atualização entre consultas'
        seen.update(a['idlist'])
        yield name,a['idlist']
def batch(task):
    name,i,ids=task
    f=C/f'{name}-{i:05}.xml.gz'
    if f.exists():
        xml=gzip.decompress(f.read_bytes())
    else:
        xml=get(E+'efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(ids))
    root=ET.fromstring(xml)
    got={x.text for x in root.findall('./*/MedlineCitation/PMID')+root.findall('./*/BookDocument/PMID')}
    if got!=set(ids):raise ValueError((name,i,set(ids)-got,got-set(ids)))
    if not f.exists(): f.write_bytes(gzip.compress(xml,compresslevel=3))
    print(name,i,len(got),flush=True)

if __name__=='__main__':
    jobs=[(name,i,ids[i:i+240]) for name,ids in busca() for i in range(0,len(ids),240)]
    print(len(jobs),'lotes',flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(batch,jobs))
