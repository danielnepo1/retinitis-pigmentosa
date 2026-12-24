"""Confronto de H02 com misturas de RNA e H04 com dados funcionais publicados."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from modelo import HERE, SEED, ler, salvar, amostrar, curso, resumir

ARQUIVO='36f6ea2982859321057e3d595cb6eb86a6e23d3d33dad318b8ab4f715fff9be9'
DIR=HERE.parent/'expressao-genica'


def composicao():
    # Duas fontes de RNA, ambas fixas. A única variável é a mistura relativa.
    expr={(r['geo'],r['celula'],r['gene']):float(r['mediana_cpm'])
          for r in ler(DIR/'expressao.csv') if r['regiao']=='Conjunto'}
    genes=('CLRN1','STAT3')
    mod={(r['matriz'],r['contraste'],r['gene']):float(r['mediana_a'])/float(r['mediana_b'])
         for r in ler(DIR/'modelos.csv') if r['gene'] in genes
         and (r['matriz']=='RP2' or 'isogênico' in r['contraste'])}
    for geo,glia in [('GSE148077','Glia de Müller'),('GSE137537','Macroglia')]:
        c_g,s_g=(expr[geo,glia,g] for g in genes)
        for other in sorted({c for g,c,_ in expr if g==geo and c!=glia}):
            c_b,s_b=(expr[geo,other,g] for g in genes)
            for matriz,contraste in sorted(set((k,c) for k,c,_ in mod)):
                fc,fs=(mod[matriz,contraste,g] for g in genes)
                # Faixa analítica de proporções admissíveis. Para c_b=0 o limite
                # em p0=0 é aberto, sem influência na conclusão descritiva.
                p0_max=(c_g/fc-c_b)/(c_g-c_b)
                assert 0<p0_max<1
                p0=np.array([0.,p0_max])
                p1=(fc*(c_b+(c_g-c_b)*p0)-c_b)/(c_g-c_b)
                calc=(s_b+(s_g-s_b)*p1)/(s_b+(s_g-s_b)*p0)
                yield dict(geo=geo,glia=glia,outra_fonte=other,matriz=matriz,contraste=contraste,
                           razao_clrn1=fc,razao_stat3=fs,fracao_inicial_max=p0_max,
                           stat3_min=calc.min(),stat3_max=calc.max(),
                           compativel=int(calc.min()<=fs<=calc.max()))


def agregar(path):
    assert sha256(path.read_bytes()).hexdigest()==ARQUIVO
    data=[x for x in ler(path) if x['consequence']=='missense'
          and x['ClinVar_one_star_in_same_pos_aa']=='Pathogenic']
    assert len(data)==115
    for lim in (.5,.7,.8,None):
        # A coluna de diferença corresponde ao ensaio Octant; o escore composto
        # inclui esse ensaio. A seleção pelo escore inicial pode induzir viés.
        count=Counter()
        for r in data:
            if lim is not None and float(r['composite_score'])>=lim:continue
            delta=float(r['YC-001 minus Vehicle'])
            count[(round(min(1.,max(0.,delta)),2),r['Treatment significance'])]+=1
        for (d,sig),n in sorted(count.items()):
            yield dict(limite=lim or 'todos',delta_limitado=d,significancia_original=sig,n=n)


def trafego(frequencias):
    p=amostrar(10000,'intermediário')
    ref=curso(p)[5]
    for lim in ['0.5','0.7','0.8','todos']:
        celulas=[x for x in frequencias if x['limite']==lim]
        delta=np.repeat([float(x['delta_limitado']) for x in celulas],[int(x['n']) for x in celulas])
        sig=sum(int(x['n']) for x in celulas if x['significancia_original']=='Yes')
        x=np.random.default_rng(SEED+4).choice(delta,size=10000)
        for s in (.25,.5,.75,1.):
            curva=curso(dict(p,trafego=x,estabilidade=s),(4,))[5]
            yield dict(limite=lim,variantes=len(delta),sinal_original=sig,estabilidade=s,
                       delta_bastonetes=np.median(curva[:,1]-ref[:,1]),
                       **resumir(curva[:,0]-ref[:,0]))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--fonte-rho',type=Path,help='Tabela S1 de Manian et al., sem alterações')
    args=parser.parse_args()
    if args.fonte_rho:
        salvar('rho_frequencias.csv',list(agregar(args.fonte_rho)))
    salvar('rho_cenarios.csv',list(trafego(ler(HERE/'rho_frequencias.csv'))))
    salvar('misturas.csv',list(composicao()))
