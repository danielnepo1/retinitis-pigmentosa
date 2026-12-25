"""Complete the target grid and report failed filters without reanalysing cells."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import rna

def main():
    bulk=rna.rows(rna.OUT/'contrasts_bulk.csv');sc=rna.rows(rna.OUT/'contrasts_sc.csv')
    index={(r['gene'],r['type'],r['time'],r['filter'],r['floor']):r for r in sc}
    target=[];sensitivity=[]
    for gene in ['CLRN1','STAT3']:
        for cell in list(rna.MARKERS)+['Nao_classificada']:
            for day in ['85','285']:
                for floor in ['0','1','5']:
                    pair=[]
                    for filt in ['primary','strict']:
                        row=index.get((gene,cell,day,filt,floor))
                        if row is None:
                            row=dict(dataset='GSE307923',etiology='PRPF31',type=cell,time=day,filter=filt,floor=floor,gene=gene,control='',affected='',effect='',scale='log2_CPM_mais1',eligible='0',n_units_a='1',n_units_b='1',p='',q='',status='insuficiente_menos20_celulas_em_algum_pool')
                        target.append(row);pair.append(row)
                    effects=[float(r['effect']) for r in pair if r['eligible']=='1']
                    status=rna.direction_status(effects) if len(effects)==2 else 'insufficient'
                    sensitivity.append(dict(gene=gene,type=cell,time=day,floor=floor,primary=pair[0]['effect'],strict=pair[1]['effect'],eligible_primary=pair[0]['eligible'],eligible_strict=pair[1]['eligible'],status_filters=status))
    rna.save(rna.OUT/'map_targets.csv',[r for r in bulk if r['gene'] in ['CLRN1','STAT3']]+target)
    rna.save(rna.OUT/'sensitivity_targets.csv',sensitivity)
    historical=rna.rows(rna.ROOT/'gene-expression/models.csv');checks=[]
    for r in bulk:
        if r['floor']!='0' or r['type']!='bulk' or r['dataset'] not in ['GSE148300','GSE206529']:continue
        if r['dataset']=='GSE148300':name=r['filter']+' vs controle · D150'
        else:name='Cys247X vs '+{'isogenico':'isogênico','assintomatico':'assintomático','control':'control'}[r['filter']]+' · D'+r['time']
        match=[h for h in historical if h['geo']==r['dataset'] and h['gene']==r['gene'] and h['contrast']==name]
        if match:checks.append(dict(dataset=r['dataset'],gene=r['gene'],contrast=name,effect_new=r['effect'],effect_history=match[0]['log2_ratio'],error_rounding=abs(float(r['effect'])-float(match[0]['log2_ratio']))))
    rna.save(rna.OUT/'reproduction_historical.csv',checks)
    if not checks or max(r['error_rounding'] for r in checks)>5.01e-6:raise ValueError("History parity failed")
    print('historical effects checked',len(checks),'maximum rounding difference',max(r['error_rounding'] for r in checks))
    parser=argparse.ArgumentParser();parser.add_argument('--compare-root',type=Path);args=parser.parse_args()
    if args.compare_root:
        records=[]
        for folder in ['results/phase4/rna','manifests/phase4']:
            for path in sorted((rna.ROOT/folder).glob('*')):
                if not path.is_file() or (folder.endswith('phase4') and not path.name.startswith('rna')) or path.name=='reproducibility.csv':continue
                rel=path.relative_to(rna.ROOT);other=args.compare_root/rel
                equal=other.exists() and path.read_bytes()==other.read_bytes()
                records.append(dict(file=str(rel),sha256=rna.digest(path),identical_na_copy=int(equal)))
        rna.save(rna.OUT/'reproducibility.csv',records)
        if not all(r['identical_na_copy'] for r in records):raise ValueError("Diverging products in copying")
        print('Deterministic artifacts',len(records))

if __name__=='__main__':main()
