'RHO transfer and paired IDUA donor contrasts.'
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from scripts.phase4.rho_data import BASE, read

OUT = BASE/'results/phase5'
NAVY, TEAL, RUST = "#183547", "#00796F", "#AD481F"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10,
                     "text.color":NAVY, "axes.labelcolor":NAVY,
                     "ytick.color":NAVY, "xtick.color":NAVY, "axes.spines.top":False,
                     "axes.spines.right":False, "axes.spines.left":False,
                     "axes.edgecolor":"#9BADB9", "axes.titleweight":"bold"})


def render(fig, path, note):
    fig.text(.04,.035,note,fontsize=9,color="#436171")
    fig.savefig(OUT/path, dpi=165, bbox_inches="tight", pad_inches=.18,
                metadata={"Software":'RP Phase 5'})
    plt.close(fig)


def interval(ax, i, row, fields, color):
    value,low,high = [float(row[k]) for k in fields]
    ax.plot([low,high],[i,i],color=color,lw=2.2)
    ax.scatter(value,i,c=color,s=48,zorder=4)


def rho():
    items = [r for r in read(OUT/'rho/contrasts.csv') if r['fit']=='two_baseline']
    fig, (ax, b) = plt.subplots(1,2,figsize=(11.4,4.65), gridspec_kw={"width_ratios":[1.15,1]})
    fig.subplots_adjust(left=.175,right=.98,top=.78,bottom=.26,wspace=.34)
    fig.text(.035,.93,'RHO    /    Does the response to YC-001 help predict surface expression?',
             fontsize=14,weight="bold")
    labels = ['McKee · position','McKee · segment',"McKee → Roushar",'Roushar · position','Temperature¹']
    ax.set_title('Reduction in mean absolute error',loc="left",pad=14,fontsize=11)
    ax.axvline(0,ls="--",color=NAVY,lw=.9)
    for i,row in enumerate(items):
        interval(ax, i, row, ('gain_mae',"li95","ls95"), RUST if i == 2 else TEAL)
    ax.set_yticks(range(len(items)),labels)
    ax.set_ylim(4.6,-.6)
    ax.set_xlim(-.051,.022)
    ax.tick_params(axis="y",length=0,pad=9)
    ax.set_xlabel('Baseline − extended MAE  ·  log₂ ratio')
    ax.grid(axis="x",alpha=.18)
    ext=[r for r in read(OUT/'rho/predictions.csv') if r['dashboard']=='Transport' and r['fit']=='two_baseline']
    b.set_title('External test · 102 substitutions',loc="left",pad=14,fontsize=11)
    b.plot([-.5,1.2],[-.5,1.2],color=NAVY,ls="--",lw=1,label='Equality')
    b.scatter([float(r['observed']) for r in ext],[float(r["A"]) for r in ext],
              c=TEAL,alpha=.72,s=20,edgecolors="none")
    b.set(xlabel='Observed · log₂ (+Ret / Apo)',ylabel='Predicted · log₂ (+Ret / Apo)',
          xlim=(-.5,1.2),ylim=(-.5,1.2))
    b.grid(alpha=.18)
    b.legend(loc="upper left",frameon=False)
    render(fig,'rho/transfer.png','Positive gains favor adding the delta. Position-level 95% intervals use fixed predictions. ¹ Secondary 27/37 °C ratio.\nSources    Manian, McKee and Roushar  ·  Each model uses two baseline values and quadratic terms.')


def idua():
    rows=[r for r in read(OUT/'idua/contrasts.csv') if r['region']=='set'
          and r['minimum']=="20" and r["gene"]=="IDUA"]
    fig,ax=plt.subplots(figsize=(9.2,4.7))
    fig.subplots_adjust(left=.235,right=.89,top=.78,bottom=.27)
    fig.text(.035,.92,'IDUA    /    RNA in photoreceptors relative to bipolar cells',fontsize=14,weight="bold")
    ax.axvline(0,ls="--",color=NAVY,linewidth=.9)
    labels=[]
    for j,r in enumerate(rows):
        labels.append(("Menon" if r['study']=="GSE137537" else "Yan")+" · "+r['class'].lower().replace('rods',"rods"))
        interval(ax,j,r,('median','lower','greater'), TEAL if r['class']=="Rods" else RUST)
        ax.text(4.98,j,r['above']+" / "+r['pairs'],va="center",fontsize=10,weight="bold")
    ax.text(4.98,-.7,'Above',weight="bold")
    ax.set_yticks(range(len(rows)),labels)
    ax.tick_params(axis="y",length=0,pad=9)
    ax.set(ylim=(3.6,-.65),xlim=(-3.65,4.85),xlabel='log₂ [(class CPM + 1) / (bipolar cell CPM + 1)]')
    ax.grid(axis="x",alpha=.15)
    render(fig,'idua/by_class.png','Median and range across paired donors. Counts at right show donors with positive contrasts.\nGSE137537 and GSE148077  ·  ≥20 cells per class per donor. Rare RNA is sensitive to capture efficiency.')


if __name__ == "__main__":
    rho()
    idua()
