'Descriptive sensitivity intervals and depth control for the glial extension.'
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
from rna_matrices import OUT, rows


def decimal_tick(value, _):
    return f"{value:g}".replace("-", "−")


def plot():
    ink, gray, teal, ochre = "#102942", "#476171", "#00736F", "#B9561D"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "axes.labelcolor": ink,
                         "ytick.color": ink, "xtick.color": gray, "font.size": 11})
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.8, 6.2))
    fig.subplots_adjust(left=0.13, right=0.967, top=0.72, bottom=0.29, wspace=0.58)
    fig.text(0.035, 0.92, 'Müller glia  |  RNA direction and capture sensitivity',
             fontsize=19, fontweight="bold")
    fig.text(0.035, 0.86, 'Descriptive comparisons of organoids and cultures. Protocols and units differ between panels.',
             fontsize=12, color=gray)
    for ax in [a, b]:
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#DCE6EC")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=8)
        ax.xaxis.set_major_formatter(FuncFormatter(decimal_tick))
        ax.axvline(0, color=gray, lw=1.2)
        ax.set_ylim(-0.59, 3.48)
    a.set_title('A    CLRN1 in putative glia', loc="left", fontsize=14, weight="bold", pad=17)
    data = [r for r in rows(OUT / 'contrasts.csv') if r["gene"] == "CLRN1" and r['class'] == "Glia_de_Muller"]
    alt = {r['group']: float(r['log2_ratio']) for r in rows(OUT / 'sox9_vim_contrasts.csv')
           if r["gene"] == "CLRN1"}
    for y, group in enumerate(["USH1C-1", "G8", "E11", "B7"]):
        row = {r['filter']: r for r in data if r['group'] == group}
        primary = row['primary']
        a.hlines(y + 0.16, float(primary['minimum']), float(primary['maximum']), color=teal, lw=2)
        a.plot(float(primary['log2_ratio']), y + 0.16, "o", color=teal, ms=8)
        a.plot(float(row['strict']['log2_ratio']), y-0.08, "s", color=ink, ms=5.5)
        a.plot(alt[group], y-0.30, "D", color=ochre, ms=6)
    a.set_yticks(range(4), ["USH1C · S35", "USH2A · G8", "USH2A · E11", "USH2A · B7"])
    a.set_xticks([0, 0.5, 1, 1.5, 2, 2.5])
    a.set_xlim(-0.1, 2.8)
    a.set_xlabel('log₂ [(affected median CPM + 1) / (control + 1)]', labelpad=10)
    b.set_title('B    ASCL1 in human cultures', loc="left", fontsize=14, weight="bold", pad=17)
    depth = rows(OUT / 'depth_contrasts.csv')
    pairs = [("retinosfera", "ciclo"), ("organoide", "ciclo"), ("retinosfera", "neuronal"), ("organoide", "neuronal")]
    for y, (design, panel) in enumerate(pairs):
        vals = {r['measure']: float(r['contrast_pp']) for r in depth
                if r['study'] == design and r['dashboard'] == panel}
        b.hlines(y, min(vals.values()), max(vals.values()), color="#B5C8CE", lw=2)
        b.plot(vals['observed_pct'], y, "o", color=teal, ms=8)
        b.plot(vals['expected_pct'], y, "D", color=ochre, ms=6)
    b.set_yticks(range(4), ['Cycle · retinosphere', 'Cycle · organoid', 'Neuronal · retinosphere', 'Neuronal · organoid'])
    b.set_xlim(-0.65, 20)
    b.set_xticks([0, 5, 10, 15, 20])
    b.set_xlabel('ASCL1 minus GFP (percentage points)', labelpad=10)

    def symbol(shape, color, line=False):
        return Line2D([], [], color=color, marker=shape, lw=1.8 if line else 0, ms=7)

    a.legend([symbol("o", teal, True), symbol("s", ink), symbol("D", ochre)],
             ['Primary and omissions', 'Strict', "SOX9 + VIM"], ncol=3, fontsize=10,
             loc="upper center", bbox_to_anchor=(0.43, -0.31), frameon=False, columnspacing=1)
    b.legend([symbol("o", teal), symbol("D", ochre)], ['Observed', 'Expected at 2,000 UMIs'],
             ncol=2, fontsize=10, loc="upper center", bbox_to_anchor=(0.45, -0.31), frameon=False)
    fig.text(0.035, 0.066,
             'A   Lines show extremes when omitting one organoid at a time. Three USH2A subclones share a control and differentiation.',
             color=gray, fontsize=10)
    fig.text(0.035, 0.027,
             'B   Both calculations include only profiles with ≥2,000 UMIs. RNA detection does not establish glial support or neurogenesis.',
             color=gray, fontsize=10)
    fig.savefig(OUT / "glia.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    plot()
