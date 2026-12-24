"""Curadoria automatizada das variantes do ClinVar para os genes do atlas."""
from collections import defaultdict, Counter
import re, csv, gzip, itertools, json
from fontes import BASE,C,D,MANE,genes,read,write

PLP={'Pathogenic','Likely pathogenic','Pathogenic/Likely pathogenic'}
BEN={'Benign','Likely benign','Benign/Likely benign'}
CODONS={''.join(c):a for c,a in zip(itertools.product('TCAG',repeat=3),
         'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG')}
COMP=str.maketrans('ATGC','TACG')
rp=re.compile(r'\bretinitis pigmentosa\b',re.I)
csv.field_size_limit(10**7)

def transcripts():
    gs=genes()
    hg={v['hgnc']:g for g,v in gs.items()}
    with gzip.open(C/(MANE+'summary.txt.gz'),'rt') as f:
        byid={row['RefSeq_nuc']:hg[row['HGNC_ID']] for row in csv.DictReader(f,delimiter='\t')
              if row['HGNC_ID'] in hg and row['MANE_status']=='MANE Select'}
    exons=defaultdict(list)
    cds=defaultdict(list)
    with gzip.open(C/(MANE+'refseq_genomic.gff.gz'),'rt') as f:
        for line in f:
            if line.startswith('#'):continue
            chrom,_,part,l,h,_,strand,_,note=line.rstrip().split('\t')
            if part not in ['CDS','exon']:continue
            tx=note.partition('Parent=rna-')[2].split(';')[0]
            if tx not in byid:continue
            (exons if part=='exon' else cds)[tx].append((int(l),int(h),strand,chrom[3:]))
    fasta=defaultdict(str)
    with gzip.open(C/(MANE+'refseq_rna.fna.gz'),'rt') as f:
        for line in f:
            if line.startswith('>'):tx=line[1:].split()[0]
            elif tx in byid:fasta[tx]+=line.strip()
    out={}
    for tx,g in byid.items():
        if tx.startswith('NR_'):
            out[g]=dict(tx=tx,chrom=exons[tx][0][3],seq='',aa='',pos={})
            continue
        strand,chrom=exons[tx][0][2:]
        rev=strand=='-'
        spans=sorted(exons[tx],reverse=rev)
        start,end=min(x[0] for x in cds[tx]),max(x[1] for x in cds[tx])
        coord=[]
        for i,(a,b,_,_) in enumerate(spans):
            for k in range(b,a-1,-1) if rev else range(a,b+1):
                left=k-a if (i<len(spans)-1 if rev else i>0) else 10**8
                right=b-k if (i>0 if rev else i<len(spans)-1) else 10**8
                coord.append((k,i+1,min(left,right)))
        assert len(coord)==len(fasta[tx]),g
        coding=[(i,k) for i,(k,_,_) in enumerate(coord) if start<=k<=end]
        seq=''.join(fasta[tx][i] for i,k in coding)
        assert len(seq)%3==0 and len(seq)==sum(r[1]-r[0]+1 for r in cds[tx]),g
        aa=''.join(CODONS[seq[i:i+3]] for i in range(0,len(seq),3))
        assert aa[-1]=='*' and '*' not in aa[:-1],g
        positions={k:j for j,(i,k) in enumerate(coding)}
        out[g]=dict(tx=tx,chrom=chrom,strand=strand,seq=seq,aa=aa[:-1],pos=positions,
                    sites=[coord[i] for i,_ in coding],junctions=sorted({p for a,b,_,_ in spans for p in [a,b]})[1:-1])
    return out

def snv(m,pos,ref,alt):
    j=m['pos'].get(pos)
    if j is None:return None
    if m['strand']=='-':ref,alt=ref.translate(COMP),alt.translate(COMP)
    if ref!=m['seq'][j] or alt not in 'ACGT' or ref==alt:return None
    idx=j//3
    cod=m['seq'][idx*3:idx*3+3]
    a=CODONS[cod]
    b=CODONS[cod[:j%3]+alt+cod[j%3+1:]]
    label='inicio' if idx==0 and a!=b else 'sinonima' if a==b else 'stop_gain' if b=='*' else 'stop_loss' if a=='*' else 'missense'
    return j,m['sites'][j][1],label,a+str(idx+1)+b

def submissions():
    byid=defaultdict(list)
    with (C/'scv.tsv').open() as f:
        for x in csv.DictReader(f,delimiter='\t'):
            if x['ContributesToAggregateClassification']!='yes' or x['ClinicalSignificance'] not in PLP:continue
            term=x['ReportedPhenotypeInfo']
            if not rp.search(term):continue
            single=';' not in term and '|' not in term
            valid=x['ReviewStatus'].startswith(('criteria provided','reviewed by expert panel','practice guideline'))
            byid[x['#VariationID']].append((single and valid,x['SCV'],term.split(':',1)[0],x['Submitter']))
    return byid

def main():
    ms=transcripts()
    gs=genes()
    print(len(ms),'transcritos',sorted(gs.keys()-ms.keys()))
    sub=submissions()
    tally=defaultdict(Counter)
    records=[]
    omitted=Counter()
    seen=set()
    with (C/'var.tsv').open() as f:
        for x in csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE):
            g=x['GeneSymbol']
            if g not in gs:
                omitted['multigene']+=1
                continue
            vid=x['VariationID']
            assert vid not in seen
            seen.add(vid)
            t=tally[g]
            t['total']+=1
            sig=x['ClinicalSignificance']
            t['conflito']+=int('Conflicting' in sig)
            t['incerta']+=int(sig=='Uncertain significance')
            t['benigna']+=int(sig in BEN)
            t['plp']+=int(sig in PLP)
            matches=sub[vid]
            plp=sig in PLP and x['OriginSimple']=='germline'
            strict=[r for r in matches if r[0]]
            focused=plp and bool(strict)
            broad=plp and bool(matches)
            t['rp_ampla']+=int(broad)
            t['rp_estrita']+=int(focused)
            typ=x['Type']
            chrom=x['Chromosome']
            pos=int(x['PositionVCF'])
            ref=x['ReferenceAlleleVCF']
            alt=x['AlternateAlleleVCF']
            info=None
            if typ=='single nucleotide variant' and g in ms and chrom==ms[g]['chrom'] and len(ref)==len(alt)==1:
                info=snv(ms[g],pos,ref,alt)
                if pos in ms[g]['pos'] and not info:omitted['incompativel']+=1
            effect=info[2] if info else ''
            if focused:
                t['snv_rp']+=int(typ=='single nucleotide variant')
                t['cds_rp']+=int(bool(info))
                t['missense_rp']+=int(effect=='missense')
            if not (sig in PLP|BEN or matches):continue
            selected=strict if focused else matches
            records.append(dict(gene=g,id=vid,alelo=x['#AlleleID'],chr=chrom,inicio=x['Start'],fim=x['Stop'],
             tipo=typ,classe=sig,origem=x['OriginSimple'],rp='estrita' if focused else 'ampla' if broad else '',
             scv_rp=' '.join(sorted(v[1] for v in selected)),fontes_rp=len(set(v[3] for v in selected)),
             pos_vcf=pos if pos>0 else '',ref=ref if len(ref)<=10 and ref!='na' else '',alt=alt if len(alt)<=10 and alt!='na' else '',
             cds=info[0]+1 if info else '',exon=info[1] if info else '',efeito=effect,proteina=info[3] if info else '',
             url='https://www.ncbi.nlm.nih.gov/clinvar/variation/'+vid+'/'))
    summary=[]
    print('Foco por tipo',Counter(r['tipo'] for r in records if r['rp']=='estrita'))
    for g in sorted(gs):
        m=ms.get(g,{})
        summary.append(dict(gene=g,hgnc=gs[g]['hgnc'],grupo=gs[g]['grupo'],mane=m.get('tx',''),aa=len(m.get('aa','')),
                       **{k:tally[g][k] for k in 'total plp benigna incerta conflito rp_ampla rp_estrita snv_rp cds_rp missense_rp'.split()}))
    write(D/'variantes.csv',sorted(records,key=lambda r:(r['gene'],int(r['id']))))
    write(D/'cobertura.csv',summary)
    print('Omissões',omitted,'eventos',sum(tally.values(),Counter()))
    print('Genes por faixa',[(n,sum(r['missense_rp']>=n for r in summary)) for n in [1,5,10,20,30]])
    print('Principais',sorted([(r['missense_rp'],r['gene']) for r in summary],reverse=True)[:25])
if __name__=='__main__':main()
