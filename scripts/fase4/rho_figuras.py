"""Figuras dos contrastes pré-especificados e diagnóstico de retreino."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from scripts.fase4.rho_dados import OUT, read

INK, GREEN, RED, GREY = '#162d43', '#07776c', '#ac4525', '#51697c'
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'text.color':INK,
                     'axes.labelcolor':INK, 'xtick.color':GREY,'ytick.color':GREY,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.spines.left':False, 'axes.spines.bottom':False,
                     'axes.titleweight':'bold', 'axes.titlepad':15})


def setup(title, note, n=2, height=5, width=11):
    fig, axes = plt.subplots(1, n, figsize=(width, height), squeeze=False)
    fig.subplots_adjust(left=.09, right=.965, bottom=.23, top=.72, wspace=.34)
    fig.text(.04,.91,title,fontsize=16,weight='bold')
    fig.text(.04,.84, note,fontsize=11,color=GREY)
    for ax in axes.flat:
        ax.set_axisbelow(True)
        ax.grid(axis='both',color='#e2eaef',lw=.8)
        fmt = FuncFormatter(lambda x, _: f'{x:g}'.replace('.',',').replace('-', '−'))
        ax.xaxis.set_major_formatter(fmt)
        ax.yaxis.set_major_formatter(fmt)
    return fig, axes[0]


def save(fig, file, note):
    fig.text(.04,.045,note,fontsize=9,color=GREY)
    fig.savefig(OUT/file,dpi=150)
    plt.close(fig)


def run():
    matrix = {r['troca']:r for r in read(OUT/'matriz.csv')}
    rows = [r for r in read(OUT/'predicoes.csv') if r['ensaio']=='Roushar' and r['recorte']=='total']
    t = np.array([float(matrix[r['troca']]['Manian_T']) for r in rows])
    p = np.array([float(r['M3']) for r in rows])
    y = np.array([float(r['observado']) for r in rows])
    fig,(a,b) = setup('RHO  |  Dois ensaios de superfície',
                       '119 substituições em 86 posições  •  Um ponto por troca de aminoácido')
    a.set_title('Concordância entre estudos',loc='left')
    a.scatter(t,y,s=20,c=GREEN,alpha=.72,edgecolors='white',lw=.4)
    a.set_xlabel('Tráfego composto de Manian')
    a.set_ylabel('Superfície Apo de Roushar (log₁₀)')
    b.set_title('Erro em posições retidas',loc='left')
    b.axhline(0,c=GREY,lw=1)
    b.scatter(p,y-p,s=20,c=GREY,alpha=.65,edgecolors='white',lw=.4)
    b.set_xlabel('Previsão M3 (log₁₀)')
    b.set_ylabel('Observado − previsto (log₁₀)')
    b.set_ylim(-.55,.52)
    b.margins(x=.11)
    for i in np.argsort(-abs(y-p))[:3]:
        b.scatter(p[i],y[i]-p[i],c=RED,s=24)
        b.annotate(rows[i]['troca'],(p[i],y[i]-p[i]),xytext=(4,5 if y[i]>p[i] else -12),
                   textcoords='offset points',fontsize=9,color=RED)
    save(fig,'concordancia.png','Apo é a intensidade basal de superfície. Os maiores resíduos indicam discrepância entre ensaios e modelo, sem medir sinalização.')
    fig,(a,b) = setup('RHO  |  Separar o escore não reduziu o erro',
        'Roushar  •  Erro absoluto médio (MAE) em log₁₀ de fluorescência, com peso igual por posição',
        height=5.6, width=12)
    fig.subplots_adjust(wspace=.64,left=.135,top=.69)
    a.set_title('Uma posição retida por vez',loc='left')
    stats = {r['modelo']:r for r in read(OUT/'desempenho.csv')
             if r['ensaio']=='Roushar' and r['recorte']=='total'}
    labels = {'M0':'Média','M1':'Posição','M2':'Química','B':'B · ambas','F':'B + fundo',
              'D':'B + desvio','M3':'B + escore','S':'B + fundo + desvio'}
    for i,k in enumerate(labels):
        r=stats[k]
        a.hlines(i,float(r['li95']),float(r['ls95']),color=GREY,lw=1.7)
        a.scatter(float(r['mae']),i,c=GREEN if k in ('M3','S') else INK,s=38,zorder=3)
    a.set_yticks(range(8),labels.values())
    a.set_ylim(7.6,-.6)
    a.set_xlim(0,.60)
    a.set_xlabel('MAE e intervalo de 95% · menor é melhor')
    b.set_title('Ganho ao separar fundo e desvio',loc='left')
    b.axvline(0,c=INK,lw=1)
    gains=[r for r in read(OUT/'ganho.csv') if r['comparador']=='M3' and r['ampliado']=='S']
    gains += read(OUT/'retreino_exploratorio.csv')[:1]
    for i,r in enumerate(gains):
        b.hlines(i,float(r['li95']),float(r['ls95']),color=GREY,lw=1.7)
        b.scatter(float(r['ganho_mae' if i<5 else 'ganho']),i,c=GREY if i==5 else RED,s=38,zorder=3)
    b.set_yticks(range(6),['Posição','Segmento','Fora da janela','Dois métodos','Sem pares prévios','Com retreino*'])
    b.set_ylim(5.6,-.6)
    b.set_xlabel('MAE do M3 − MAE do S · positivo favorece S')
    b.set_xticks([-.03,-.02,-.01,0,.01])
    save(fig,'desempenho.png','Intervalos nominais por posição. *Análise exploratória com novo ajuste a cada amostra. Os intervalos ajustados dos três contrastes estão em ganho.csv.')


if __name__ == '__main__':
    run()
