"""Extrai análises de desfechos primários registradas com resultados públicos."""
from indexar import *
def main():
    out=[]
    medias=[]
    for t in ler('estudos'):
        if t['resultados']!='sim':continue
        n=t['nct']
        f=C/(n+'.json')
        if not f.exists():f.write_bytes(get('https://clinicaltrials.gov/api/v2/studies/'+n))
        a=json.loads(f.read_text())
        assert a['protocolSection']['statusModule']['lastUpdatePostDateStruct']['date']==t['atualizado'],n
        def linha(i,item):
            return dict(nct=n,numero=i,desfecho=item.get('title',''),tempo=item.get('timeFrame',''),populacao_analisada=item.get('populationDescription',''),unidade=item.get('unitOfMeasure',''),medida=item.get('paramType',''),dispersao=item.get('dispersionType',''),url='https://clinicaltrials.gov/study/'+n+'?tab=results')
        for i,item in enumerate(a['resultsSection'].get('outcomeMeasuresModule',{}).get('outcomeMeasures',[]),1):
            if item['type']!='PRIMARY':continue
            names={x['id']:x['title'] for x in item.get('groups',[])}
            for cl in item.get('classes',[]):
                for cat in cl.get('categories',[]):
                    for m in cat.get('measurements',[]):
                        k=m['groupId']
                        denom=cat.get('denoms') or cl.get('denoms') or item.get('denoms',[])
                        counts=lista(c['value']+' '+u['units'] for u in denom for c in u.get('counts',[]) if c['groupId']==k)
                        medias.append(dict(**linha(i,item),classe=cl.get('title',''),categoria=cat.get('title',''),grupo=k,nome_grupo=names.get(k,''),denominador=counts,valor=m.get('value',''),variacao=m.get('spread',''),inferior=m.get('lowerLimit',''),superior=m.get('upperLimit',''),nota=m.get('comment','')))
            for j,r in enumerate(item.get('analyses') or [{}],1):
                out.append(dict(**linha(i,item),analise=j if r else '',grupos=' | '.join(names.get(x,x) for x in r.get('groupIds',[])),metodo=r.get('statisticalMethod',''),estimador=r.get('paramType',''),valor=r.get('paramValue',''),ic_pct=r.get('ciPctValue',''),ic_inf=r.get('ciLowerLimit',''),ic_sup=r.get('ciUpperLimit',''),p=r.get('pValue','').lstrip('='),comentario_p=r.get('pValueComment','')))
    gravar('desfechos_primarios',out)
    gravar('valores_por_grupo',medias)
    print(len(out),'linhas',len({r['nct'] for r in out}),'estudos',len({(r['nct'],r['numero']) for r in out}),'desfechos',len({r['nct'] for r in out if r['p']}),'com p')
if __name__=='__main__':main()
