"""Phase 4 RNA: bold public-data audit and descriptive, pool-aware analysis.

Run --pilot before --run. No cell-level inferential tests or raw-data publication.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, io, json, os, re, time, urllib.request
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.io import mmread

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/phase4/rna'
MAN = ROOT / 'manifests/phase4'
CACHE = Path(os.environ.get('RNA_CACHE', str(ROOT.parent/'scratch/rna'))).resolve()
CACHE_ROOT = Path(os.environ.get('RP_CACHE_ROOT', str(CACHE.parent))).resolve()
MODULES = {
 'metabolism':'BSG SLC2A1 TXNIP NXNL1 HK2 PKM LDHA LDHB SLC6A6'.split(),
 'estresse_oxidativo':'NFE2L2 KEAP1 SOD1 SOD2 CAT GPX1 HMOX1'.split(),
 'glia':'GLUL RLBP1 GFAP AQP4 SOX9 CLRN1'.split(),
 'fototransducao':'ARR3 GNAT2 CNGB3 PDE6C RHO GNAT1 PDE6B SAG'.split(),
 'inflamacao':'STAT3 IL6 TNF CCL2 NFKB1 RELA'.split(),
}
MARKERS = {
 'Bastonetes':'NRL GNAT1 GNGT1'.split(), 'Cones':'ARR3 GNAT2 GUCA1C'.split(),
 'Glia_de_Muller':'RLBP1 GLUL SLC1A3'.split(), 'Ganglionares':'SNCG POU4F2 ISL1'.split(),
 'Bipolares':'VSX1 GRIK1 TRPM1'.split(), 'Amacrinas':'GAD1 GAD2 TFAP2A'.split(),
 'Horizontais':'ONECUT1 ONECUT2 LHX1'.split(), 'Progenitores':'VSX2 SOX2 MKI67'.split(),
}
SC = [('GSM9234020','d85_wt',85,'WT','WTSIi004-A'),
      ('GSM9234021','d85_mut',85,'MUT','UNEWi004-A'),
      ('GSM9234022','d285_wt',285,'WT','WTSIi004-A'),
      ('GSM9234023','d285_mut',285,'MUT','UNEWi004-A')]
SOURCES=[]


def rows(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def save(path, records, fields=None):
    records=list(records);path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fields=fields or list(records[0])
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(records)


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def source(id,author,version,access,license,file,sha,transform,finding,url):
    SOURCES.append(dict(id=id,author=author,version=version,access=access,license=license,
                        file=file,sha256=sha,transformation=transform,finding=finding,url=url))


def obtain(name,url,expected=None,limit=60000000,author='Depositantes GEO',version='GEO snapshot 2026-12-24',license='GEO publico; artigo CC BY 4.0; licenca de dados nao explicita'):
    path=CACHE/name
    if expected is None:
        for manifest in [MAN/'rna_sha256.csv', MAN/'rna_sources.csv', MAN/'rna_sources_pilot.csv']:
            if manifest.exists():
                previous=next((r for r in rows(manifest) if r['id']==name),None)
                if previous:
                    expected=previous['sha256'];break
    candidates=[path,CACHE_ROOT/'redescache'/name,
                CACHE_ROOT/'fase2cache/geo'/name,
                CACHE_ROOT/'fase2cache'/name]
    for p in candidates:
        if p.exists() and (not expected or digest(p)==expected):path=p;break
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(url,timeout=60) as r:
            n=int(r.headers.get('Content-Length','0'))
            if n>limit:raise ValueError(f'Arquivo excede teto: {name}: {n}')
            total=0
            with path.with_suffix(path.suffix+'.part').open('wb') as f:
                while b:=r.read(1024*1024):
                    total+=len(b)
                    if total>limit:raise ValueError("Download Ceiling exceeded")
                    f.write(b)
            path.with_suffix(path.suffix+'.part').replace(path)
    sha=digest(path)
    if expected and sha!=expected:raise ValueError('SHA-256 divergente: '+name)
    source(name,author,version,'publico',license,'cache:'+name,sha,'leitura; sem redistribuir fonte','bytes='+str(path.stat().st_size),url)
    return path


def metadata():
    urls={g:f'https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={g}&targ=self&form=text&view=full'
          for g in ['GSE307923','GSE148300','GSE206529','GSE327431','GSE271751','GSE283720']+[s[0] for s in SC]}
    urls.update(figshare_v5='https://api.figshare.com/v2/articles/26240633/versions/5',
                datacite_v5='https://api.datacite.org/dois/10.6084/m9.figshare.26240633.v5',
                prpf31_filelist='https://ftp.ncbi.nlm.nih.gov/geo/series/GSE307nnn/GSE307923/suppl/filelist.txt',
                rpgr_ena='https://www.ebi.ac.uk/ena/portal/api/filereport?accession=SRP535874&result=read_run&fields=run_accession,sample_accession,sample_title,experiment_title,library_strategy,fastq_bytes&format=tsv',
                atlas_A='https://api.cellxgene.cziscience.com/curation/v1/collections/1a486c4c-c115-4721-8c9f-f9f096e10857',
                atlas_B='https://api.cellxgene.cziscience.com/curation/v1/collections/1d1c7275-476a-49e2-9022-ad1b1c793594')
    for k,u in urls.items():obtain(k+'.metadata',u,limit=2000000,license='metadados publicos; fonte consultada')
    f=json.loads((CACHE/'figshare_v5.metadata').read_text())
    d=json.loads((CACHE/'datacite_v5.metadata').read_text())['data']['attributes']
    save(OUT/'access.csv',[
     dict(id='PRPF31_sc',access='publico',license='artigo CC BY 4.0; GEO sem licenca propria explicita',bytes=150046720,decision='piloto e 4 matrizes; sem FASTQ',unit='4 pools; 1 linhagem por condicao'),
     dict(id='RPGR',access='publico',license=d['rightsList'][0]['rights'],bytes=sum(x['size'] for x in f['files']),decision='metadados; RDS 1.48 GB e FASTQ excluidos por custo',unit='8 bibliotecas; 2 BioSamples; 1 linhagem por condicao'),
     dict(id='atlas_saudaveis',access='publico',license='artigos CC BY 4.0; conferir termos CELLxGENE',bytes=sum(int(x['bytes']) for x in rows(ROOT/'gene-expression/matrices.csv')),decision='resumos publicados; sem baixar H5AD',unit='doadores x classe; 3 e 7 doadores')])
    return urls


def sc_paths(sample):
    gsm,name,*_=sample;base=f'https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM9234nnn/{gsm}/suppl/'
    gene=f'{gsm}_{name}.scRNA.genes.tsv.gz';matrix=f'{gsm}_{name}.scRNA.matrix.mtx.gz'
    return obtain(gene,base+gene,author='Bellapianta et al.'),obtain(matrix,base+matrix,author='Bellapianta et al.')


def load_sc(sample):
    gp,mp=sc_paths(sample)
    with gzip.open(gp,'rt') as f:features=[r.rstrip('\n').split('\t') for r in f]
    with gzip.open(mp,'rb') as f:x=mmread(f).tocsr()
    if x.shape[0]!=len(features):raise ValueError("Dimension of divergent genes")
    if not np.all(np.isfinite(x.data)) or np.any(x.data<0) or np.any(x.data!=np.floor(x.data)):
        raise ValueError("Invalid counts")
    x.sum_duplicates();x.eliminate_zeros()
    return features,x


def cpm(values,library):
    values=np.asarray(values,dtype=float);library=np.asarray(library,dtype=float)
    if not np.all(np.isfinite(values)) or not np.all(np.isfinite(library)) or np.any(values<0) or np.any(library<=0):raise ValueError("CPM requires non-negative counts and positive library")
    return 1e6*values/library


def classify(values,symbols):
    """Cells x marker genes. Explicit abstention, never consult CLRN1/STAT3."""
    idx={g:i for i,g in enumerate(symbols)};scores=[];det=[]
    for gs in MARKERS.values():
        cols=[idx[g] for g in gs if g in idx]
        a=values[:,cols] if cols else np.zeros((len(values),1))
        scores.append(np.log1p(a).sum(axis=1)/len(gs));det.append((a>0).sum(axis=1))
    scores=np.array(scores).T;det=np.array(det).T
    winner=scores.argmax(axis=1);order=np.sort(scores,axis=1)
    eligible=(det[np.arange(len(values)),winner]>=2)&(order[:,-1]>=1)&((order[:,-1]-order[:,-2])>=1)
    labels=np.full(len(values),'Nao_classificada',dtype=object)
    labels[eligible]=np.array(list(MARKERS))[winner[eligible]]
    return labels


def pilot():
    start=time.monotonic();features,x=load_sc(SC[0])
    lib=np.asarray(x.sum(axis=0)).ravel();det=np.asarray(x.getnnz(axis=0)).ravel()
    mt=[i for i,r in enumerate(features) if len(r)>1 and r[1].startswith('MT-')]
    mito=np.asarray(x[mt].sum(axis=0)).ravel()/np.maximum(lib,1)
    stats=dict(sample=SC[0][0],genes=x.shape[0],barcodes=x.shape[1],nnz=x.nnz,
               csr_bytes=x.data.nbytes+x.indices.nbytes+x.indptr.nbytes,
               cells_qc=int(((det>=200)&(mito<=.10)&(lib>0)).sum()))
    (CACHE/'piloto_execucao.log').write_text('seconds='+str(round(time.monotonic()-start,3))+'\n')
    save(OUT/'pilot.csv',[stats]);print(json.dumps(stats),flush=True)
    if stats['csr_bytes']>1500000000 or stats['cells_qc']<20:raise ValueError("Unviable Pilot")
    return stats


def single_cell():
    targets=set(sum(MODULES.values(),[]))|{'CLRN1','STAT3'}
    expr=[];composition=[];units=[];qc=[]
    for sample in SC:
        start=time.monotonic();gsm,name,day,cond,line=sample;features,x=load_sc(sample)
        symbols=[r[1] if len(r)>1 else r[0] for r in features]
        ids={g:i for i,g in enumerate(symbols)}
        lib=np.asarray(x.sum(axis=0)).ravel();det=np.asarray(x.getnnz(axis=0)).ravel()
        mito=np.asarray(x[[i for i,g in enumerate(symbols) if g.startswith('MT-')]].sum(axis=0)).ravel()/np.maximum(lib,1)
        unit=dict(accession='GSE307923',sample=gsm,lineage=line,donor=line+'_doador_unico',organoids='6',differentiations='3 agrupadas',pool=name,time=day,condition=cond,batch='202404',type_cellular='retinal organoid',unit_independent='pool; n=1 por condicao/tempo',origin='GEO GSM; PMID41595581 secao 2.10')
        units.append(unit)
        for filt,min_genes,max_mt in [('primary',200,.10),('strict',500,.05)]:
            keep=np.flatnonzero((lib>0)&(det>=min_genes)&(mito<=max_mt))
            markers=sorted(set(sum(MARKERS.values(),[]))&set(ids))
            vals=x[[ids[g] for g in markers]][:,keep].toarray().T
            labels=classify(cpm(vals,lib[keep,None]),markers)
            qc.append(dict(sample=gsm,filter=filt,barcodes=x.shape[1],cells_qc=len(keep),no_classified=int(sum(labels=='Nao_classificada')),genes_min=min_genes,mt_max=max_mt))
            for cell in sorted(set(labels)):
                ix=keep[labels==cell];n=len(ix)
                composition.append(dict(geo='GSE307923',sample=gsm,time=day,condition=cond,filter=filt,type=cell,cells=n,total_qc=len(keep),fraction=n/len(keep)))
                if n<20:continue
                library=lib[ix].sum()
                for gene in sorted(targets):
                    if gene not in ids:continue
                    v=x[ids[gene],ix].toarray().ravel()
                    expr.append(dict(geo='GSE307923',etiology='PRPF31',sample=gsm,time=day,condition=cond,filter=filt,type=cell,gene=gene,cells=n,count=float(v.sum()),library=float(library),cpm=float(cpm(v.sum(),library)),pct_detected=float((v>0).mean()),units=1))
        print('scRNA',gsm,'done',round(time.monotonic()-start,2),flush=True)
    save(OUT/'composition.csv',composition);save(OUT/'expression_pseudobulk.csv',expr);save(OUT/'qc.csv',qc)
    index={(r['time'],r['filter'],r['type'],r['gene'],r['condition']):r for r in expr};contr=[]
    for (day,filt,cell,gene,cond),a in index.items():
        if cond!='MUT':continue
        b=index.get((day,filt,cell,gene,'WT'))
        if b is None:continue
        for floor in [0,1,5]:
            eligible=min(a['cpm'],b['cpm'])>=floor
            contr.append(dict(dataset='GSE307923',etiology='PRPF31',type=cell,time=day,filter=filt,floor=floor,gene=gene,control=b['cpm'],affected=a['cpm'],effect=float(np.log2((a['cpm']+1)/(b['cpm']+1))),scale='log2_CPM_mais1',eligible=int(eligible),n_units_a=1,n_units_b=1,p='',q='',status='descritivo_pool_unico' if eligible else 'insuficiente_piso'))
    save(OUT/'contrasts_sc.csv',contr)
    save(MAN/'rna_units_sc.csv',units)
    return contr,features


def get_bulk():
    matrices={};units=[]
    for meta in rows(ROOT/'gene-expression/geo.csv'):
        p=obtain(meta['file'],meta['url'],meta['sha256'])
        with gzip.open(p,'rt') as f:tab=list(csv.reader(f,delimiter='\t' if meta['separator']=='tab' else ','))
        head=tab[0];short=meta['matrix'];labels=head[2:] if short.startswith('PRPF31') else head[1:]
        values={r[1] if short=='PRPF31' else r[0]:np.array(r[-len(labels):],float) for r in tab[1:]}
        if len(values)!=len(tab)-1 or any(not np.all(np.isfinite(v)) or np.any(v<0) for v in values.values()):
            raise ValueError("Double Genes or Invalid Bulk Counts")
        library=np.sum(list(values.values()),axis=0)
        values={g:v if short=='CEP290' else cpm(v,library) for g,v in values.items()}
        matrices[short]=(labels,values)
        for name in labels:
            day=re.search(r'D(\d+)',name)
            units.append(dict(accession=meta['geo'],sample=name,lineage=name.rsplit('-',1)[0],donor='nao_resolvido_por_cabecalho',organoids='nao_resolvido',differentiations='nao_resolvido',pool='nao_resolvido',time=day.group(1) if day else '150' if short=='RP2' else 'nao_resolvido',condition=name.split('-')[0],batch='nao_resolvido',type_cellular='RPE' if short=='PRPF31-EPR' else 'bulk_organoide',unit_independent='cultura; nao assumir doador independente',origin='cabecalho da matriz; completar metadados GEO'))
    save(MAN/'rna_units_bulk.csv',units)
    return matrices


def rdh12():
    data=[]
    for meta in rows(ROOT/'gene-expression/rdh12_sources.csv'):
        p=obtain(Path(meta['url']).name,meta['url'],meta['sha256'])
        with gzip.open(p,'rt') as f:t=list(csv.reader(f))
        labels=t[0][1:];values={r[0]:np.array(r[1:],float) for r in t[1:]};data.append((labels,values))
    (a,m),(b,n)=data;common=m.keys()&n.keys()
    same=a==b[:20] and len(a)==20 and len(b)==24
    identical=all(np.array_equal(m[g],n[g][:20]) for g in common)
    save(OUT/'rdh12_duplicates.csv',[dict(columns_common=len(a),columns_second=len(b),genes_common=len(common),headers_identical=int(same),values_identical=int(identical),units_counted='20 compartilhadas uma vez +4 AR',scale='VST publicado')])
    if not same or not identical:raise ValueError("Identity RDH12 not confirmed")
    save(MAN/'rna_units_rdh12.csv',[dict(accession='GSE271751|GSE283720' if i<20 else 'GSE283720',sample=s,lineage=s.split('_')[0],donor='nao_resolvido',organoids='nao_resolvido',differentiations='nao_resolvido',pool='nao_resolvido',time='nao_resolvido',condition=s[:2],batch='nao_resolvido',type_cellular='bulk_organoide',unit_independent='cultura; dependencia nao resolvida',origin='cabecalho VST deduplicado') for i,s in enumerate(b)])
    return b,n


def bulk_contrasts(matrices,rdh,features):
    mapping={r['gene']:r['ensembl'] for r in rows(ROOT/'mechanisms/genes.csv')}
    # The current sc reference supplies, but does not silently replace, historical IDs.
    featuremap={r[1]:r[0].split('.')[0] for r in features if len(r)>1}
    targets=set(sum(MODULES.values(),[]))|{'CLRN1','STAT3'}
    result=[];coverage=[]
    for name,(labels,data) in matrices.items():
        if name=='RP2':groups=[('KO',150,list(range(3,5)),list(range(3))),('R120X',150,list(range(5,8)),list(range(3)))];geo='GSE148300';etiology='RP2'
        elif name=='PRPF31':
            groups=[];geo='GSE206529';etiology='PRPF31'
            for day,k,stop in [(100,0,14),(130,17,30)]:
                for ref,b in [('isogenico',list(range(stop,stop+3))),('assintomatico',list(range(k+6,k+9))),('control',list(range(k,k+6)))]:groups.append((ref,day,list(range(k+9,stop)),b))
        elif name=='PRPF31-EPR':groups=[('control','NA',list(range(6,9)),list(range(3))),('assintomatico','NA',list(range(6,9)),list(range(3,6)))];geo='GSE206529';etiology='PRPF31'
        else:groups=[('HAL_vs_veiculo','NA',[i for i,c in enumerate(labels) if '.HAL.' in c],[i for i,c in enumerate(labels) if i>=5 and '.DMSO.' in c])];geo='GSE327431';etiology='CEP290_tratamento'
        for gene in sorted(targets):
            ens=next((e for e in [mapping.get(gene),featuremap.get(gene)] if e in data),None)
            coverage.append(dict(matrix=name,gene=gene,ensembl=ens or '',present=int(ens is not None)))
            if not ens:continue
            for contrast,day,a,b in groups:
                left=float(np.median(data[ens][a]));right=float(np.median(data[ens][b]));effect=float(np.log2((left+1)/(right+1)))
                for floor in [0,1,5]:result.append(dict(dataset=geo,etiology=etiology,type='RPE' if name.endswith('EPR') else 'bulk',time=day,filter=contrast,floor=floor,gene=gene,control=right,affected=left,effect=effect,scale='log2_CPM_mais1',eligible=int(min(left,right)>=floor),n_units_a=len(a),n_units_b=len(b),p='',q='',status='descritivo_culturas_nao_doadores'))
    labels,data=rdh
    for gene in sorted(targets):
        ens=next((e for e in [mapping.get(gene),featuremap.get(gene)] if e in data),None)
        coverage.append(dict(matrix='RDH12',gene=gene,ensembl=ens or '',present=int(ens is not None)))
        if not ens:continue
        for group,a in [('AD',list(range(8,20))),('A1',list(range(8,14))),('A2',list(range(14,20))),('AR',list(range(20,24)))]:
            right=float(np.median(data[ens][:8]));left=float(np.median(data[ens][a]))
            result.append(dict(dataset='RDH12_deduplicado',etiology='RDH12_'+group,type='bulk',time='nao_resolvido',filter=group,floor='NA',gene=gene,control=right,affected=left,effect=left-right,scale='delta_VST',eligible=1,n_units_a=len(a),n_units_b=8,p='',q='',status='descritivo_culturas_nao_doadores'))
    save(OUT/'coverage_modules.csv',coverage);save(OUT/'contrasts_bulk.csv',result)
    return result


def module_summary(contrasts):
    by=defaultdict(list)
    keys=['dataset','etiology','type','time','filter','floor','scale']
    for r in contrasts:by[tuple(r[k] for k in keys)].append(r)
    out=[]
    for key,rr in by.items():
        for mod,genes in MODULES.items():
            v=[r for r in rr if r['gene'] in genes and r['eligible']]
            out.append(dict(zip(keys,key),module=mod,genes_predicted=len(genes),genes_eligible=len(v),genes=' '.join(r['gene'] for r in v),median_effect=float(np.median([r['effect'] for r in v])) if len(v)>=3 else '',p='',q='',status='descritivo_sem_replicacao_independente' if len(v)>=3 else 'insuficiente_cobertura'))
    return out


def direction_status(effects):
    signs=set(np.sign(effects))-{0}
    return 'insufficient' if not effects or not signs else 'consistente' if len(signs)==1 else 'divergente'


def lodo(contrasts):
    datasets=['GSE148300','GSE206529','RDH12_deduplicado'];out=[]
    for gene in ['CLRN1','STAT3']:
        for drop in ['nenhum']+datasets:
            used=[r for r in contrasts if r['dataset'] in datasets and r['dataset']!=drop and r['type']=='bulk' and r['gene']==gene and (r['floor']==1 or r['floor']=='NA') and r['eligible']]
            per={d:direction_status([r['effect'] for r in used if r['dataset']==d]) for d in datasets if d!=drop}
            out.append(dict(gene=gene,omitted=drop,datasets='|'.join(per),status_by_dataset=json.dumps(per,ensure_ascii=False),status_global='insufficient' if 'insufficient' in per.values() else direction_status([r['effect'] for r in used]),n_datasets=len({r['dataset'] for r in used}),p='',q='',limit='diagnostico direcional; contrastes nao independentes; escalas nao somadas'))
    return out


def figures(sc):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    labels = {"Amacrinas":"Amacrine cells","Rods":"Rods","Bipolares":"Bipolar cells",
              "Cones":"Cones","Ganglionares":"Ganglion cells","Glia_de_Muller":"Müller glia",
              "Horizontais":"Horizontal cells","Nao_classificada":"Unclassified","Progenitores":"Progenitors"}
    comp=rows(OUT/'composition.csv');main=[r for r in comp if r['filter']=='primary'];classes=sorted({r['type'] for r in main}, key=list(labels).index);samples=[s[0] for s in SC]
    fig,ax=plt.subplots(figsize=(9,4));bottom=np.zeros(4)
    for c in classes:
        y=np.array([sum(float(r['fraction']) for r in main if r['sample']==s and r['type']==c) for s in samples])
        ax.bar(range(4),y,bottom=bottom,label=labels[c]);bottom+=y
    ax.set_xticks(range(4),['WT D85','MUT D85','WT D285','MUT D285']);ax.set_ylabel('Cell fraction after QC');ax.set_title('Recovered cell composition · exploratory annotation');ax.legend(bbox_to_anchor=(1.02,1),fontsize=8);fig.tight_layout();fig.savefig(OUT/'composition.png',dpi=150);plt.close(fig)
    rr=[r for r in sc if r['gene'] in ['CLRN1','STAT3'] and r['filter']=='primary' and r['floor']==1 and r['eligible']];types=sorted({r['type'] for r in rr}, key=list(labels).index)
    fig,axes=plt.subplots(1,2,figsize=(11,5),sharey=True)
    for ax,g in zip(axes,['CLRN1','STAT3']):
        for day,offset in [(85,-.13),(285,.13)]:
            data=[next((r['effect'] for r in rr if r['gene']==g and r['time']==day and r['type']==c),np.nan) for c in types]
            ax.scatter(data,np.arange(len(types))+offset,label=f'D{day}')
        ax.axvline(0,color='gray',lw=1);ax.set_title(g);ax.set_xlabel('log₂[(CPM MUT + 1)/(CPM WT + 1)]');ax.legend()
    axes[0].set_yticks(range(len(types)),[labels[x] for x in types]);fig.suptitle('Expression by class · 1 CPM floor · 1 pool per condition and time');fig.tight_layout();fig.savefig(OUT/'expression.png',dpi=150);plt.close(fig)


def main():
    p=argparse.ArgumentParser();p.add_argument('--pilot',action='store_true');p.add_argument('--run',action='store_true');a=p.parse_args()
    CACHE.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True);MAN.mkdir(parents=True,exist_ok=True)
    if a.pilot:pilot()
    elif a.run:
        metadata()
        if not (OUT/'pilot.csv').exists():raise RuntimeError('Execute --pilot primeiro')
        sc,features=single_cell();bulk=bulk_contrasts(get_bulk(),rdh12(),features)
        save(OUT/'modules.csv',module_summary(bulk+sc));save(OUT/'leave_one_dataset_out.csv',lodo(bulk))
        save(OUT/'map_targets.csv',[r for r in bulk+sc if r['gene'] in ['CLRN1','STAT3']])
        for f in ['expression.csv','groups.csv','matrices.csv','models.csv','sensitivity_clrn1.csv','rdh12.csv']:
            path=ROOT/'gene-expression'/f
            source('historico_'+f,'Repositorio RP','edicao 2026-12-24','local publico','ver proveniencia GEO/CELLxGENE',str(path.relative_to(ROOT)),digest(path),'leitura historica; arquivos preservados','referencia descritiva','https://github.com/danielnepo1/retinose-pigmentar')
        save(OUT/'atlas_targets.csv',[r for r in rows(ROOT/'gene-expression/expression.csv') if r['gene'] in ['CLRN1','STAT3']])
        figures(sc)
        save(OUT/'execution.csv',[dict(protocol_sha256=digest(ROOT/'docs/phase4/PROTOCOLS/RNA.md'),python=__import__('sys').version.split()[0],numpy=np.__version__,scipy=__import__('scipy').__version__,inference='nenhuma; unidades insuficientes')])
    else:p.error('Use --pilot ou --run')
    # Deduplicate repered manifest entries, preserving content identity.
    manifest=MAN/('rna_sources_pilot.csv' if a.pilot else 'rna_sources.csv')
    prior=rows(manifest) if manifest.exists() else []
    unique={r['id']:r for r in prior+SOURCES}
    save(MAN/('rna_sources_pilot.csv' if a.pilot else 'rna_sources.csv'),unique.values(),['id','author','version','access','license','file','sha256','transformation','finding','url'])

if __name__=='__main__':main()
