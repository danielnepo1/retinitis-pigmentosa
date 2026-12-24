"""Comparadores por gene e descritores para testes de permutação."""
import urllib.request,json,hashlib,math,random
from collections import Counter,defaultdict
from atlas import transcripts,snv,CODONS,COMP,PLP,BEN
from fontes import C,D,BASE,read,write,genes
from populacao import GN
OUT=BASE/'padroes-matematicos/dna'
HYDRO=dict(zip('IVLFCMAGTSWYPHEQDNKR',[4.5,4.2,3.8,2.8,2.5,1.9,1.8,-.4,-.7,-.8,-.9,-1.3,-1.6,-3.2,-3.5,-3.5,-3.5,-3.5,-3.9,-4.5]))
def chemical():
    path=C/'aaindex2'
    if not path.exists():urllib.request.urlretrieve('https://www.genome.jp/ftp/db/community/aaindex/aaindex2',path)
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3eb30c075452aa737b111a3d127358d0b669d0e847fca967b253a05c7796aa9'
    lines=path.read_text().split('H GRAR740104')[1].split('//')[0].split('cols = ')[1].strip().splitlines()
    keys=lines[0]
    matrix={}
    for i,line in enumerate(lines[1:]):
        for j,x in enumerate(line.split()):
            matrix[keys[i]+keys[j]]=matrix[keys[j]+keys[i]]=int(float(x))
    assert len(matrix)==400
    return matrix

def annotate(ms):
    for g,m in ms.items():
        m['domain']={}
        path=C/'uni'/(g+'.json')
        m['identico']=False
        if not path.exists():continue
        u=json.loads(path.read_bytes())
        if u['sequence']['value']!=m['aa']:continue
        m['identico']=True
        for feat in u['features']:
            if feat['type'] not in ['Domain','Repeat','Transmembrane']:continue
            lo,hi=(feat['location'][k]['value'] for k in ['start','end'])
            if not lo or not hi:continue
            for p in range(lo-1,hi):
                old=m['domain'].get(p,(99999,None))
                size=hi-lo+1
                if size<old[0]:
                    frac=(p+1.5-lo)/size
                    m['domain'][p]=(size,int(frac<=.2 or frac>=.8))

def usage(ms):
    for m in ms.values():m['borda']={}
    for edge in read(D/'bordas.csv'):
        m=ms[edge['gene']]
        j=int(edge['cds'])-1
        assert m['sites'][j][0]==int(edge['posicao']) and m['seq'][j]==edge['contexto_genomico'][1]
        m['borda'][j]=int(edge['cpg'])
    per={g:Counter(m['seq'][i:i+3] for i in range(0,len(m['seq'])-3,3)) for g,m in ms.items()}
    totals=sum(per.values(),Counter())
    for g,m in ms.items():
        count=totals-per[g]
        score={}
        for cod,aa in CODONS.items():
            synonyms=[c for c,a in CODONS.items() if aa==a]
            score[cod]=math.log2(sum(count[c]+1 for c in synonyms)/len(synonyms)/(count[cod]+1))
        m['score']=score
        m['profile']=[score[m['seq'][i:i+3]] for i in range(0,len(m['seq'])-3,3)]

def classify(m,pos,ref,alt,gid,gran):
    info=snv(m,pos,ref,alt)
    if not info or info[2]!='missense':return
    j,ex,_,prot=info
    seq=m['seq']
    if m['strand']=='-':alt=alt.translate(COMP)
    ref=seq[j]
    idx=j//3
    a,b=prot[0],prot[-1]
    cod=seq[3*idx:3*idx+3]
    new=cod[:j%3]+alt+cod[j%3+1:]
    score=m['score']
    profile=m['profile']
    ctx={}
    for w in (1,2,3):
        if w<=j<len(seq)-w and m['sites'][j-w][1]==m['sites'][j+w][1]==ex:
            ctx['ctx'+str(2*w+1)]=seq[j-w:j+w+1]
        else:ctx['ctx'+str(2*w+1)]=''
    cpg=int('CG' in ctx['ctx3']) if ctx['ctx3'] else m['borda'][j]
    def charge(aa):return int(aa in 'KR')-int(aa in 'DE')
    offset=''
    if 50<=idx<len(profile)-50:
        offset=round((sum(profile[idx+30:idx+51])-sum(profile[idx-50:idx-29]))/21,6)
    return dict(id=gid,pos=idx+1,nt=j+1,troca=ref+'>'+alt,aa=a+b,cpg=cpg,**ctx,
                dominio=m['domain'].get(idx,('', ''))[1],pausa=offset,
                codon=round(score[new]-score[cod],6),grantham=gran[a+b],
                carga=int(charge(a)!=charge(b)),hidro=round(abs(HYDRO[a]-HYDRO[b]),2),
                cisteina=int('C' in (a,b)),juncao=int(m['sites'][j][2]<3),terceira=int(j%3==2))
def key(r,panel):
    if panel in ('3','5','7'):
        ctx=r['ctx'+panel]
        return (r['troca'],ctx) if ctx else None
    k=(r['troca'],r['cpg'])
    if panel=='aa':return k+(r['aa'][0],(r['nt']-1)%3)
    return k

def matching(g,m,cases,ctrl,panel):
    bins=defaultdict(list)
    rng=random.Random('fase3:'+g+':'+panel)
    for r in ctrl:
        k=key(r,panel)
        if k is not None:bins[k].append(r)
    for group in bins.values():rng.shuffle(group)
    shuffled=cases.copy()
    rng.shuffle(shuffled)
    for r in shuffled:
        k=key(r,panel)
        if k not in bins or not bins[k]:continue
        q=bins[k].pop()
        yield dict(gene=g,grupo='descoberta' if g in ['RHO','USH2A','EYS'] else 'reserva',painel=panel,
                   tamanho=len(m['aa']),**{'rp_'+s:x for s,x in r.items()},**{'ref_'+s:x for s,x in q.items()})

def main():
    ms=transcripts()
    gran=chemical()
    annotate(ms)
    usage(ms)
    gs=genes()
    catalog=read(D/'variantes.csv')
    focused=[r for r in catalog if r['rp']=='estrita']
    by_gene=defaultdict(list)
    for r in focused:by_gene[r['gene']].append(r)
    excl=set()
    cases=defaultdict(list)
    benign=defaultdict(list)
    for r in catalog:
        g=r['gene']
        if r['classe'] in PLP or r['scv_rp']:
            excl.add('-'.join([r[k] for k in ('chr','pos_vcf','ref','alt')]))
        if r['efeito']!='missense':continue
        rec=classify(ms[g],int(r['pos_vcf']),r['ref'],r['alt'],r['id'],gran)
        if r['rp']=='estrita':cases[g].append(rec)
        elif r['classe'] in BEN and not r['scv_rp']:benign[g].append(rec)
    pairs=[]
    provenance=[]
    for g,m in sorted(ms.items()):
        file=GN/(g+'.json')
        gn=[]
        freq={}
        digest=''
        raw=[]
        if file.exists():
            blob=file.read_bytes()
            digest=hashlib.sha256(blob).hexdigest()
            entry=json.loads(blob)['data']['gene']
            assert entry['gene_id']==gs[g]['ensembl'],(g,entry['gene_id'])
            raw=entry['variants']
            for x in raw:
                v=x['variant_id']
                parts=v.split('-')
                e=x['exome']
                if not e or e['filters'] or not e['an'] or not e['ac']:continue
                freq[v]=(e['ac'],e['an'])
                if v in excl or len(parts)!=4 or not m['aa']:continue
                ch,p,r,a=parts
                if len(r)!=1 or len(a)!=1 or ch!=m['chrom']:continue
                if e['an']<100000 or e['ac']/e['an']>=.0001:continue
                feat=classify(m,int(p),r,a,v,gran)
                if feat:gn.append(feat)
        for r in by_gene[g]:
            v='-'.join([r[k] for k in ('chr','pos_vcf','ref','alt')])
            r['ac_exoma'],r['an_exoma']=freq.get(v,('',''))
        rec=dict(gene=g,consultado=int(bool(digest)),sha256=digest,variantes_gnomad=len(raw),uniprot_identico=int(m['identico']),
                 casos=len(cases[g]),raras=len(gn),benignas=len(benign[g]))
        for label in ['principal','3','5','7','aa','benignas']:
            pp=list(matching(g,m,cases[g],benign[g] if label=='benignas' else gn,label))
            pairs.extend(pp)
            rec['pares_'+label]=len(pp)
        provenance.append(rec)
    assert len(provenance)==96 and all(r['consultado'] for r in provenance), 'Consultas pendentes no gnomAD'
    write(D/'gnomad.csv',provenance)
    write(D/'rp.csv',focused)
    write(OUT/'pares.csv',pairs)
    print('Painéis',Counter(x['painel'] for x in pairs))
    print('Genes primários',Counter(x['gene'] for x in pairs if x['painel']=='principal').most_common(16))
    print('gnomAD',sum(x['consultado'] for x in provenance),'UniProt',sum(x['uniprot_identico'] for x in provenance))
if __name__=='__main__':main()
