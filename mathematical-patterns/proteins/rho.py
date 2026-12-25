"""Retrospective analysis of the effects measured in human RHO. No individual clinical data."""
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path
import urllib.request

import numpy as np
from scipy.sparse import csr_matrix
from scipy.spatial.distance import cdist
from scipy.stats import false_discovery_control, rankdata, spearmanr

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parents[2] / "rhocache"
SEED = 170401
PERMUTATIONS = 100_000
BOOT = 10_000
AA = 'ARNDCQEGHILKMFPSTWYV'
ABBR = dict(zip('ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL'.split(), AA))
# UniProt P08100 v250, lengths of external alternate regions, membrane and cytosol.
ENDS = [36, 61, 73, 96, 110, 133, 152, 173, 202, 224, 252, 274, 284, 309, 348]
REGIONS = np.searchsorted(ENDS, np.arange(1, 349))
TYPES = np.array(['Externo', 'Membrana', 'Citoplasma', 'Membrana'])[REGIONS % 4]


def read_input():
    CACHE.mkdir(exist_ok=True, parents=True)
    with (ROOT / 'sources.tsv').open() as f:
        for meta in csv.DictReader(f, delimiter='\t'):
            path = CACHE / meta['file']
            if not path.exists():
                with urllib.request.urlopen(meta['url'], timeout=120) as r:
                    data = r.read()
                if hashlib.sha256(data).hexdigest() != meta['sha256']:
                    raise ValueError(f"Revisar atualização de {path.name}")
                path.write_bytes(data)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == meta['sha256'], path.name


def write_csv(name, data):
    with (ROOT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        for row in data:
            w.writerow({k: round(float(v), 8) if isinstance(v, (float, np.floating)) else v for k,v in row.items()})


def chemistry():
    text = (CACHE/'AAindex2').read_text(encoding='latin1').split('H GRAR740104\n')[1].split('//')[0]
    header, *lower = text[text.index('M rows'):].strip().splitlines()
    assert AA in header and len(lower) == 20
    dist = np.zeros((20,20))
    for i, line in enumerate(lower):
        dist[i,:i+1] = list(map(float,line.split()))
    dist += dist.T.copy()
    text = (CACHE/'AAindex1').read_text(encoding='latin1').split('H KYTJ820101\n')[1].split('//')[0]
    header, *lines = text[text.index('\nI '):].strip().splitlines()
    tags = header.split()[1:]
    assert ''.join(t[i] for i in (0,2) for t in tags) == AA
    hydro = np.array(' '.join(lines).split(), float)
    charge = np.array([int(a in 'KR') - int(a in 'DE') for a in AA])
    assert dist[0,1]==112 and hydro[0]==1.8
    return dist, hydro, charge


def scores():
    with (CACHE/'supplementary-table-1.csv').open() as f:
        table = [r for r in csv.DictReader(f) if r['consequence']=='missense']
    table.sort(key=lambda r: (int(r['protein'][1:-1]),r['protein'][-1]))
    ids = [r['protein'] for r in table]
    assert len(ids)==len(set(ids))==6612
    seq = ''.join(ids[j][0] for j in range(0,len(ids),19))
    expected = {a+str(i)+b for i,a in enumerate(seq,1) for b in AA if b!=a}
    assert set(ids)==expected
    def get(col):
        return np.array([float(t[col]) if t[col] else np.nan for t in table])
    y = get('composite_score')
    assert np.isfinite(y).all()
    with (CACHE/'Roushar_McKee_2022.csv').open() as f:
        values = list(csv.DictReader(f))
        col = next(k for k in values[0] if '(Apo) Mean' in k)
        ext = {r['Mutation']:float(r[col]) for r in values}
    assert set(ext)-expected == {'del N73','T160T','del I255','del C264'}
    pdf = {}
    for line in pdf_lines('Roushar.pdf'):
        m = re.match(r'^\s*([A-Z][0-9]+[A-Z])\s+.*?([0-9]+)\s*±',line)
        if m:
            pdf[m[1]]=float(m[2])
    assert all(pdf[k]==ext[k] for k in set(ids)&ext.keys())
    external = np.array([ext.get(k,np.nan) for k in ids])
    assert np.isfinite(external).sum()==119
    wt = np.array([AA.index(k[0]) for k in ids])
    mut = np.array([AA.index(k[-1]) for k in ids])
    partial = np.isfinite(get('Octant_mean')) & np.isfinite(get('MEE_mean'))
    return seq, wt, mut, y, external, table, partial


def graph(seq, name, threshold=10.):
    xyz = np.full((348,3),np.nan)
    for line in (CACHE/name).read_text().splitlines():
        if not (line.startswith('ATOM') and line[12:16].strip()=='CA' and line[21]=='A'):
            continue
        i = int(line[22:26])-1
        if not 0<=i<len(seq) or ABBR[line[17:20]]!=seq[i]:
            continue
        if name=='RHO.pdb' and float(line[60:66])<70:
            continue
        xyz[i] = [float(line[a:a+8]) for a in [30,38,46]]
    valid = np.isfinite(xyz).all(axis=1)
    # The beginning of translation may have a distinct effect from the other substitutions.
    valid[0] = False
    d = cdist(xyz[valid],xyz[valid])
    indices = np.flatnonzero(valid)
    far = np.abs(indices[:,None]-indices[None,:])>6
    edges = (d<=threshold) & far
    assert np.all(edges==edges.T) and not np.any(np.diag(edges))
    return valid, edges


def strata(seq,valid,local=False):
    # Permutation of whole positions within the same amino acid and topological type.
    labels=REGIONS if local else TYPES
    keys = np.array([a+str(typ) for a,typ in zip(seq,labels)])[valid]
    return [np.flatnonzero(keys==k) for k in np.unique(keys)]


def center(x,groups):
    z = x.astype(float).copy()
    for g in groups:
        z[g] -= z[g].mean()
    return z


def evaluate(valid,edges,seq,y,grantham,key,permute,local=False):
    # Penalty for position = difference of trafficking between extremes of chemical distance.
    matrix = y.reshape(-1,19)[valid]
    G = grantham.reshape(-1,19)[valid]
    order = np.sort(G,axis=1)
    low = G<=order[:,[4]]
    high = G>=order[:,[-5]]
    penalty = (matrix*low).sum(axis=1)/low.sum(axis=1)-(matrix*high).sum(axis=1)/high.sum(axis=1)
    groups = strata(seq,valid,local)
    degree = edges.sum(axis=1)
    graph_sparse = csr_matrix(edges.astype(float))
    def normalized(v):
        z = center(v,groups)
        return z/np.linalg.norm(z)
    delta = normalized(penalty)
    density = normalized(degree)
    traffic = normalized(matrix.mean(axis=1))
    const = valid.sum()/edges.sum()
    def stats(ids):
        t = traffic[ids]
        return np.column_stack([delta[ids] @ density, const*(t * (graph_sparse @ t.T).T).sum(axis=1)])
    real = stats(np.arange(valid.sum())[None,:])[0]
    out = [dict(structure=key,metric=m,positions=valid.sum(),pairs=edges.sum()//2,
                positions_permutable=sum(len(g) for g in groups if len(g)>1),
                estimate=score,mean_null='',p_bilateral='',q_bh='',permutations=0)
           for m,score in zip(['Contatos e penalidade química','I de Moran do tráfego'],real)]
    if permute:
        # Matrix of random indices in each stratum without changing the chemical composition.
        rng = np.random.default_rng(SEED+int(key=='5W0P'))
        null = np.empty((PERMUTATIONS,2))
        block = 500
        for i in range(0,PERMUTATIONS,block):
            ids = np.empty((block,len(traffic)),np.int64)
            for g in groups:
                ids[:,g] = rng.permuted(np.broadcast_to(g,(block,len(g))),axis=1)
            null[i:i+block] = stats(ids)
        for j,k in enumerate(out):
            less = np.sum(null[:,j]<=real[j])
            greater = np.sum(null[:,j]>=real[j])
            k.update(p_bilateral=min(1.,2*(1+min(less,greater))/(1+PERMUTATIONS)),
                     mean_null=null[:,j].mean(),permutations=PERMUTATIONS)
    return out


def predict(X,y,train,test):
    # The scale is defined only in training.
    avg = X[train].mean(axis=0)
    sd = X[train].std(axis=0)
    scaled = (X-avg)/np.where(sd>1e-8,sd,1.)
    trainX = scaled[train]
    center_y = y[train].mean()
    beta = np.linalg.solve(trainX.T @ trainX+np.eye(X.shape[1]),trainX.T @ (y[train]-center_y))
    return scaled[test] @ beta+center_y


def design(wt,mut,degree):
    dist,hydro,charge = chemistry()
    chem = np.column_stack((dist[wt,mut],np.abs(hydro[wt]-hydro[mut]), np.abs(charge[wt]-charge[mut])))
    aa = np.column_stack((np.eye(20)[wt],np.eye(20)[mut]))
    typ = np.repeat(np.eye(3)[np.unique(TYPES,return_inverse=True)[1]],19,axis=0)
    base = np.column_stack([aa,typ,chem]+[chem*typ[:,[i]] for i in range(3)])
    count = np.repeat(degree,19)[:,None]
    aug = np.column_stack((base,count,chem*count))
    return base,aug


def corr(a,b):
    return spearmanr(a,b).statistic


def delta_interval(site,a,b,target):
    """It resamples entire positions, including when there is more than one exchange per position."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(site==i) for i in np.unique(site)]
    indices = rng.integers(0,len(groups),size=(BOOT,len(groups)))
    values = []
    # The number of variants varies in each resample.
    for sub in indices:
        picks = np.concatenate([groups[i] for i in sub])
        ranks = rankdata(np.vstack((a[picks],b[picks],target[picks])),axis=1)
        coeff = np.corrcoef(ranks)
        values.append(coeff[1,2]-coeff[0,2])
    return np.quantile(values,[.025,.975])


def validation(valid,edges,wt,mut,y,external,key):
    deg = np.zeros(len(valid))
    deg[valid] = edges.sum(axis=1)
    designs = design(wt,mut,deg)
    site = np.repeat(np.arange(len(valid)),19)
    use = valid[site]
    observed = np.isfinite(external)
    # Delete from the training all substitutions of the positions found in the second study.
    train_ext = use & ~np.isin(site,site[observed])
    test_ext = use & observed
    cv_out = []
    for X in designs:
        cv = np.full(len(site),np.nan)
        for seg in np.unique(REGIONS):
            test = use & (REGIONS[site]==seg)
            if test.any():
                cv[test] = predict(X,y,use & ~test,test)
        assert np.isfinite(cv[use]).all()
        cv_out.append((cv[use],predict(X,y,train_ext,test_ext)))
    output = []
    for j,(label,test,target) in enumerate([('Segmentos omitidos',use,y[use]),
                                             ('Roushar 2022',test_ext,external[test_ext])]):
        a,b = [t[j] for t in cv_out]
        c1,c2 = corr(a,target),corr(b,target)
        lo,hi = delta_interval(site[test],a,b,target) if j else ('','')
        output.append(dict(structure=key,evaluation=label,n_substitutions=test.sum(),n_positions=len(set(site[test])),
                           rho_base=c1,rho_structure=c2,delta_rho=c2-c1,ic025=lo,ic975=hi,
                           mae_base=np.abs(target-a).mean() if j==0 else '',
                           mae_structure=np.abs(target-b).mean() if j==0 else ''))
    return output


def pdf_lines(file):
    return subprocess.check_output(['pdftotext','-layout',str(CACHE/file),'-']).decode().splitlines()


def stress():
    with (CACHE/'DMS_er_stress_basal_model_results_Fig4.tsv').open() as f:
        items={}
        for r in csv.DictReader(f,delimiter='\t'):
            key=r['wt_aa']
            row=(float(r['composite_score']),float(r['log2_normalized_ERstress']))
            assert key not in items or items[key]==row
            items[key]=row
    assert len(items)==38
    return corr(*np.array(list(items.values())).T)


def energetic(table,y):
    # McKee's S1 table. Energy scores are published without new molecular predictions.
    rows = [line.split() for line in pdf_lines('McKee.pdf') if
            re.match(r'^\s*[A-Z]\s+[0-9]+\s+[A-Z]\s',line)]
    assert len(rows)==700 and all(len(r)==10 for r in rows)
    rows=[r for r in rows if r[0]!=r[2]]
    assert len(rows)==len({tuple(r[:3]) for r in rows})==660
    idx={t['protein']:i for i,t in enumerate(table)}
    surface=np.array([y[idx[''.join(r[:3])]] for r in rows])
    marks=np.array([int(r[1]) for r in rows])
    ratio=np.array([float(r[3]) for r in rows])
    ddg=np.array([float(r[5]) for r in rows])
    assert np.isfinite(ddg).all() and np.isfinite(ratio).all()
    out=[]
    for label,lo,hi in [('TM2',74,97),('TM7',287,309)]:
        take=(marks>=lo)&(marks<=hi)
        base=surface[take]
        pos=marks[take]
        effect=ratio[take]
        energy=ddg[take]
        pred=[]
        for model in [np.column_stack((base,base**2)),np.column_stack((base,base**2,energy))]:
            vals=np.empty(len(base))
            for k in np.unique(pos):
                vals[pos==k]=predict(model,effect,pos!=k,pos==k)
            pred.append(vals)
        a,b=pred
        c1,c2=corr(a,effect),corr(b,effect)
        l,u=delta_interval(pos,a,b,effect)
        out.append(dict(segment=label,n_substitutions=len(pos),n_positions=len(set(pos)),
                        rho_energy_trafficking=corr(energy,base),rho_base=c1,rho_plus_energy=c2,
                        delta_rho=c2-c1,ic025=l,ic975=u,
                        mae_base=np.abs(effect-a).mean(),mae_plus_energy=np.abs(effect-b).mean()))
    assert sum(v['n_substitutions'] for v in out)==660
    write_csv('energy.csv',out)


def main():
    read_input()
    seq,wt,mut,y,external,table,partial=scores()
    distance=chemistry()[0][wt,mut]
    domains=[]
    for label in ('Externo','Membrana','Citoplasma','Todos'):
        idx = np.repeat(TYPES==label,19) if label!='Todos' else np.ones(len(y),bool)
        domains.append(dict(region=label,n_substitutions=idx.sum(),n_positions=idx.sum()//19,
                            mean_trafficking=y[idx].mean(),below_070=(y[idx]<.7).sum(),
                            below_050=(y[idx]<.5).sum(),both_methods=(partial&idx).sum()))
    write_csv('regions.csv',domains)
    tests,perf,local=[],[],[]
    for name,label in [('RHO.pdb','AlphaFold v6'),('5W0P.pdb','5W0P')]:
        valid,edges=graph(seq,name)
        tests.extend(evaluate(valid,edges,seq,y,distance,label,True))
        local.extend(evaluate(valid,edges,seq,y,distance,label,True,local=True))
        perf.extend(validation(valid,edges,wt,mut,y,external,label))
        for cutoff in (8,12):
            valid,edges=graph(seq,name,cutoff)
            tests.extend(evaluate(valid,edges,seq,y,distance,label+f' · {cutoff} Å',False))
    prob=[t for t in tests if t['permutations']]
    for t,q in zip(prob,false_discovery_control([r['p_bilateral'] for r in prob])):
        t['q_bh']=q
    for t,q in zip(local,false_discovery_control([r['p_bilateral'] for r in local])):
        t['q_bh']=q
    write_csv('segments.csv',local)
    energetic(table,y)
    write_csv('contacts.csv',tests)
    write_csv('validation.csv',perf)
    controls=[]
    for col,value,label in [('ClinVar_one_star_in_same_pos_aa','Pathogenic','ClinVar P'),
                            ('ClinVar_one_star_in_same_pos_aa','Benign','ClinVar B'),
                            ('legacy class by exact pos_aa','1','Classe 1'),
                            ('legacy class by exact pos_aa','2','Classe 2')]:
        g=np.array([t[col]==value for t in table])
        controls.append(dict(criterion=label,n=g.sum(),below_070=(y[g]<.7).sum(),
                             a_from_070=(y[g]>=.7).sum()))
    write_csv('controls.csv',controls)
    ext=np.isfinite(external)
    summary={
        'gene':'RHO','hypothesis':'H04','padrao':'M03','substitutions':len(y),'positions':len(seq),
        'duas_medidas':int(partial.sum()),'trocas_externas':int(ext.sum()),
        'rho_entre_estudos':round(float(corr(y[ext],external[ext])),6),
        'pearson_entre_estudos':round(float(np.corrcoef(y[ext],external[ext])[0,1]),6),
        'pearson_log10_entre_estudos':round(float(np.corrcoef(y[ext],np.log10(external[ext]))[0,1]),6),
        'rho_estresse_trafego':round(float(stress()),6),'n_estresse':38,
        'clinvar_p':int(controls[0]['n']),'clinvar_p_com_escore_ge_070':int(controls[0]['a_from_070']),
        'permutacoes_por_estrutura':PERMUTATIONS,'bootstrap_externo':BOOT,'seed':SEED}
    (ROOT/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(summary)


if __name__=='__main__':
    main()
