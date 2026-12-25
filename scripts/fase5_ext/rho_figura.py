"""Figura regenerada dos CSV versionados, sem consulta à rede."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scripts.fase5_ext.rho import read, OUT

INK, TEAL, RUST = '#19354b', '#007a76', '#b74a2e'


def make():
    rows = [r for r in read(OUT/'pares.csv') if r['painel']=='dirigido']
    results = {(r['painel'], r['particao'],r['modelo']):float(r['mae'])
               for r in read(OUT/'desempenho.csv')}
    flag = {r['troca'] for r in read(OUT/'margens.csv') if int(r['discordancia_margens'])}
    plt.rcParams.update({'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,
                         'ytick.color':INK,'font.family':'DejaVu Sans','font.size':10})
    fig, (a,b) = plt.subplots(1,2,figsize=(12.5,5.9),gridspec_kw={'width_ratios':[1,1.09]})
    fig.subplots_adjust(top=.79,bottom=.24,left=.07,right=.967,wspace=.36)
    fig.text(.036,.924,'Rodopsina na superfície e sinalização sob luz',fontsize=20,weight='bold')
    fig.text(.037,.863,'A   |   Ensaio dirigido em levedura  ·  34 trocas',weight='bold',fontsize=13)
    fig.text(.536,.863,'B   |   Erro absoluto médio por posição',weight='bold',fontsize=13)
    for ax in a,b:
        ax.spines[['top','right','left']].set_visible(False)
        ax.spines['bottom'].set_color('#97b1b7')
        ax.tick_params(length=0,pad=6)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
        ax.grid(axis='x',lw=.6,color='#dae4e5')
        ax.set_axisbelow(True)
    a.set(xlim=(-.12,1.62),ylim=(-.19,2.78),xlabel='Tráfego composto em HEK293T (Manian)',
          ylabel='Ativação normalizada (Scott, WT = 1)')
    a.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
    a.axhline(.7,ls='--',lw=.9,color='#637c8f')
    a.axvline(.7,ls='--',lw=.9,color='#637c8f')
    for r in rows:
        x,y = float(r['T']),float(r['resposta'])
        k = r['troca']
        color = RUST if k in flag else TEAL
        a.errorbar(x,y,yerr=float(r['semi_IC95']),fmt='o',ms=6,markeredgecolor='white',
                   markeredgewidth=.6,elinewidth=1.1,capsize=2,color=color,zorder=3)
        if k in flag:
            dx,dy = {'M39R':(-65,-6),'A164V':(13,-5),'L125R':(12,8),
                     'V345M':(10,-19),'T4K':(-56,8)}[k]
            a.annotate(k,(x,y),xytext=(dx,dy),textcoords='offset points',weight='bold',
                       color=RUST,fontsize=9,arrowprops=dict(arrowstyle='-',color=RUST,lw=.6))
    for i,(key,label,col) in enumerate([('M0','Média','#7b8993'),('T','Tráfego',TEAL),
                                         ('B','Contexto','#6383bc'),('M3','Contexto + tráfego',RUST)]):
        values=[results[(p,mode,key)] for p,mode in [('dirigido','posição'),
                 ('colônias','posição'),('colônias','transferência')]]
        for j,v in enumerate(values):
            y = 2-j+.27-.18*i
            b.barh(y,v,height=.145,color=col,label=label if not j else None)
            b.text(v+.009,y,f'{v:.3f}'.replace('.',','),va='center',fontsize=9)
    b.set(yticks=[2,1,0],yticklabels=['Dirigido\n33 posições','Colônias\n23 posições','Transferência\n20 posições'],
          xlim=(0,.596),ylim=(-.49,2.45),xlabel='Erro na escala do painel de teste')
    b.legend(loc='upper left',bbox_to_anchor=(-.02,1.10),frameon=False,ncol=4,fontsize=8.5,
             handlelength=1.1,columnspacing=1)
    fig.text(.038,.102,'A   Tracejados em 0,70. Barras verticais mostram o IC publicado. Em cobre, cinco discordâncias persistem com T ± 1,96 EP.',fontsize=10)
    fig.text(.038,.050,'B   As duas primeiras avaliações omitem uma posição por vez. Na última, o treino usa o painel dirigido e o teste exclui suas posições.',fontsize=10)
    fig.savefig(OUT/'funcao.png',dpi=155)
    plt.close(fig)


if __name__ == '__main__':
    make()
