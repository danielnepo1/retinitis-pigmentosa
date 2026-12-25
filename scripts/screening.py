"""Track directional agreement and comparator effects in organoids."""
from collections import defaultdict
from expand import BASE, rows, save

F=BASE/'gene-expression'
D=BASE/'cross-study-analysis'


def screening():
    by_gene=defaultdict(list)
    for row in rows(F/'models.csv'):
        if row['matrix'] in ('RP2','PRPF31'):
            by_gene[row['gene']].append(row)
    for gene,all8 in sorted(by_gene.items()):
        four=[r for r in all8 if r['matrix']=='RP2' or 'isogenic' in r['contrast']]
        if len(four)!=4 or len(all8)!=8:continue
        def passed(group,min_cpm):
            estimates=[float(r['log2_ratio']) for r in group]
            stable=all(r['signal_stable']=='1' and min(float(r['median_a']),float(r['median_b']))>=min_cpm
                       for r in group)
            return int(stable and (min(estimates)>0 or max(estimates)<0))
        yield dict(gene=gene,**{r['contrast']:r['log2_ratio'] for r in all8},
                   four=passed(four,1),eight=passed(all8,1),eight_cpm5=passed(all8,5))


if __name__=='__main__':
    table=list(screening())
    save(D/'screening.csv',table)
    for key in ['four','eight','eight_cpm5']:
        print(key,len(table),[r['gene'] for r in table if r[key]])
