"""H01: closed-bolus, dimensionless exploratory models; never a clinical predictor."""
from pathlib import Path
import csv, hashlib, json, platform
import numpy as np
import scipy
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'resultados/fase4/metabolismo'
SEED = 20261224
RANGES = {'G':(.1,2.), 'L':(.1,2.), 'Ntotal':(.2,2.), 'oxidized':(.2,.9),
          'vG':(.1,1.), 'vL':(.1,1.), 'vO':(.1,1.), 'demand':(.05,.5),
          'yield':(1.,3.), 'vR':(.01,.2)}
MODELS = ('M0','M1','M2','M3','M4')
SCENARIOS = ('nulo','substratos','NAD','combinado','capacidade')


def sample(n=256):
    rng=np.random.default_rng(SEED)
    return {k:rng.uniform(*bounds,n) for k,bounds in RANGES.items()}


def simulate(p, model='M3', scenario='nulo', dt=.02, duration=4.):
    if model not in MODELS or scenario not in SCENARIOS:
        raise ValueError('Modelo/cenário inválido')
    if dt<=0 or duration<=0 or abs(round(duration/dt)*dt-duration)>1e-10:
        raise ValueError('Passo deve dividir duração positiva')
    for k,(lo,hi) in RANGES.items():
        if k not in p or np.any(~np.isfinite(p[k])) or np.any(np.asarray(p[k])<0):
            raise ValueError('Parâmetro ausente, negativo ou não finito: '+k)
    if np.any(np.asarray(p['oxidized'])>1) or np.any(np.asarray(p['yield'])<=0):
        raise ValueError('Fração ou rendimento inválido')
    g,l=[np.asarray(p[k],dtype=float).copy() for k in ('G','L')]
    if scenario in ('substratos','combinado'):g*=2;l*=2
    total=np.asarray(p['Ntotal'])*(2 if scenario in ('NAD','combinado') else 1)
    n=total*p['oxidized'];h=total-n
    a=np.full_like(g,.4);d=1-a;py=np.full_like(g,.2);c=np.zeros_like(g)
    carbon0=2*g+l+py;used=np.zeros_like(g)
    capacity=2 if scenario=='capacidade' else 1
    redox=model in ('M2','M3','M4')
    substrate=model in ('M1','M3','M4')
    maximum=0.
    for _ in range(round(duration/dt)):
        if substrate:
            q=dt*p['vG']*g/(.3+g)*d
            if redox:q=np.minimum(q,n/2)
            q=np.minimum(np.minimum(q,g),d/2)
            g-=q;py+=2*q;d-=2*q;a+=2*q
            if redox:n-=2*q;h+=2*q
            q=dt*p['vL']*capacity*l/(.3+l)
            if redox:q=np.minimum(q,n)
            q=np.minimum(q,l);l-=q;py+=q
            if redox:n-=q;h+=q
            if redox:
                q=np.minimum(np.minimum(dt*p['vR']*py*h,py),h)
                py-=q;l+=q;h-=q;n+=q
        if model=='M0':
            q=np.minimum(dt*p['vO']*d,d);d-=q;a+=q
        else:
            q=dt*p['vO']*capacity*d
            if substrate:q*=py/(.3+py);q=np.minimum(q,py)
            if redox:q*=h/(.3+h);q=np.minimum(q,h)
            q=np.minimum(q,d/p['yield'])
            if substrate:py-=q;c+=q
            if redox:h-=q;n+=q
            d-=p['yield']*q;a+=p['yield']*q
        q=np.minimum(dt*p['demand']*a,a)
        a-=q;d+=q;used+=q
        errors=[np.max(abs(a+d-1))]
        if substrate:errors.append(np.max(abs(2*g+l+py+c-carbon0)))
        if redox:errors.append(np.max(abs(n+h-total)))
        maximum=max(maximum,*errors)
    states=dict(G=g,L=l,P=py,C=c,N=n,H=h,A=a,D=d)
    if min(float(np.min(x)) for x in states.values()) < -1e-12:
        raise ArithmeticError('Estado negativo')
    return dict(**states,used=used,balance_error=maximum)


def write(name, rows):
    rows=list(rows)
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)


def quantiles(x):
    lo,mid,hi=np.quantile(x,[.025,.5,.975])
    return dict(p025=float(lo),mediana=float(mid),p975=float(hi))


def synthetic():
    """Known generator, input-domain holdout. No biological observations."""
    grid=np.array([(g,l) for g in np.linspace(.1,2.,12) for l in np.linspace(.1,2.,8)])
    p={k:np.full(len(grid),(v[0]+v[1])/2) for k,v in RANGES.items()}
    p['G'],p['L']=grid.T
    truth=simulate(p,'M3')['A'];train=grid[:,0]<=1.
    X=np.column_stack([np.ones(len(grid)),grid]);coef=np.linalg.lstsq(X[train],truth[train],rcond=None)[0]
    preds={'M0_media':np.full(len(grid),truth[train].mean()),'M1_linear_substratos':X@coef,
           'M3_equacao_geradora':simulate(p,'M3')['A']}
    rows=[]
    for name,pred in preds.items():
        rows.append(dict(dados='sinteticos_M3',modelo=name,n_treino=int(train.sum()),n_holdout=int((~train).sum()),
                         mae_holdout=float(abs(pred[~train]-truth[~train]).mean())))
    constant=np.full(len(grid),.6)
    nullcoef=np.linalg.lstsq(X[train],constant[train],rcond=None)[0]
    for name,pred in [('M0_media',np.full(len(grid),constant[train].mean())),('M1_linear_substratos',X@nullcoef)]:
        rows.append(dict(dados='nulo_constante',modelo=name,n_treino=int(train.sum()),n_holdout=int((~train).sum()),
                         mae_holdout=float(abs(pred[~train]-constant[~train]).mean())))
    return rows


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=sample();summary=[];sensitivity=[];convergence=[];interactions=[]
    for model in MODELS:
        base=simulate(p,model)
        arms={s:simulate(p,model,s) for s in SCENARIOS}
        for scenario,out in arms.items():
            delta=out['A']-base['A']
            summary.append(dict(modelo=model,cenario=scenario,n=len(delta),**quantiles(delta),
                fracao_positiva=float(np.mean(delta>1e-10)),fracao_negativa=float(np.mean(delta< -1e-10)),
                A_mediana=float(np.median(out['A'])),ATP_consumido_mediana=float(np.median(out['used'])),
                erro_balanco=out['balance_error']))
        interaction=arms['combinado']['A']-arms['substratos']['A']-arms['NAD']['A']+base['A']
        interactions.append(dict(modelo=model,**quantiles(interaction)))
        for key,values in p.items():
            rho=spearmanr(values,base['A']).statistic
            sensitivity.append(dict(modelo=model,parametro=key,rho=float(rho) if np.isfinite(rho) else '',
                                    estatistica='Spearman global; distribuição assumida'))
        fine=simulate(p,model,dt=.01)
        convergence.append(dict(modelo=model,dt_grosso=.02,dt_fino=.01,
                               max_diferenca_A=float(np.max(abs(fine['A']-base['A']))),
                               max_diferenca_consumo=float(np.max(abs(fine['used']-base['used'])))))
    write('cenarios.csv',summary);write('sensibilidade_global.csv',sensitivity)
    write('convergencia.csv',convergence);write('interacoes.csv',interactions)
    write('holdout_sintetico.csv',synthetic())
    # One endpoint from one bolus: finite-difference map cannot identify ten rates/pools.
    center={k:np.array([(v[0]+v[1])/2]) for k,v in RANGES.items()}
    jac=[]
    for k in RANGES:
        plus={j:v.copy() for j,v in center.items()};minus={j:v.copy() for j,v in center.items()}
        eps=1e-5;plus[k]+=eps;minus[k]-=eps
        jac.append(float((simulate(plus)['A'][0]-simulate(minus)['A'][0])/(2*eps)))
    write('identificabilidade.csv',[dict(observaveis=1,parametros=len(RANGES),
        posto_jacobiano=int(np.linalg.matrix_rank(np.array(jac)[None,:])),
        interpretacao='A final isolado não identifica parâmetros; análise estrutural local sintética',
        confundimento='capacidade multiplica vL/vO; equivalência exata ao reescalar essas taxas')])
    write('parametros.csv',[dict(parametro=k,inferior=v[0],superior=v[1],unidade='normalizada / tau quando taxa',
          classe='assumido; fisiologicamente não identificável',proveniencia='docs/fase4/PROTOCOLOS/METABOLISMO.md') for k,v in RANGES.items()])
    manifest=dict(seed=SEED,n=256,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
          script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          fontes_sha256=hashlib.sha256((ROOT/'manifests/fase4/metabolismo_fontes.csv').read_bytes()).hexdigest(),
          comando='python3 scripts/fase4/metabolismo.py',dados='cenários assumidos; sem ajuste biológico',
          protocolo_sha256=hashlib.sha256((ROOT/'docs/fase4/PROTOCOLOS/METABOLISMO.md').read_bytes()).hexdigest(),
          arquivos={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(OUT.glob('*.csv'))})
    target=ROOT/'manifests/fase4/metabolismo_execucao.json';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'modelos':len(MODELS),'cenarios':len(summary),'max_erro_balanco':max(r['erro_balanco'] for r in summary),
                      'max_diferenca_dt':max(r['max_diferenca_A'] for r in convergence)},ensure_ascii=False))

if __name__=='__main__':main()
