'Prespecified contrasts and exploratory retraining diagnostics.'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from scripts.phase4.rho_data import OUT, read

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
        fmt = FuncFormatter(lambda x, _: f'{x:g}'.replace('-', '−'))
        ax.xaxis.set_major_formatter(fmt)
        ax.yaxis.set_major_formatter(fmt)
    return fig, axes[0]


def save(fig, file, note):
    fig.text(.04,.045,note,fontsize=9,color=GREY)
    fig.savefig(OUT/file,dpi=150)
    plt.close(fig)


def run():
    matrix = {r['substitution']:r for r in read(OUT/'matrix.csv')}
    rows = [r for r in read(OUT/'predictions.csv') if r['assay']=='Roushar' and r['subset']=='total']
    t = np.array([float(matrix[r['substitution']]['Manian_T']) for r in rows])
    p = np.array([float(r['M3']) for r in rows])
    y = np.array([float(r['observed']) for r in rows])
    fig,(a,b) = setup('RHO  |  Two surface expression assays',
                       '119 substitutions at 86 positions  •  One point per amino acid substitution')
    a.set_title('Agreement between studies',loc='left')
    a.scatter(t,y,s=20,c=GREEN,alpha=.72,edgecolors='white',lw=.4)
    a.set_xlabel('Manian composite trafficking score')
    a.set_ylabel('Roushar Apo surface level (log₁₀)')
    b.set_title('Errors at held-out positions',loc='left')
    b.axhline(0,c=GREY,lw=1)
    b.scatter(p,y-p,s=20,c=GREY,alpha=.65,edgecolors='white',lw=.4)
    b.set_xlabel('M3 prediction (log₁₀)')
    b.set_ylabel('Observed − predicted (log₁₀)')
    b.set_ylim(-.55,.52)
    b.margins(x=.11)
    for i in np.argsort(-abs(y-p))[:3]:
        b.scatter(p[i],y[i]-p[i],c=RED,s=24)
        b.annotate(rows[i]['substitution'],(p[i],y[i]-p[i]),xytext=(4,5 if y[i]>p[i] else -12),
                   textcoords='offset points',fontsize=9,color=RED)
    save(fig,'agreement.png','Apo denotes baseline surface intensity. The largest residuals reflect model and assay discrepancies. Signaling was not measured.')
    fig,(a,b) = setup('RHO  |  Splitting the score did not reduce error',
        'Roushar  •  Mean absolute error (MAE) in log₁₀ fluorescence, with equal weight per position',
        height=5.6, width=12)
    fig.subplots_adjust(wspace=.64,left=.135,top=.69)
    a.set_title('One held-out position at a time',loc='left')
    stats = {r['model']:r for r in read(OUT/'performance.csv')
             if r['assay']=='Roushar' and r['subset']=='total'}
    labels = {'M0':'Mean','M1':'Position','M2':'Chemistry','B':'B · both','F':'B + baseline',
              'D':'B + deviation','M3':'B + score','S':'B + both terms'}
    for i,k in enumerate(labels):
        r=stats[k]
        a.hlines(i,float(r['li95']),float(r['ls95']),color=GREY,lw=1.7)
        a.scatter(float(r['mae']),i,c=GREEN if k in ('M3','S') else INK,s=38,zorder=3)
    a.set_yticks(range(8),labels.values())
    a.set_ylim(7.6,-.6)
    a.set_xlim(0,.60)
    a.set_xlabel('MAE and 95% interval · lower is better')
    b.set_title('Gain from splitting the score',loc='left')
    b.axvline(0,c=INK,lw=1)
    gains=[r for r in read(OUT/'gain.csv') if r['comparator']=='M3' and r['expanded']=='S']
    gains += read(OUT/'refitting_exploratory.csv')[:1]
    for i,r in enumerate(gains):
        b.hlines(i,float(r['li95']),float(r['ls95']),color=GREY,lw=1.7)
        b.scatter(float(r['gain_mae' if i<5 else 'gain']),i,c=GREY if i==5 else RED,s=38,zorder=3)
    b.set_yticks(range(6),['Position','Segment','Outside window','Two methods','No previous pairs','Retrained*'])
    b.set_ylim(5.6,-.6)
    b.set_xlabel('M3 MAE − S MAE · positive favors S')
    b.set_xticks([-.03,-.02,-.01,0,.01])
    save(fig,'performance.png','Nominal intervals by position. *Exploratory analysis with refitting in each sample. The gain table lists adjusted intervals for all three contrasts.')


if __name__ == '__main__':
    run()
