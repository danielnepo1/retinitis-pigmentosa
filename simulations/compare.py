"""H02 confrontation with RNA and H04 mixtures with published functional data."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from model import HERE, SEED, ler, salvar, amostrar, curso, resumir

ARQUIVO='36f6ea2982859321057e3d595cb6eb86a6e23d3d33dad318b8ab4f715fff9be9'
DIR=HERE.parent/'gene-expression'


def composition():
    # Two sources of RNA, both fixed. The only variable is the relative mixture.
    expr={(r['geo'],r['cell'],r['gene']):float(r['median_cpm'])
          for r in ler(DIR/'expression.csv') if r['region']=='Combined'}
    genes=('CLRN1','STAT3')
    mod={(r['matrix'],r['contrast'],r['gene']):float(r['median_a'])/float(r['median_b'])
         for r in ler(DIR/'models.csv') if r['gene'] in genes
         and (r['matrix']=='RP2' or 'isogenic' in r['contrast'])}
    # Preserve the published row order across changes to cell labels.
    cell_order = ['Amacrines', 'Astrocytes', 'Rods', 'Bipolares', 'Cones', 'Endothelium',
                  'Ganglionares', 'Horizontais', 'Microglia']
    for geo,glia in [('GSE148077','Müller glia'),('GSE137537','Macroglia')]:
        c_g,s_g=(expr[geo,glia,g] for g in genes)
        for other in sorted({c for g,c,_ in expr if g==geo and c!=glia}, key=cell_order.index):
            c_b,s_b=(expr[geo,other,g] for g in genes)
            for matrix,contrast in sorted(set((k,c) for k,c,_ in mod)):
                fc,fs=(mod[matrix,contrast,g] for g in genes)
                # Admissible proportion analytical range. For c_b=0 limit
                # in p0=0 it is open, without influence on the descriptive conclusion.
                p0_max=(c_g/fc-c_b)/(c_g-c_b)
                assert 0<p0_max<1
                p0=np.array([0.,p0_max])
                p1=(fc*(c_b+(c_g-c_b)*p0)-c_b)/(c_g-c_b)
                calc=(s_b+(s_g-s_b)*p1)/(s_b+(s_g-s_b)*p0)
                yield dict(geo=geo,glia=glia,other_source=other,matrix=matrix,contrast=contrast,
                           ratio_clrn1=fc,ratio_stat3=fs,fraction_initial_max=p0_max,
                           stat3_min=calc.min(),stat3_max=calc.max(),
                           compatible=int(calc.min()<=fs<=calc.max()))


def agregar(path):
    assert sha256(path.read_bytes()).hexdigest()==ARQUIVO
    data=[x for x in ler(path) if x['consequence']=='missense'
          and x['ClinVar_one_star_in_same_pos_aa']=='Pathogenic']
    assert len(data)==115
    for lim in (.5,.7,.8,None):
        # The difference column corresponds to the assay Octant; the composite score
        # includes this assay. Selection by initial score can induce bias.
        count=Counter()
        for r in data:
            if lim is not None and float(r['composite_score'])>=lim:continue
            delta=float(r['YC-001 minus Vehicle'])
            count[(round(min(1.,max(0.,delta)),2),r['Treatment significance'])]+=1
        for (d,sig),n in sorted(count.items()):
            yield dict(limit=lim or 'all',delta_limited=d,significance_original=sig,n=n)


def trafficking(frequencias):
    p=amostrar(10000,'intermediate')
    ref=curso(p)[5]
    for lim in ['0.5','0.7','0.8','all']:
        cells=[x for x in frequencias if x['limit']==lim]
        delta=np.repeat([float(x['delta_limited']) for x in cells],[int(x['n']) for x in cells])
        sig=sum(int(x['n']) for x in cells if x['significance_original']=='Yes')
        x=np.random.default_rng(SEED+4).choice(delta,size=10000)
        for s in (.25,.5,.75,1.):
            curva=curso(dict(p,trafego=x,estabilidade=s),(4,))[5]
            yield dict(limit=lim,variants=len(delta),signal_original=sig,stability=s,
                       delta_rods=np.median(curva[:,1]-ref[:,1]),
                       **resumir(curva[:,0]-ref[:,0]))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-rho',type=Path,help="Table S1 by Manian et al., without changes")
    args=parser.parse_args()
    if args.source_rho:
        salvar('rho_frequencies.csv',list(agregar(args.source_rho)))
    salvar('rho_scenarios.csv',list(trafficking(ler(HERE/'rho_frequencies.csv'))))
    salvar('mixtures.csv',list(composition()))
