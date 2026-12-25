"""Figuras de transferência de RHO e de contrastes por doador de IDUA."""
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from scripts.fase4.rho_dados import BASE, read

OUT = BASE/"resultados/fase5"
NAVY, TEAL, RUST = "#183547", "#00796F", "#AD481F"
plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":10,
                     "text.color":NAVY, "axes.labelcolor":NAVY,
                     "ytick.color":NAVY, "xtick.color":NAVY, "axes.spines.top":False,
                     "axes.spines.right":False, "axes.spines.left":False,
                     "axes.edgecolor":"#9BADB9", "axes.titleweight":"bold"})


def render(fig, path, note):
    fig.text(.04,.035,note,fontsize=9,color="#436171")
    fig.savefig(OUT/path, dpi=165, bbox_inches="tight", pad_inches=.18,
                metadata={"Software":"RP Fase 5"})
    plt.close(fig)


def interval(ax, i, row, fields, color):
    value,low,high = [float(row[k]) for k in fields]
    ax.plot([low,high],[i,i],color=color,lw=2.2)
    ax.scatter(value,i,c=color,s=48,zorder=4)


def rho():
    items = [r for r in read(OUT/"rho/contrastes.csv") if r["ajuste"]=="dois_basais"]
    fig, (ax, b) = plt.subplots(1,2,figsize=(11.4,4.65), gridspec_kw={"width_ratios":[1.15,1]})
    fig.subplots_adjust(left=.175,right=.98,top=.78,bottom=.26,wspace=.34)
    fig.text(.035,.93,"RHO    /    O que a resposta a YC-001 acrescenta à previsão de superfície?",
             fontsize=14,weight="bold")
    labels = ["McKee · posição","McKee · segmento","McKee → Roushar","Roushar · posição","Temperatura¹"]
    ax.set_title("Redução do erro absoluto médio",loc="left",pad=14,fontsize=11)
    ax.axvline(0,ls="--",color=NAVY,lw=.9)
    for i,row in enumerate(items):
        interval(ax, i, row, ("ganho_mae","li95","ls95"), RUST if i == 2 else TEAL)
    ax.set_yticks(range(len(items)),labels)
    ax.set_ylim(4.6,-.6)
    ax.set_xlim(-.051,.022)
    ax.tick_params(axis="y",length=0,pad=9)
    ax.set_xlabel("MAE basal − ampliado  ·  log₂ da razão")
    ax.grid(axis="x",alpha=.18)
    ext=[r for r in read(OUT/"rho/predicoes.csv") if r["painel"]=="Transporte" and r["ajuste"]=="dois_basais"]
    b.set_title("Teste externo · 102 trocas",loc="left",pad=14,fontsize=11)
    b.plot([-.5,1.2],[-.5,1.2],color=NAVY,ls="--",lw=1,label="Igualdade")
    b.scatter([float(r["observado"]) for r in ext],[float(r["A"]) for r in ext],
              c=TEAL,alpha=.72,s=20,edgecolors="none")
    b.set(xlabel="Observado · log₂ (+Ret / Apo)",ylabel="Previsto · log₂ (+Ret / Apo)",
          xlim=(-.5,1.2),ylim=(-.5,1.2))
    b.grid(alpha=.18)
    b.legend(loc="upper left",frameon=False)
    render(fig,"rho/transferencia.png","Ganho positivo favorece incluir o delta. Barras de 95% por posição com previsões fixas. ¹ Razão 27/37 °C, secundária.\nFontes    Manian, McKee e Roushar  ·  Em cada teste o modelo usa dois basais e termos quadráticos.")


def idua():
    rows=[r for r in read(OUT/"idua/contrastes.csv") if r["regiao"]=="conjunto"
          and r["minimo"]=="20" and r["gene"]=="IDUA"]
    fig,ax=plt.subplots(figsize=(9.2,4.7))
    fig.subplots_adjust(left=.235,right=.89,top=.78,bottom=.27)
    fig.text(.035,.92,"IDUA    /    RNA em fotorreceptores em relação a bipolares",fontsize=14,weight="bold")
    ax.axvline(0,ls="--",color=NAVY,linewidth=.9)
    labels=[]
    for j,r in enumerate(rows):
        labels.append(("Menon" if r["estudo"]=="GSE137537" else "Yan")+" · "+r["classe"].lower())
        interval(ax,j,r,("mediana","menor","maior"), TEAL if r["classe"]=="Bastonetes" else RUST)
        ax.text(4.98,j,r["acima"]+" / "+r["pares"],va="center",fontsize=10,weight="bold")
    ax.text(4.98,-.7,"Acima",weight="bold")
    ax.set_yticks(range(len(rows)),labels)
    ax.tick_params(axis="y",length=0,pad=9)
    ax.set(ylim=(3.6,-.65),xlim=(-3.65,4.85),xlabel="log₂ [(CPM da classe + 1) / (CPM das bipolares + 1)]")
    ax.grid(axis="x",alpha=.15)
    render(fig,"idua/por_classe.png","Ponto e linha mostram mediana e amplitude entre doadores pareados. À direita, quantos têm contraste positivo.\nGSE137537 e GSE148077  ·  Mínimo de 20 células por classe e doador. RNA raro e sensível à captura.")


if __name__ == "__main__":
    rho()
    idua()
