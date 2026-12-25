"""Confrontos de domínio 5C. Ver docs/fase5/PROTOCOLOS/METABOLISMO.md."""
import argparse
import csv
import sys
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.fase5.metab_dados import ROOT, GROUPS, extract_feng, feng_cells, load_graphs, require, sources, xue_graph
from scripts.fase4 import metabolismo as f4


OUT = ROOT / "resultados/fase5/metabolismo"
ASSAYS = {
    "NAD+": ("4a", "ng/ml no eixo publicado", "pool de dois ratos"),
    "ATP": ("4c", "nmol/mg proteína", "entrada do ensaio de retina"),
    "OCR": ("4d", "pmol/min/μg proteína", "entrada do ensaio de retina"),
    "ERG": ("4r", "amplitude b fotópica, 10 cd·s/m²", "entrada de ERG, olho não identificado"),
}


def write(filename, rows):
    with (OUT / filename).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.9g}" if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})


def feng_summary(data):
    rng = np.random.default_rng(52026)
    stats, audit, ratios = [], [], []
    for assay, (panel, unit, sample) in ASSAYS.items():
        for group in GROUPS:
            values = data[assay, group]
            stats.append(dict(painel=panel, ensaio=assay, grupo=group, n=len(values),
                              unidade=unit, unidade_amostral=sample, media=values.mean(),
                              desvio_padrao=values.std(ddof=1)))
        for strain in ["RDY", "RCS"]:
            baseline = data[assay, strain + "+water"]
            treated = data[assay, strain + "+NMN"]
            difference = treated - baseline  # Verificação de colunas, sem parear animais
            audit.append(dict(painel=panel, linhagem=strain, n_colunas=len(difference),
                              iguais_na_mesma_coluna=int(sum(treated == baseline)),
                              diferenca_inteira_inclui_zero=int(sum(np.isclose(
                                  difference, difference.round(), atol=1e-9, rtol=0)))))
        base, target = data[assay, "RCS+water"], data[assay, "RCS+NMN"]
        resampled_base = rng.choice(base, size=(10000, len(base))).mean(axis=1)
        resampled_target = rng.choice(target, size=(10000, len(target))).mean(axis=1)
        lo, hi = np.quantile(resampled_target / resampled_base, [.025, .975])
        ratios.append(dict(ensaio=assay, razao_RCS_NMN_agua=target.mean()/base.mean(),
                           q025_linhas=lo, q975_linhas=hi))
    return stats, audit, ratios


def energy_predictions(nad_base, nad_target, nad_reference, atp_base, atp_reference):
    """Não recebe o ATP do braço alvo. A amplitude de NAD+ é uma entrada agregada."""
    inputs = np.array([nad_base, nad_target, nad_reference, atp_base, atp_reference])
    require(np.isfinite(inputs).all() and (inputs > 0).all(), "Entradas não positivas ou ausentes")
    factor = nad_target / nad_base
    restoration = atp_reference / atp_base
    plain = {"Persistência": 1., "Restauração RDY": restoration, "Proporcional": factor}
    if nad_base != nad_reference:
        plain["Reta RDY–RCS"] = 1 + (restoration-1) * (nad_target-nad_base)/(nad_reference-nad_base)
    results = [dict(modelo=k, previsto=v, q025_premissas="", q975_premissas="")
               for k, v in plain.items()]

    initial = f4.sample(256)
    for label in (*f4.MODELS, "M3 somente N"):
        model = label[:2]
        target = dict(initial)
        target["Ntotal"] = initial["Ntotal"] * factor
        if label == "M3 somente N":
            fraction = initial["oxidized"]
            target["Ntotal"] = initial["Ntotal"] * (fraction * factor + 1 - fraction)
            target["oxidized"] = fraction * factor / (fraction * factor + 1 - fraction)
        scenario = "capacidade" if model == "M4" else "nulo"
        base = f4.simulate(initial, model)["A"]
        modified = f4.simulate(target, model, scenario)["A"]
        low, middle, high = np.quantile(modified / base, [.025, .5, .975])
        results.append(dict(modelo=label, previsto=middle, q025_premissas=low, q975_premissas=high))
    return results


def lactate_simulations():
    initial = f4.sample(256)
    initial["G"] = np.zeros(256)
    rows = []
    for model in f4.MODELS:
        scenario = "capacidade" if model == "M4" else "nulo"
        a0, a1 = [f4.simulate(dict(initial, L=np.full(256, x)), model, scenario)["A"]
                  for x in (0., 1.)]
        delta = a1 - a0
        rows.append(dict(modelo=model, fracao_aumento=float(np.mean(delta > 1.e-10)),
                         **f4.quantiles(delta)))
    return rows


def reductions(rows):
    by_key = {(r["painel"], r["lactato_mM"]): r for r in rows}
    require(len(by_key) == len(rows) == 6, "Painel duplicado ou ausente")
    out = []
    for panel in ("2D(c)", "2E(c)", "5E"):
        first, second = (by_key[panel, label] for label in ("0", "12"))
        for field in ("genotipo", "classe", "y_zero", "y_topo", "escala_topo"):
            require(first[field] == second[field], f"Braços incompatíveis em {panel}")
        zero, top, high = [float(first[k]) for k in ("y_zero", "y_topo", "escala_topo")]
        y0, y12 = float(first["y_media"]), float(second["y_media"])
        require(zero > top + 4 and high > 0 and zero > y0 + 4, "Escala ou denominador inválido")
        scale = high / (zero-top)
        # A escala vertical comum cancela no quociente. Uma única origem por painel.
        sensitivity = [1 - (z-b)/(z-a) for z,a,b in product(
            (zero-2,zero+2), (y0-2,y0+2), (y12-2,y12+2))]
        out.append(dict(painel=panel, grupo=first["genotipo"]+" / "+first["classe"],
                        sem_lactato_ns_min=(zero-y0)*scale, com_lactato_ns_min=(zero-y12)*scale,
                        reducao=1-(zero-y12)/(zero-y0), minimo_px=min(sensitivity),
                        maximo_px=max(sensitivity)))
    return out


def lactate_predictions(rods, inner):
    return {"Conjunta estrita": 0., "Substituição completa": 1.,
            "Média WT": (rods + inner)/2, "Bastonetes WT": rods}


def score_lactate(groups):
    rods, inner, holdout = groups
    expected = lactate_predictions(rods["reducao"], inner["reducao"])
    limits = [(g["minimo_px"], g["maximo_px"]) for g in groups]
    results = []
    for name, estimate in expected.items():
        corners = [(lactate_predictions(x, y)[name], z) for x, y, z in product(*limits)]
        signed = [value-actual for value, actual in corners]
        emin = 0 if min(signed) <= 0 <= max(signed) else min(map(abs, signed))
        results.append(dict(modelo=name, previsto=estimate, observado=holdout["reducao"],
                            erro_absoluto=abs(estimate-holdout["reducao"]),
                            erro_min_px=emin, erro_max_px=max(map(abs, signed))))
    return results


def cone_contrasts(rows):
    """Razões intrameio. As contagens são de imagens, sem IDs para inferir retinas."""
    keys = {(row["painel"], row["meio"]) for row in rows}
    required = {("4B", "glicose"), ("4B", "lactato"), ("4B", "piruvato"),
                ("4C", "lactato"), ("4C", "piruvato")}
    require(keys == required and len(rows) == len(keys), "Meios ausentes ou duplicados")
    data, ratios = [], {}
    for row in rows:
        z, ctrl, test = [float(row[key]) for key in ("y_zero", "y_controle", "y_teste")]
        top, scale = float(row["y_topo"]), float(row["escala_topo"])
        require(z > ctrl + 4 and z > test + 4 and z > top + 4 and scale > 0,
                "Escala do repórter inválida")
        ratio = (z-test)/(z-ctrl)
        bounds = [(origin-b)/(origin-a) for origin, a, b in product(
            (z-2,z+2), (ctrl-2,ctrl+2), (test-2,test+2))]
        panel, medium = row["painel"], row["meio"]
        ratios[panel, medium] = (ratio, min(bounds), max(bounds))
        data.append(dict(painel=panel, meio=medium, imagens_por_braco=row["imagens_por_braco"],
                         referencia=(z-ctrl)*scale/(z-top), teste=(z-test)*scale/(z-top),
                         razao=ratio, minimo_px=min(bounds), maximo_px=max(bounds)))
    # Propagar os limites marginais de forma conservadora, inclusive para origem comum.
    anchor, low, high = ratios["4B", "lactato"]
    scores = []
    for model, forecast, pmin, pmax in (("Âncora lactato", anchor, low, high), ("Nulo", 1, 1, 1)):
        errors = []
        for held in ("glicose", "piruvato"):
            value, lo, hi = ratios["4B", held]
            errors.append([abs(forecast-value), max(pmin-hi, lo-pmax, 0), max(pmax-lo, hi-pmin)])
            scores.append(dict(regra=model, meio=held, previsto=forecast, observado=value,
                               erro=errors[-1][0], erro_min_px=errors[-1][1], erro_max_px=errors[-1][2]))
        mean, lower, upper = np.mean(errors, axis=0)
        scores.append(dict(regra=model, meio="média dos dois", previsto=forecast, observado="",
                           erro=mean, erro_min_px=lower, erro_max_px=upper))
    lactate, lmin, lmax = ratios["4C", "lactato"]
    pyruvate, pmin, pmax = ratios["4C", "piruvato"]
    delta = dict(contraste="siLdhb/siNC lactato menos piruvato", diferenca=lactate-pyruvate,
                 minimo_px=lmin-pmax, maximo_px=lmax-pmin)
    return data, scores, [delta]


def figure(groups, predictions, ratios):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.3))
    blue, orange = "#105574", "#a6481f"
    for y, group in enumerate(groups):
        color = blue if y < 2 else orange
        ax.errorbar(group["reducao"], y, fmt="o", markersize=4, color=color, capsize=5,
                    xerr=[[group["reducao"]-group["minimo_px"]],
                          [group["maximo_px"]-group["reducao"]]], lw=1.8, zorder=5)
        ax.text(group["reducao"], y-.24, f'{group["reducao"]:.1%}'.replace(".", ","),
                color=color, ha="center", weight="bold")
    ax.set_yticks(range(3), ["Bastonetes WT", "Neurônios\ninternos WT", "Bastonetes P23H/+"])
    ax.set_xlim(-.06, 1.1)
    ax.set_xticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"])
    ax.set_ylim(2.5, -.6)
    ax.set_title("Lactato durante aglicemia em camundongos", loc="left", weight="bold", fontsize=12)
    ax.set_xlabel("Redução da inclinação de ATeam1.03 (%)")
    target = next(row for row in ratios if row["ensaio"] == "ATP")
    bx.axvspan(target["q025_linhas"], target["q975_linhas"], color=orange, alpha=.10)
    bx.axvline(target["razao_RCS_NMN_agua"], color=orange, lw=1.6)
    bx.text(target["razao_RCS_NMN_agua"]+.02, len(predictions)-.05, "Observado",
            va="center", color=orange, fontsize=9)
    for y, row in enumerate(predictions):
        if row["q025_premissas"] != "":
            bx.hlines(y, row["q025_premissas"], row["q975_premissas"], color=blue, lw=2)
        bx.scatter(row["previsto"], y, s=36, color=blue, zorder=5)
    bx.set_yticks(range(len(predictions)), [row["modelo"] for row in predictions])
    bx.set_ylim(len(predictions)+.7, -.7)
    bx.set_title("ATP na retina de ratos RCS", loc="left", weight="bold", fontsize=12)
    bx.set_xlabel("Razão das médias de ATP (NMN / água)")
    for axis in (ax, bx):
        axis.spines[["top","right","left"]].set_visible(False)
        axis.tick_params(axis="y", length=0)
        axis.grid(axis="x", color="#e3ebee")
        axis.set_axisbelow(True)
    fig.subplots_adjust(wspace=.54, left=.14, right=.98, bottom=.24, top=.88)
    fig.text(.012, .08, "Esquerda • Médias gráficas, variação de leitura ±2 px. Direita • Faixa laranja para reamostragem das entradas publicadas (95%).", fontsize=9)
    fig.text(.012, .036, "Barras azuis para os 95% centrais dos cenários assumidos. Fontes • Wögenstein et al., Figs. 2 e 5. Feng et al., Fig. 4 (2026).", fontsize=9)
    fig.savefig(OUT / "testes.png", dpi=150)
    plt.close(fig)


def main(download=False):
    cache = sources(download)
    data = extract_feng(feng_cells(cache / "feng.zip"))
    estimates = energy_predictions(data["NAD+", "RCS+water"].mean(), data["NAD+", "RCS+NMN"].mean(),
                                   data["NAD+", "RDY+water"].mean(), data["ATP", "RCS+water"].mean(),
                                   data["ATP", "RDY+water"].mean())
    stats, audit, ratios = feng_summary(data)
    observed = next(row["razao_RCS_NMN_agua"] for row in ratios if row["ensaio"] == "ATP")
    for row in estimates:
        row.update(observado=observed, erro_absoluto=abs(row["previsto"]-observed))
    groups = reductions(load_graphs(cache / "woeg.pdf"))
    scores = score_lactate(groups)
    cones, transfer, interaction = cone_contrasts(xue_graph(cache / "xue4.jpg"))
    OUT.mkdir(parents=True, exist_ok=True)
    write("cones_grafico.csv", cones)
    write("cones_transferencia.csv", transfer)
    write("cones_ldhb.csv", interaction)
    write("feng_grupos.csv", stats)
    write("feng_razoes.csv", ratios)
    write("feng_auditoria.csv", audit)
    write("atp_previsoes.csv", estimates)
    write("lactato_grafico.csv", groups)
    write("lactato_previsoes.csv", scores)
    write("lactato_simulado.csv", lactate_simulations())
    figure(groups, estimates, ratios)
    print(f"5C · ATP RCS {observed:.6f} × | redução gráfica P23H {groups[-1]['reducao']:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--obter", action="store_true", help="Obter entradas públicas ausentes (13,1 MB).")
    main(parser.parse_args().obter)
