'Descriptive figures from pool contrasts and spreadsheet means.'
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from glia_fetch import OUT

NAVY = '#17334A'
TEAL = '#00786F'
OCHRE = '#A04C20'
GRID = '#DCE4E8'
GREY = '#526572'
plt.rcParams.update({'text.color': NAVY, 'axes.labelcolor': NAVY,
                     'xtick.color': GREY, 'ytick.color': NAVY, 'axes.edgecolor': GRID,
                     'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.spines.left': False, 'axes.spines.bottom': False})


def read(name):
    with (OUT / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def num(v):
    return f'{v:g}'


def prepare(ax, heading):
    ax.set_title(heading, loc='left', weight='bold', color=NAVY, pad=16, fontsize=12)
    ax.axvline(0, color=GREY, lw=.9)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color=GRID, linewidth=.8)
    ax.tick_params(length=0, pad=6)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x)))


def organoids():
    rows = read('organoids_contrasts')
    pooled = read('organoids_composition')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.subplots_adjust(left=.080, right=.965, bottom=.27, top=.73, wspace=.56)
    fig.text(.035, .91, 'RPGR  |  RNA signal varies by stage and composition', fontsize=17, weight='bold')
    fig.text(.035, .848, 'Organoids from two human lines. One library per condition and day.', color=GREY, fontsize=11)
    prepare(ax, 'CLRN1 in Müller glia')
    for i, (label, name, color) in enumerate([('published', 'Published label', TEAL),
                                               ('dashboard', 'Phase 4 panel', OCHRE)]):
        for j, day in enumerate(['40', '90', '150', '200']):
            row, = [r for r in rows if r['etiology'] == 'RPGR' and r['day'] == day and
                    r['gene'] == 'CLRN1' and r['class'] == 'Glia_de_Muller' and r['annotation'] == label]
            y = 3-j + .13 - i*.26
            if row['eligible'] == '1':
                x = float(row['log2_ratio'])
                ax.hlines(y, 0, x, color=color, lw=1.8)
                ax.scatter(x, y, color=color, s=40, label=name if j == 0 else None, zorder=3)
            else:
                ax.text(.1, y, 'below floor', va='center', color=color, fontsize=9)
    ax.set(yticks=range(4), yticklabels=['D200', 'D150', 'D90', 'D40'], xlim=(-3.4, 3.4),
           ylim=(-.46, 3.46), xlabel='log₂ [(RPGR CPM + 1) / (control CPM + 1)]')
    ax.legend(loc='lower center', bbox_to_anchor=(.5, -.42), ncol=2, frameon=False, fontsize=9)
    prepare(bx, 'STAT3 in the full pool on D200')
    record, = [r for r in pooled if r['etiology'] == 'RPGR' and r['day'] == '200' and
               r['gene'] == 'STAT3' and r['annotation'] == 'published']
    for j, (key, color) in enumerate([('composition', TEAL), ('expression', OCHRE),
                                      ('coverage_insufficient', GREY), ('delta_cpm', NAVY)]):
        x = float(record[key])
        bx.barh(3-j, x, color=color, height=.42)
        bx.text(x+(.3 if x >= 0 else -.3), 3-j, f'{x:+.2f}',
                ha='left' if x >= 0 else 'right', va='center', color=color, weight='bold')
    bx.set(yticks=range(4), yticklabels=['Total', 'Coverage', 'Within class', 'Composition'],
           xlim=(-10.6, 14.4), xlabel='CPM difference, RPGR minus control')
    fig.text(.035, .035, '1 CPM floor in both pools. Composition weighted by UMI count. Li et al. · Figshare 26240633 v5.',
             color=GREY, fontsize=9)
    fig.savefig(OUT / 'rpgr.png', dpi=175)
    plt.close(fig)


def prox1():
    rows = read('prox1_interactions')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 5.5))
    fig.subplots_adjust(left=.19, right=.965, top=.725, bottom=.31, wspace=.23)
    fig.text(.035, .907, 'PROX1  |  Cell cycle contrasts vary by design', weight='bold', fontsize=17)
    fig.text(.035, .84, 'Mice with MNU injury. Difference between groups on D4 minus baseline difference, in percentage points.', color=GREY)
    for axis, title, selection in [(ax, 'Antibody · glial lineage', 'lineage'),
                                   (bx, 'Conditional deletion · putative glia', 'glia_putativa')]:
        prepare(axis, title)
        for j, marker in enumerate(('ciclo', 'progenitor', 'ciclo_and_progenitor')):
            for k, (filt, color, name) in enumerate([('primary', TEAL, 'Primary'), ('strict', OCHRE, 'Strict QC')]):
                row, = [r for r in rows if r['filter'] == filt and r['selection'] == selection and r['marker'] == marker]
                x = float(row['interaction_pp'])
                y = 2-j + .14 - k*.28
                axis.hlines(y, 0, x, color=color, lw=1.6)
                axis.scatter(x, y, s=36, color=color, label=name if not j else None, zorder=3)
                axis.text(x+(.27 if x >= 0 else -.27), y, f'{x:+.2f}',
                          ha='left' if x >= 0 else 'right', va='center', size=9, color=color)
        axis.set(yticks=[0, 1, 2], yticklabels=['Cycle ∩ progenitor', 'Progenitor', 'Cycle'] if axis is ax else ['', '', ''],
                 xticks=[-4, 0, 4, 8], xlim=(-6.75, 9.6), ylim=(-.5, 2.5))
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, ncol=2, loc='center', bbox_to_anchor=(.5, .18), frameon=False)
    fig.text(.035, .09, 'Four of 5,187 SMART columns were cycle panel positive. Sequencing depth and cell selection differ across libraries.', color=GREY, size=9)
    fig.text(.035, .045, 'One or two files per condition. No between-animal interval. Lee et al. · GSE290470 and GSE290239.', color=GREY, size=9)
    fig.savefig(OUT / 'prox1.png', dpi=175)
    plt.close(fig)


if __name__ == '__main__':
    organoids()
    prox1()
