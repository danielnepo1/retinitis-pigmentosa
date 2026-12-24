"""Intervalos de sensibilidade descritivos e controle de profundidade da extensão glial."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
from rna_matrizes import OUT, rows


def pt(value, _):
    return f"{value:g}".replace(".", ",").replace("-", "−")


def plot():
    ink, gray, teal, ochre = "#102942", "#476171", "#00736F", "#B9561D"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "axes.labelcolor": ink,
                         "ytick.color": ink, "xtick.color": gray, "font.size": 11})
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.8, 6.2))
    fig.subplots_adjust(left=0.13, right=0.967, top=0.72, bottom=0.29, wspace=0.58)
    fig.text(0.035, 0.92, "Glia de Müller  |  Direção do RNA e sensibilidade à captura",
             fontsize=19, fontweight="bold")
    fig.text(0.035, 0.86, "Comparações descritivas de organoides e culturas. Os protocolos e as unidades diferem entre os painéis.",
             fontsize=12, color=gray)
    for ax in [a, b]:
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#DCE6EC")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8)
        ax.xaxis.set_major_formatter(FuncFormatter(pt))
        ax.axvline(0, color=gray, lw=1.2)
        ax.set_ylim(-0.59, 3.48)
    a.set_title("A    CLRN1 em glia putativa", loc="left", fontsize=14, weight="bold", pad=17)
    data = [r for r in rows(OUT / "contrastes.csv") if r["gene"] == "CLRN1" and r["classe"] == "Glia_de_Muller"]
    alt = {r["grupo"]: float(r["log2_razao"]) for r in rows(OUT / "sox9_vim_contrastes.csv")
           if r["gene"] == "CLRN1"}
    for y, group in enumerate(["USH1C-1", "G8", "E11", "B7"]):
        row = {r["filtro"]: r for r in data if r["grupo"] == group}
        primary = row["principal"]
        a.hlines(y + 0.16, float(primary["minimo"]), float(primary["maximo"]), color=teal, lw=2)
        a.plot(float(primary["log2_razao"]), y + 0.16, "o", color=teal, ms=8)
        a.plot(float(row["estrito"]["log2_razao"]), y-0.08, "s", color=ink, ms=5.5)
        a.plot(alt[group], y-0.30, "D", color=ochre, ms=6)
    a.set_yticks(range(4), ["USH1C · S35", "USH2A · G8", "USH2A · E11", "USH2A · B7"])
    a.set_xticks([0, 0.5, 1, 1.5, 2, 2.5])
    a.set_xlim(-0.1, 2.8)
    a.set_xlabel("log₂ [(CPM mediano alterado + 1) / (controle + 1)]", labelpad=10)
    b.set_title("B    ASCL1 em culturas humanas", loc="left", fontsize=14, weight="bold", pad=17)
    depth = rows(OUT / "profundidade_contrastes.csv")
    pairs = [("retinosfera", "ciclo"), ("organoide", "ciclo"), ("retinosfera", "neuronal"), ("organoide", "neuronal")]
    for y, (design, panel) in enumerate(pairs):
        vals = {r["medida"]: float(r["contraste_pp"]) for r in depth
                if r["estudo"] == design and r["painel"] == panel}
        b.hlines(y, min(vals.values()), max(vals.values()), color="#B5C8CE", lw=2)
        b.plot(vals["observado_pct"], y, "o", color=teal, ms=8)
        b.plot(vals["esperado_pct"], y, "D", color=ochre, ms=6)
    b.set_yticks(range(4), ["Ciclo · retinosfera", "Ciclo · organoide", "Neuronal · retinosfera", "Neuronal · organoide"])
    b.set_xlim(-0.65, 20)
    b.set_xticks([0, 5, 10, 15, 20])
    b.set_xlabel("Diferença ASCL1 menos GFP (pontos percentuais)", labelpad=10)

    def symbol(shape, color, line=False):
        return Line2D([], [], color=color, marker=shape, lw=1.8 if line else 0, ms=7)

    a.legend([symbol("o", teal, True), symbol("s", ink), symbol("D", ochre)],
             ["Principal e omissões", "Estrito", "SOX9 + VIM"], ncol=3, fontsize=10,
             loc="upper center", bbox_to_anchor=(0.43, -0.31), frameon=False, columnspacing=1)
    b.legend([symbol("o", teal), symbol("D", ochre)], ["Observado", "Esperado a 2.000 UMI"],
             ncol=2, fontsize=10, loc="upper center", bbox_to_anchor=(0.45, -0.31), frameon=False)
    fig.text(0.035, 0.066,
             "A   O traço mostra os extremos ao omitir um organoide por vez. Três subclones USH2A compartilham o controle e a diferenciação.",
             color=gray, fontsize=10)
    fig.text(0.035, 0.027,
             "B   Nos dois cálculos entram apenas perfis com ≥2.000 UMI. Detecção de RNA não comprova suporte glial nem formação de neurônios.",
             color=gray, fontsize=10)
    fig.savefig(OUT / "glia.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    plot()
