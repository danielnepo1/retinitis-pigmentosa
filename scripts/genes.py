"""Catalog of symbols, descriptive counts, overlapping and enrichment."""
from collections import Counter, defaultdict
import csv
import gzip
import json
import re
from scipy.stats import hypergeom
import numpy as np
from expand import BASE, CACHE, DEST, rows, save, ler
from sources_phase2 import download

DIR=BASE/'mechanisms'
CROSS=BASE/'cross-study-analysis'
HGNC='https://storage.googleapis.com/public-download-files/hgnc/json/json/hgnc_complete_set.json'
CV='https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/gene_specific_summary.txt'
SETS='https://maayanlab.cloud/Enrichr/geneSetLibrary?mode=text&libraryName=Reactome_2022'
SETS_B='https://data.broadinstitute.org/gsea-msigdb/msigdb/release/2025.1.Hs/c2.cp.reactome.v2025.1.Hs.symbols.gmt'


def referencias():
    hgnc=json.loads(download('hgnc.json',HGNC))['response']['docs']
    symbols={d['symbol']:d for d in hgnc}
    aliases=defaultdict(set)
    for d in hgnc:
        for alias in d.get('alias_symbol',[])+d.get('prev_symbol',[]):
            aliases[alias].add(d['symbol'])
    clinvar=download('clinvar.tsv',CV).decode().splitlines()
    cv={x['#Symbol']:x for x in csv.DictReader(clinvar[1:],delimiter='\t')}
    orpha={r['symbol']:r for r in ler('atlas')}
    allgenes=set(orpha)|set((DIR/'genes_additional.txt').read_text().split())
    for gene in sorted(allgenes):
        item=symbols[gene]
        alt=sorted(a for a in item.get('alias_symbol',[])+item.get('prev_symbol',[])
                   if a not in symbols and len(aliases[a])==1 and re.fullmatch(r'[A-Z0-9-]{4,}',a))
        cvrow={k:v for k,v in cv.get(gene,{}).items() if v!='-'}
        yield dict(gene=gene,group=orpha.get(gene,{}).get('module','Complementar'),
                   relationship=orpha.get(gene,{}).get('relationship',''),hgnc=item['hgnc_id'],
                   ensembl=item.get('ensembl_gene_id',''),aliases=' '.join(sorted(set(alt))),
                   clinvar_alleles=cvrow.get('Total_alleles',''),
                   clinvar_p_lp=cvrow.get('Alleles_reported_Pathogenic_Likely_pathogenic',''),
                   clinvar_conflicts=cvrow.get('Number_with_conflicts',''),
                   url='https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/'+item['hgnc_id'])


def mencionar(catalogo):
    tags={alias:g['gene'] for g in catalogo for alias in [g['gene']]+g['aliases'].split()}
    regex=re.compile(r'(?<![A-Za-z0-9])(?:'+'|'.join(map(re.escape,sorted(tags,key=len,reverse=True)))+r')(?![A-Za-z0-9])')
    base={x['pmid'] for x in ler('publicacoes')}
    with gzip.open(CACHE/'texto.jsonl.gz','rt') as f:
        for line in f:
            pm,title,ab=json.loads(line)
            title_hits=set(regex.findall(title))
            ab_hits=set(regex.findall(ab))
            matches=defaultdict(list)
            for word in sorted(title_hits|ab_hits):
                matches[tags[word]].append(word)
            for gene,forms in sorted(matches.items()):
                yield dict(pmid=pm,gene=gene,terms=' '.join(forms),
                           title=int(bool(title_hits.intersection(forms))),
                           summary=int(bool(ab_hits.intersection(forms))),
                           origin='inicial' if pm in base else 'adicional')


def corrigir(p):
    p=np.array(p)
    order=p.argsort()
    q=np.empty_like(p)
    q[order]=np.minimum(1,np.minimum.accumulate((p[order]*len(p)/np.arange(1,len(p)+1))[::-1])[::-1])
    return q


def vias(genes,label,tsv):
    paths={}
    for line in tsv.decode().splitlines():
        name,_,*syms=line.split('\t')
        paths[name]=set(syms)-{''}
    universe=set.union(*paths.values())
    test=genes&universe
    rows_out=[]
    for name,members in paths.items():
        if not 10<=len(members)<=500:continue
        n=len(test&members)
        p=hypergeom.sf(n-1,len(universe),len(members),len(test))
        rows_out.append(dict(source=label,via=name,universe=len(universe),n_rp=len(test),
                             size=len(members),intersection=n,expected=len(members)*len(test)/len(universe),
                             p=float(p),genes=' '.join(sorted(test&members))))
    for row,q in zip(rows_out,corrigir([x['p'] for x in rows_out])):
        row['q_bh']=float(q)
    return sorted(rows_out,key=lambda x:(x['q_bh'],x['p'],x['via']))


def comparar(alvos):
    conds={x['id']:x['condition'] for x in alvos}
    for size in (250,100):
        groups={k:{r['ensembl']:r['gene'] for r in alvos if r['id']==k and int(r['position'])<=size} for k in conds}
        rp=groups.pop('MONDO_0019200')
        for k,genes in groups.items():
            shared=rp.keys()&genes.keys()
            yield dict(id=k,condition=conds[k],limit=size,n_rp=len(rp),n_condition=len(genes),
                       common=len(shared),jaccard=round(len(shared)/len(rp.keys()|genes.keys()),5),
                       genes=' '.join(sorted(rp[x] for x in shared)))


if __name__=='__main__':
    records=list(referencias())
    save(DIR/'genes.csv',records)
    save(DEST/'mentions.csv',mencionar(records))
    causal={r['gene'] for r in records if r['relationship'].startswith('Disease-causing')}
    tests=vias(causal,'Enrichr Reactome 2022',download('gsea',SETS))
    tests+=vias(causal,'MSigDB Reactome 2025.1',download('msigdb',SETS_B))
    save(CROSS/'pathways.csv',tests)
    save(CROSS/'overlap.csv',comparar(rows(BASE/'other-diseases/targets.csv')))
    print(len(records),len(causal),len(tests),Counter(r['source'] for r in tests if r['q_bh']<0.05))
