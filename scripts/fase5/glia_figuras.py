"""Figuras descritivas. Pontos são contrastes de pools ou médias da planilha."""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from glia_obter import OUT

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
    return f'{v:g}'.replace('.', ',')


def prepare(ax, heading):
    ax.set_title(heading, loc='left', weight='bold', color=NAVY, pad=16, fontsize=12)
    ax.axvline(0, color=GREY, lw=.9)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color=GRID, linewidth=.8)
    ax.tick_params(length=0, pad=6)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: num(x)))


def organoids():
    rows = read('organoides_contrastes')
    pooled = read('organoides_composicao')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.subplots_adjust(left=.080, right=.965, bottom=.27, top=.73, wspace=.56)
    fig.text(.035, .91, 'RPGR  |  O sinal de RNA varia com estágio e composição', fontsize=17, weight='bold')
    fig.text(.035, .848, 'Organoides de duas linhagens humanas. Uma biblioteca por condição e dia.', color=GREY, fontsize=11)
    prepare(ax, 'CLRN1 em glia de Müller')
    for i, (label, name, color) in enumerate([('publicada', 'Rótulo publicado', TEAL),
                                               ('painel', 'Painel da Fase 4', OCHRE)]):
        for j, day in enumerate(['40', '90', '150', '200']):
            row, = [r for r in rows if r['etiologia'] == 'RPGR' and r['dia'] == day and
                    r['gene'] == 'CLRN1' and r['classe'] == 'Glia_de_Muller' and r['anotacao'] == label]
            y = 3-j + .13 - i*.26
            if row['elegivel'] == '1':
                x = float(row['log2_razao'])
                ax.hlines(y, 0, x, color=color, lw=1.8)
                ax.scatter(x, y, color=color, s=40, label=name if j == 0 else None, zorder=3)
            else:
                ax.text(.1, y, 'abaixo do piso', va='center', color=color, fontsize=9)
    ax.set(yticks=range(4), yticklabels=['D200', 'D150', 'D90', 'D40'], xlim=(-3.4, 3.4),
           ylim=(-.46, 3.46), xlabel='log₂ [(CPM RPGR + 1) / (CPM controle + 1)]')
    ax.legend(loc='lower center', bbox_to_anchor=(.5, -.42), ncol=2, frameon=False, fontsize=9)
    prepare(bx, 'STAT3 no pool completo em D200')
    record, = [r for r in pooled if r['etiologia'] == 'RPGR' and r['dia'] == '200' and
               r['gene'] == 'STAT3' and r['anotacao'] == 'publicada']
    for j, (key, color) in enumerate([('composicao', TEAL), ('expressao', OCHRE),
                                      ('cobertura_insuficiente', GREY), ('delta_cpm', NAVY)]):
        x = float(record[key])
        bx.barh(3-j, x, color=color, height=.42)
        bx.text(x+(.3 if x >= 0 else -.3), 3-j, f'{x:+.2f}'.replace('.', ','),
                ha='left' if x >= 0 else 'right', va='center', color=color, weight='bold')
    bx.set(yticks=range(4), yticklabels=['Total', 'Cobertura', 'Intraclasse', 'Composição'],
           xlim=(-10.6, 14.4), xlabel='Diferença de CPM, RPGR menos controle')
    fig.text(.035, .035, 'Piso de 1 CPM em ambos os pools. Composição ponderada por UMI. Dados de Li et al. · Figshare 26240633 v5.',
             color=GREY, fontsize=9)
    fig.savefig(OUT / 'rpgr.png', dpi=175)
    plt.close(fig)


def prox1():
    rows = read('prox1_interacoes')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 5.5))
    fig.subplots_adjust(left=.19, right=.965, top=.725, bottom=.31, wspace=.23)
    fig.text(.035, .907, 'PROX1  |  O contraste de ciclo muda entre desenhos', weight='bold', fontsize=17)
    fig.text(.035, .84, 'Camundongo, lesão por MNU. Contraste entre grupos em D4 menos o contraste basal, em pontos percentuais.', color=GREY)
    for axis, title, selection in [(ax, 'Anticorpo · linhagem glial', 'linhagem'),
                                   (bx, 'Deleção condicional · glia putativa', 'glia_putativa')]:
        prepare(axis, title)
        for j, marker in enumerate(('ciclo', 'progenitor', 'ciclo_e_progenitor')):
            for k, (filt, color, name) in enumerate([('principal', TEAL, 'Principal'), ('estrito', OCHRE, 'QC estrito')]):
                row, = [r for r in rows if r['filtro'] == filt and r['selecao'] == selection and r['marcador'] == marker]
                x = float(row['interacao_pp'])
                y = 2-j + .14 - k*.28
                axis.hlines(y, 0, x, color=color, lw=1.6)
                axis.scatter(x, y, s=36, color=color, label=name if not j else None, zorder=3)
                axis.text(x+(.27 if x >= 0 else -.27), y, f'{x:+.2f}'.replace('.', ','),
                          ha='left' if x >= 0 else 'right', va='center', size=9, color=color)
        axis.set(yticks=[0, 1, 2], yticklabels=['Ciclo ∩ progenitor', 'Progenitor', 'Ciclo'] if axis is ax else ['', '', ''],
                 xticks=[-4, 0, 4, 8], xlim=(-6.75, 9.6), ylim=(-.5, 2.5))
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, ncol=2, loc='center', bbox_to_anchor=(.5, .18), frameon=False)
    fig.text(.035, .09, 'Quatro de 5.187 colunas SMART com painel de ciclo positivo. Profundidade e seleção celular diferem entre bibliotecas.', color=GREY, size=9)
    fig.text(.035, .045, 'Um ou dois arquivos por condição. Sem intervalo entre animais. Dados de Lee et al. · GSE290470 e GSE290239.', color=GREY, size=9)
    fig.savefig(OUT / 'prox1.png', dpi=175)
    plt.close(fig)


if __name__ == '__main__':
    organoids()
    prox1()
