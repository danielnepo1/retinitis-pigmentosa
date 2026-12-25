"""It extracts analyses of primary outcomes recorded with public results."""
from index import *
def main():
    out=[]
    medias=[]
    for t in ler('estudos'):
        if t['results']!='sim':continue
        n=t['nct']
        f=C/(n+'.json')
        if not f.exists():f.write_bytes(get('https://clinicaltrials.gov/api/v2/studies/'+n))
        a=json.loads(f.read_text())
        assert a['protocolSection']['statusModule']['lastUpdatePostDateStruct']['date']==t['updated'],n
        def line(i,item):
            return dict(nct=n,number=i,outcome=item.get('title',''),time=item.get('timeFrame',''),population_analyzed=item.get('populationDescription',''),unit=item.get('unitOfMeasure',''),measure=item.get('paramType',''),dispersion=item.get('dispersionType',''),url='https://clinicaltrials.gov/study/'+n+'?tab=results')
        for i,item in enumerate(a['resultsSection'].get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1):
            if item['type']!='PRIMARY':continue
            names={x['id']:x['title'] for x in item.get('groups',[])}
            for cl in item.get('classes',[]):
                for cat in cl.get('categories',[]):
                    for m in cat.get('measurements',[]):
                        k=m['groupId']
                        denom=cat.get('denoms') or cl.get('denoms') or item.get('denoms',[])
                        counts=lista(c['value']+' '+u['units'] for u in denom for c in u.get('counts',[]) if c['groupId']==k)
                        medias.append(dict(**line(i,item),classe=cl.get('title',''),category=cat.get('title',''),group=k,name_group=names.get(k,''),denominator=counts,value=m.get('value',''),variation=m.get('spread',''),inferior=m.get('lowerLimit',''),superior=m.get('upperLimit',''),note=m.get('comment','')))
            for j,r in enumerate(item.get('analyses') or [{}],1):
                out.append(dict(**line(i,item),analysis=j if r else '',groups=' | '.join(names.get(x,x) for x in r.get('groupIds',[])),method=r.get('statisticalMethod',''),estimator=r.get('paramType',''),value=r.get('paramValue',''),ic_pct=r.get('ciPctValue',''),ic_inf=r.get('ciLowerLimit',''),ic_sup=r.get('ciUpperLimit',''),p=r.get('pValue','').lstrip('='),comment_p=r.get('pValueComment','')))
    gravar('desfechos_primarios',out)
    gravar('valores_por_grupo',medias)
    print(len(out),'linhas',len({r['nct'] for r in out}),'estudos',len({(r['nct'],r['number']) for r in out}),'desfechos',len({r['nct'] for r in out if r['p']}),'with p')
if __name__=='__main__':main()
