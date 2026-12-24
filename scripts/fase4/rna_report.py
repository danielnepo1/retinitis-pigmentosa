"""Complete the target grid and report failed filters without reanalysing cells."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import rna

def main():
    bulk=rna.rows(rna.OUT/'contrastes_bulk.csv');sc=rna.rows(rna.OUT/'contrastes_sc.csv')
    index={(r['gene'],r['tipo'],r['tempo'],r['filtro'],r['piso']):r for r in sc}
    target=[];sensitivity=[]
    for gene in ['CLRN1','STAT3']:
        for cell in list(rna.MARKERS)+['Nao_classificada']:
            for day in ['85','285']:
                for floor in ['0','1','5']:
                    pair=[]
                    for filt in ['principal','estrito']:
                        row=index.get((gene,cell,day,filt,floor))
                        if row is None:
                            row=dict(dataset='GSE307923',etiologia='PRPF31',tipo=cell,tempo=day,filtro=filt,piso=floor,gene=gene,controle='',afetado='',efeito='',escala='log2_CPM_mais1',elegivel='0',n_unidades_a='1',n_unidades_b='1',p='',q='',status='insuficiente_menos20_celulas_em_algum_pool')
                        target.append(row);pair.append(row)
                    effects=[float(r['efeito']) for r in pair if r['elegivel']=='1']
                    status=rna.direction_status(effects) if len(effects)==2 else 'insuficiente'
                    sensitivity.append(dict(gene=gene,tipo=cell,tempo=day,piso=floor,principal=pair[0]['efeito'],estrito=pair[1]['efeito'],elegivel_principal=pair[0]['elegivel'],elegivel_estrito=pair[1]['elegivel'],status_filtros=status))
    rna.save(rna.OUT/'mapa_alvos.csv',[r for r in bulk if r['gene'] in ['CLRN1','STAT3']]+target)
    rna.save(rna.OUT/'sensibilidade_alvos.csv',sensitivity)
    historical=rna.rows(rna.ROOT/'expressao-genica/modelos.csv');checks=[]
    for r in bulk:
        if r['piso']!='0' or r['tipo']!='bulk' or r['dataset'] not in ['GSE148300','GSE206529']:continue
        if r['dataset']=='GSE148300':name=r['filtro']+' vs controle · D150'
        else:name='Cys247X vs '+{'isogenico':'isogênico','assintomatico':'assintomático','controle':'controle'}[r['filtro']]+' · D'+r['tempo']
        match=[h for h in historical if h['geo']==r['dataset'] and h['gene']==r['gene'] and h['contraste']==name]
        if match:checks.append(dict(dataset=r['dataset'],gene=r['gene'],contraste=name,efeito_novo=r['efeito'],efeito_historico=match[0]['log2_razao'],erro_arredondamento=abs(float(r['efeito'])-float(match[0]['log2_razao']))))
    rna.save(rna.OUT/'reproducao_historica.csv',checks)
    if not checks or max(r['erro_arredondamento'] for r in checks)>5.01e-6:raise ValueError('Paridade historica falhou')
    print('historical effects checked',len(checks),'maximum rounding difference',max(r['erro_arredondamento'] for r in checks))
    parser=argparse.ArgumentParser();parser.add_argument('--compare-root',type=Path);args=parser.parse_args()
    if args.compare_root:
        records=[]
        for folder in ['resultados/fase4/rna','manifests/fase4']:
            for path in sorted((rna.ROOT/folder).glob('*')):
                if not path.is_file() or (folder.endswith('fase4') and not path.name.startswith('rna')) or path.name=='reproducibilidade.csv':continue
                rel=path.relative_to(rna.ROOT);other=args.compare_root/rel
                equal=other.exists() and path.read_bytes()==other.read_bytes()
                records.append(dict(arquivo=str(rel),sha256=rna.digest(path),identico_na_copia=int(equal)))
        rna.save(rna.OUT/'reproducibilidade.csv',records)
        if not all(r['identico_na_copia'] for r in records):raise ValueError('Produtos divergentes na copia')
        print('Deterministic artifacts',len(records))

if __name__=='__main__':main()
