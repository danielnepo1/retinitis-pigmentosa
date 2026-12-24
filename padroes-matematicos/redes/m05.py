"""M05. Proximidade na rede e dados clínicos agregados. Sem dados identificáveis."""
import csv
from collections import defaultdict, deque
from itertools import permutations
import numpy as np
from scipy.stats import rankdata, false_discovery_control
from fontes import HERE, ROOT, REP, SEED, read, save, source

PANEL={'H01':'NXNL1 BSG SLC2A1 TXNIP LDHB','H03':'NMNAT1 NMNAT2 SARM1',
       'H06':'NFE2L2 HMOX1 KEAP1 GPX4','M04':'HK2 PKM LDHA SLC6A6',
       'visual':'GNAT1 CNGA3 GRK1 GNGT1'}


def graph_input():
    with source('protein.info') as stream:
        ids={r['#string_protein_id']:r['preferred_name'] for r in csv.DictReader(stream,delimiter='\t')}
    names=defaultdict(list)
    for prot,gene in ids.items():
        names[gene].append(prot)
    symbols={g:p[0] for g,p in names.items() if len(p)==1}
    gr={400:defaultdict(set),700:defaultdict(set)}
    with source('protein.physical.links') as stream:
        assert next(stream).split()==['protein1','protein2','combined_score']
        for line in stream:
            a,b,score=line.split()
            if a>=b:continue
            for cut,adj in gr.items():
                if int(score)>=cut:
                    adj[a].add(b)
                    adj[b].add(a)
    return symbols,gr


def hops(adj,anchor):
    d={anchor:0}
    queue=deque([anchor])
    while queue:
        u=queue.popleft()
        for v in adj[u]:
            if v not in d:
                d[v]=d[u]+1
                queue.append(v)
    return d


def network():
    genes=[x for x in read(ROOT/'mecanismos/genes.csv') if x['relacao'].startswith('Disease-causing')]
    assert len(genes)==96
    symbols,graphs=graph_input()
    out=[]
    meta=[]
    for cut,adj in graphs.items():
        # A mesma componente principal da rede para todos os módulos.
        comp=hops(adj,symbols['STAT3'])
        assert len(comp)>len(adj)/2
        src={}
        for module,anchors in PANEL.items():
            routes=[(g,hops(adj,symbols[g])) for g in anchors.split() if symbols.get(g) in comp]
            present=' '.join(g for g,d in routes)
            omitted=' '.join(g for g in anchors.split() if g not in present.split())
            src[module]=routes
            meta.append(dict(corte=cut,modulo=module,ancoras=present,fora=omitted,
                             proteinas_com_ligacoes=len(adj),componente=len(comp),
                             arestas=sum(map(len,adj.values()))//2))
        for item in genes:
            gene=item['gene']
            p=symbols.get(gene)
            label=('sem símbolo unívoco' if not p else
                   'sem aresta nesse corte' if p not in adj else
                   'componente menor' if p not in comp else 'incluído')
            row=dict(corte=cut,gene=gene,grupo=item['grupo'],status=label,grau=len(adj.get(p,())))
            for module,routes in src.items():
                # Uma proteína não pode ser usada como sua própria âncora.
                vals=[1/t[p] for g,t in routes if p in comp and g!=gene]
                row[module]=round(float(np.mean(vals)),9) if vals else ''
            out.append(row)
    save('ancoras.csv',meta)
    save('distancias.csv',out)


def normalized(v):
    r=rankdata(v)
    norm=np.linalg.norm(r-r.mean())
    return (r-r.mean())/norm if norm>0 else np.full(len(v),np.nan)


def permtest(x,y,seed):
    a,b=normalized(x),normalized(y)
    observed=float(a@b)
    if not np.isfinite(observed):return '', '', 0
    n=len(a)
    if n<=8:
        idx=np.array(list(permutations(range(n))))
        null=np.sum(a[idx]*b,axis=1)
        p=float(np.mean(abs(null)>=abs(observed)-1e-12))
    else:
        rng=np.random.default_rng(seed)
        # Reembaralhar as posições independentemente em cada linha.
        idx=rng.permuted(np.broadcast_to(np.arange(n),(REP,n)),axis=1)
        null=np.sum(a[idx]*b,axis=1)
        p=(1+int(np.sum(abs(null)>=abs(observed)-1e-12)))/(REP+1)
    return observed,p,len(idx)


def leave_one_out(X,y):
    """Regressão ridge, penalidade fixa 1, intercepto livre. Treino sem o gene retido."""
    pred=np.empty(len(y))
    for i in range(len(y)):
        keep=np.arange(len(y))!=i
        avg=X[keep].mean(axis=0)
        sd=X[keep].std(axis=0)
        Z=(X-avg)/np.where(sd<1e-12,1,sd)
        m=y[keep].mean()
        beta=np.linalg.solve(Z[keep].T@Z[keep]+np.eye(X.shape[1]),Z[keep].T@(y[keep]-m))
        pred[i]=m+Z[i]@beta
    return pred


def analyse(nets,cohort):
    output=[]
    pred=[]
    for cut in ('400','700'):
        panel=[r for r in nets if r['corte']==cut and r['status']=='incluído']
        def evaluate(data,label,axis,outcome):
            valid=[r for r in data if r[axis]!='']
            x=np.array([float(r[axis]) for r in valid])
            y=np.array([outcome(r) for r in valid])
            rho,p,draws=permtest(x,y,SEED+len(output))
            record=dict(corte=cut,medida=label,modulo=axis,genes=len(x),rho=rho,p=p,
                        permutacoes=draws,q_bh='',mae_referencia_uv='',mae_rede_uv='',ganho_uv='')
            if label=='menor amplitude inicial' and len(x)>=10 and rho!='':
                baseline=np.array([[float(r['idade_anos']),np.log1p(float(r['grau']))] for r in valid])
                p0=leave_one_out(baseline,-y)
                p1=leave_one_out(np.column_stack([baseline,x]),-y)
                e0,e1=(float(np.mean(abs(u+y))) for u in (p0,p1))
                record.update(mae_referencia_uv=e0,mae_rede_uv=e1,ganho_uv=e0-e1)
                for i,r in enumerate(valid):
                    pred.append(dict(gene=r['gene'],corte=cut,modulo=axis,observado_uv=-y[i],
                                     referencia_uv=p0[i],rede_uv=p1[i]))
            output.append(record)
        evaluate(panel,'controle visual','visual',lambda r:int(r['grupo']=='Sinal luminoso'))
        subset=[dict(**item,**cohort[item['gene']]) for item in panel if item['gene'] in cohort]
        for axis in ('H01','H03','H06','M04'):
            evaluate(subset,'menor amplitude inicial',axis,lambda r:-float(r['erg_baseline_uv']))
            for key,label in [('queda_pct_ano','maior declínio anual'),('queda_antes_pct_ano','declínio histórico')]:
                sel=[r for r in subset if r[key]]
                if len(sel)>=3:evaluate(sel,label,axis,lambda r:float(r[key]))
    clinical=[r for r in output if r['p']!='' and r['modulo']!='visual']
    for r,q in zip(clinical,false_discovery_control([r['p'] for r in clinical])):r['q_bh']=float(q)
    return output,pred


def recompute():
    cohort={x['gene']:{k:v for k,v in x.items() if k!='gene'} for x in read(HERE/'coorte.csv')}
    return analyse(read(HERE/'distancias.csv'),cohort)


if __name__=='__main__':
    network()
    results,pred=recompute()
    save('associacoes.csv',results)
    save('predicao.csv',pred)
