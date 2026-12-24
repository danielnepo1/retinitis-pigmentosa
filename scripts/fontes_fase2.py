"""Consultas para os dados interdisciplinares. Somente dados públicos."""
import json
import urllib.parse
import urllib.request
import time
from concurrent.futures import ThreadPoolExecutor
from ampliar import BASE, CACHE, rows, save

OT = 'https://api.platform.opentargets.org/api/v4/graphql'
DIR = BASE / 'outras-doencas'


def download(name, url, optional=False):
    file=CACHE/name
    if file.exists():
        return file.read_bytes()
    for turn in range(3):
        try:
            with urllib.request.urlopen(url,timeout=65) as answer:
                data=answer.read()
            file.write_bytes(data)
            return data
        except OSError as exc:
            if turn==2 or getattr(exc,'code',0)==404:
                if optional:
                    print(name,exc,flush=True)
                    return None
                raise
            time.sleep(2**turn)


def targets(cond):
    mondo=cond['id']
    query='''{ disease(efoId:"%s") {name associatedTargets(page:{index:0,size:250}){
             count rows {target{id approvedSymbol} score}}}}''' % mondo
    request=urllib.request.Request(OT,data=json.dumps({'query':query}).encode(),headers={'Content-Type':'application/json'})
    result=json.loads(download(mondo+'.json',request))['data']['disease']
    data=result['associatedTargets']
    if len(data['rows'])!=min(250,data['count']):
        raise ValueError(mondo)
    return [dict(**cond,posicao=i,ensembl=r['target']['id'],gene=r['target']['approvedSymbol'],
                 associacao=r['score'],total_disponivel=data['count'],
                 url='https://platform.opentargets.org/disease/'+mondo+'/associations')
            for i,r in enumerate(data['rows'],1)]


def trials(nct):
    url='https://clinicaltrials.gov/api/v2/studies/'+nct
    study=json.loads(download(nct+'.json',url))
    p=study['protocolSection']
    st=p['statusModule']
    design=p['designModule']
    en=design.get('enrollmentInfo',{})
    outcomes=p.get('outcomesModule',{}).get('primaryOutcomes',[])
    assert p['identificationModule']['nctId']==nct
    return dict(nct=nct,titulo=p['identificationModule']['briefTitle'],
                condicoes=' | '.join(p['conditionsModule']['conditions']),
                estado=st['overallStatus'],fase=' | '.join(design.get('phases',[])),
                alocacao=design.get('designInfo',{}).get('allocation',''),
                participantes=en.get('count',''),contagem=en.get('type',''),
                resultados='sim' if study.get('hasResults') else 'nao',
                primarios=' | '.join(m['measure']+' ['+m.get('timeFrame','')+']' for m in outcomes),
                atualizado=st['lastUpdatePostDateStruct']['date'],
                url='https://clinicaltrials.gov/study/'+nct)


def compound(name):
    slug=urllib.parse.quote(name,safe='')
    link='https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/'+slug+'/property/Title,InChIKey/JSON'
    pub=download('pub-'+slug+'.json',link,True)
    p=json.loads(pub)['PropertyTable']['Properties'][0] if pub else {}
    chem_endpoint='https://www.ebi.ac.uk/chembl/api/data/molecule.json?'
    c={}
    key=p.get('InChIKey','')
    if key:
        chem=download('ch-'+slug+'.json',chem_endpoint+'molecule_structures__standard_inchi_key='+key,True)
        if chem:
            c=next((x for x in json.loads(chem)['molecules'] if (x.get('molecule_structures') or {}).get('standard_inchi_key')==key),{})
    return dict(consulta=name,identidade=p.get('Title',''),cid=p.get('CID',''),inchikey=key,
                chembl=c.get('molecule_chembl_id',''),pubchem='https://pubchem.ncbi.nlm.nih.gov/compound/'+str(p['CID']) if p else '',
                registro_chembl='https://www.ebi.ac.uk/chembl/explore/compound/'+c['molecule_chembl_id'] if c else '')


def main():
    with ThreadPoolExecutor(3) as pool:
        blocks=pool.map(targets,rows(DIR/'condicoes.tsv','\t'))
        save(DIR/'alvos.csv',(r for block in blocks for r in block))
        ids=(DIR/'registros.txt').read_text().split()
        save(DIR/'ensaios.csv', pool.map(trials,sorted(set(ids))))
        substances=(BASE/'substancias/consultas.txt').read_text().splitlines()
        save(BASE/'substancias/identificadores.csv',pool.map(compound,substances))


if __name__=='__main__':
    main()
