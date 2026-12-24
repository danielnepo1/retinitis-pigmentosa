"""Projeções em unidades observadas e verificação de direção em controles conhecidos."""
import numpy as np
from scipy.stats import truncnorm, beta
from modelo import HERE, SEED, ler, salvar

N=100000


def historia():
    rng=np.random.default_rng(SEED+2)
    for r in ler(HERE/'taxas.csv'):
        taxa=float(r['perda_anual_pct'])/100
        if r['ic_inf_pct']:
            se=(float(r['ic_sup_pct'])-float(r['ic_inf_pct']))/(2*1.96*100)
            t=truncnorm.rvs(-taxa/se,(1-taxa)/se,loc=taxa,scale=se,size=N,random_state=rng)
        else:
            t=np.array([taxa])
        for ano in (1,4,5,10,20):
            # A meta de cinco pontos em uma escala normalizada para 100 é hipotética.
            referencia=100*(1-t)**ano
            preservado25=100*(1-t)**(.75*ano)-referencia
            possivel=referencia<=95
            minimo=1-np.log((referencia[possivel]+5)/100)/np.log(referencia[possivel]/100)
            def intervalo(arr):
                if len(arr)==0:return '','',''
                p,q,u=np.quantile(arr,[.025,.5,.975])
                return (q,p,u) if len(arr)>1 else (q,'','')
            ganho,g_inf,g_sup=intervalo(preservado25)
            limite,l_inf,l_sup=intervalo(100*minimo)
            yield dict(pmid=r['pmid'],gene=r['gene'],medida=r['medida'],recorte=r['recorte'],
                       ano=ano,n=len(t),referencia=np.median(referencia),ganho25=ganho,
                       ganho25_p025=g_inf,ganho25_p975=g_sup,fracao_meta_viavel=possivel.mean(),
                       reducao_min_pct=limite,min_p025=l_inf,min_p975=l_sup)


def validar_contrastes():
    # Reproduz a interpretação do sinal dos ICs, sem converter unidades entre estudos.
    dados=ler(HERE.parent/'dados/desfechos_primarios.csv')
    jc=[r for r in dados if r['nct']=='NCT03073733']
    estimativas=[('RPE65','NCT00999609','níveis de iluminação',1.6,.72,2.41),
                 ('Valproato','NCT01233609','graus quadrados',-150.43,-290.5,-10.03)]
    for i,r in enumerate(jc,1):
        estimativas.append((f'jCell {i}',r['nct'],'letras',float(r['valor']),
                            float(r['ic_inf']),float(r['ic_sup'])))
    for nome,nct,unidade,v,inf,sup in estimativas:
        sd=(sup-inf)/(2*1.96)
        yield dict(controle=nome,nct=nct,unidade=unidade,estimativa=v,ic_inf=inf,ic_sup=sup,
                   categoria='favorável' if inf>0 else ('desfavorável' if sup<0 else 'inconclusivo'),
                   normal_p025=v-1.96*sd,normal_p975=v+1.96*sd)
    # Contraste bruto bayesiano a partir dos números de respondedores de XIRIUS.
    # Os intervalos oficiais dos demais controles são mantidos separados.
    x=[r for r in ler(HERE.parent/'dados/valores_por_grupo.csv')
       if r['nct']=='NCT03116113' and r['numero']=='3']
    rng=np.random.default_rng(SEED+3)
    post=[]
    for grupo in x:
        n=int(grupo['denominador'].split()[0])
        k=round(float(grupo['valor'])*n/100)
        assert round(k*100/n,1)==float(grupo['valor'])
        post.append(rng.beta(k+.5,n-k+.5,size=N))
    for i in (1,2):
        a,b,c=np.quantile((post[i]-post[0])*100,[.025,.5,.975])
        yield dict(controle=f'XIRIUS {i}',nct='NCT03116113',unidade='pontos percentuais',
                   estimativa=b,ic_inf='',ic_sup='',categoria='inconclusivo' if a<=0<=c else 'rever',
                   normal_p025='',normal_p975='',beta_p025=a,beta_p975=c)


def series():
    # Os cortes do mesmo estudo não são réplicas.
    for hid,pm,desfecho,k,n in [
        ('H09',38065067,'Enxerto estável por dois anos',2,2),
        ('H09',38065067,'Evento adverso grave no seguimento',0,2),
        ('H10',42842903,'Maior sensibilidade à luz',7,10),
        ('H10',42842903,'Limiar funcional pós-hoc',6,10),
        ('H10',42842903,'Algum evento adverso ocular',9,10)]:
        # Intervalos binomiais de Clopper-Pearson para as séries, não efeitos de tratamento.
        lo=beta.ppf(.025,k,n-k+1) if k else 0.
        hi=beta.ppf(.975,k+1,n-k) if k<n else 1.
        yield dict(id=hid,pmid=pm,desfecho=desfecho,k=k,n=n,proporcao=k/n,ic_inf=lo,ic_sup=hi)


if __name__=='__main__':
    salvar('projecoes.csv',list(historia()))
    ctrl=[{'beta_p025':'','beta_p975':'',**r} for r in validar_contrastes()]
    salvar('controles.csv',ctrl)
    salvar('series.csv',list(series()))
