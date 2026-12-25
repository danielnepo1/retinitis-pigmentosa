'Offline figure regenerated from versioned CSV files.'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from scripts.phase5_ext.rho import read, OUT

INK, TEAL, RUST = '#19354b', '#007a76', '#b74a2e'


def make():
    rows = [r for r in read(OUT/'pairs.csv') if r['dashboard']=='directed']
    results = {(r['dashboard'], r['split'],r['model']):float(r['mae'])
               for r in read(OUT/'performance.csv')}
    flag = {r['substitution'] for r in read(OUT/'margins.csv') if int(r['discordance_margins'])}
    plt.rcParams.update({'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,
                         'ytick.color':INK,'font.family':'DejaVu Sans','font.size':10})
    fig, (a,b) = plt.subplots(1,2,figsize=(12.5,5.9),gridspec_kw={'width_ratios':[1,1.09]})
    fig.subplots_adjust(top=.79,bottom=.24,left=.07,right=.967,wspace=.36)
    fig.text(.036,.924,'Surface rhodopsin and light-induced signaling',fontsize=20,weight='bold')
    fig.text(.037,.863,'A   |   Targeted yeast assay  ·  34 substitutions',weight='bold',fontsize=13)
    fig.text(.536,.863,'B   |   Mean absolute error by position',weight='bold',fontsize=13)
    for ax in a,b:
        ax.spines[['top','right','left']].set_visible(False)
        ax.spines['bottom'].set_color('#97b1b7')
        ax.tick_params(length=0,pad=6)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'))
        ax.grid(axis='x',lw=.6,color='#dae4e5')
        ax.set_axisbelow(True)
    a.set(xlim=(-.12,1.62),ylim=(-.19,2.78),xlabel='Composite trafficking in HEK293T (Manian)',
          ylabel='Normalized activation (Scott, WT = 1)')
    a.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'))
    a.axhline(.7,ls='--',lw=.9,color='#637c8f')
    a.axvline(.7,ls='--',lw=.9,color='#637c8f')
    for r in rows:
        x,y = float(r['T']),float(r['response'])
        k = r['substitution']
        color = RUST if k in flag else TEAL
        a.errorbar(x,y,yerr=float(r['semi_IC95']),fmt='o',ms=6,markeredgecolor='white',
                   markeredgewidth=.6,elinewidth=1.1,capsize=2,color=color,zorder=3)
        if k in flag:
            dx,dy = {'M39R':(-65,-6),'A164V':(13,-5),'L125R':(12,8),
                     'V345M':(10,-19),'T4K':(-56,8)}[k]
            a.annotate(k,(x,y),xytext=(dx,dy),textcoords='offset points',weight='bold',
                       color=RUST,fontsize=9,arrowprops=dict(arrowstyle='-',color=RUST,lw=.6))
    for i,(key,label,col) in enumerate([('M0','Mean','#7b8993'),('T','Trafficking',TEAL),
                                         ('B','Context','#6383bc'),('M3','Context + trafficking',RUST)]):
        values=[results[(p,mode,key)] for p,mode in [('directed','position'),
                 ('colonies','position'),('colonies','transfer')]]
        for j,v in enumerate(values):
            y = 2-j+.27-.18*i
            b.barh(y,v,height=.145,color=col,label=label if not j else None)
            b.text(v+.009,y,f'{v:.3f}',va='center',fontsize=9)
    b.set(yticks=[2,1,0],yticklabels=['Targeted\n33 positions','Colonies\n23 positions','Transfer\n20 positions'],
          xlim=(0,.596),ylim=(-.49,2.45),xlabel='Error on the test panel scale')
    b.legend(loc='upper left',bbox_to_anchor=(-.02,1.10),frameon=False,ncol=4,fontsize=8.5,
             handlelength=1.1,columnspacing=1)
    fig.text(.038,.102,'A   Dashed lines at 0.70. Vertical bars show the published CI. Five discrepancies (copper) persist with T ± 1.96 SE.',fontsize=10)
    fig.text(.038,.050,'B   The first two tests omit one position at a time. The last uses the targeted panel for training and excludes its positions from testing.',fontsize=10)
    fig.savefig(OUT/'function.png',dpi=155)
    plt.close(fig)


if __name__ == '__main__':
    make()
