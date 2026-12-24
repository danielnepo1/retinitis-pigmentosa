"""Rastreia concordância direcional e a influência do comparador em organoides."""
from collections import defaultdict
from ampliar import BASE, rows, save

F=BASE/'expressao-genica'
D=BASE/'cruzamentos'


def triagem():
    by_gene=defaultdict(list)
    for row in rows(F/'modelos.csv'):
        if row['matriz'] in ('RP2','PRPF31'):
            by_gene[row['gene']].append(row)
    for gene,all8 in sorted(by_gene.items()):
        four=[r for r in all8 if r['matriz']=='RP2' or 'isogênico' in r['contraste']]
        if len(four)!=4 or len(all8)!=8:continue
        def passed(group,min_cpm):
            estimates=[float(r['log2_razao']) for r in group]
            stable=all(r['sinal_estavel']=='1' and min(float(r['mediana_a']),float(r['mediana_b']))>=min_cpm
                       for r in group)
            return int(stable and (min(estimates)>0 or max(estimates)<0))
        yield dict(gene=gene,**{r['contraste']:r['log2_razao'] for r in all8},
                   quatro=passed(four,1),oito=passed(all8,1),oito_cpm5=passed(all8,5))


if __name__=='__main__':
    table=list(triagem())
    save(D/'triagem.csv',table)
    for key in ['quatro','oito','oito_cpm5']:
        print(key,len(table),[r['gene'] for r in table if r[key]])
