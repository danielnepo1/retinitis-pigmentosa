"""5C domain confrontations. See docs/phase5/PROTOCOLS/METABOLISM.md."""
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
from scripts.phase5.metab_data import ROOT, GROUPS, extract_feng, feng_cells, load_graphs, require, sources, xue_graph
from scripts.phase4 import metabolism as f4


OUT = ROOT / 'results/phase5/metabolism'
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
            stats.append(dict(dashboard=panel, assay=assay, group=group, n=len(values),
                              unit=unit, unit_sampling=sample, mean=values.mean(),
                              deviation_standard=values.std(ddof=1)))
        for strain in ["RDY", "RCS"]:
            baseline = data[assay, strain + "+water"]
            treated = data[assay, strain + "+NMN"]
            difference = treated - baseline  # Column verification, without pairing animals
            audit.append(dict(dashboard=panel, lineage=strain, n_columns=len(difference),
                              equal_na_same_column=int(sum(treated == baseline)),
                              difference_whole_includes_zero=int(sum(np.isclose(
                                  difference, difference.round(), atol=1e-9, rtol=0)))))
        base, target = data[assay, "RCS+water"], data[assay, "RCS+NMN"]
        resampled_base = rng.choice(base, size=(10000, len(base))).mean(axis=1)
        resampled_target = rng.choice(target, size=(10000, len(target))).mean(axis=1)
        lo, hi = np.quantile(resampled_target / resampled_base, [.025, .975])
        ratios.append(dict(assay=assay, ratio_RCS_NMN_water=target.mean()/base.mean(),
                           q025_lines=lo, q975_lines=hi))
    return stats, audit, ratios


def energy_predictions(nad_base, nad_target, nad_reference, atp_base, atp_reference):
    """It does not receive the ATP from the target arm. NAD+ amplitude is an aggregate input."""
    inputs = np.array([nad_base, nad_target, nad_reference, atp_base, atp_reference])
    require(np.isfinite(inputs).all() and (inputs > 0).all(), "Entradas não positivas ou ausentes")
    factor = nad_target / nad_base
    restoration = atp_reference / atp_base
    plain = {"Persistência": 1., "Restauração RDY": restoration, "Proporcional": factor}
    if nad_base != nad_reference:
        plain["Reta RDY–RCS"] = 1 + (restoration-1) * (nad_target-nad_base)/(nad_reference-nad_base)
    results = [dict(model=k, predicted=v, q025_assumptions="", q975_assumptions="")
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
        results.append(dict(model=label, predicted=middle, q025_assumptions=low, q975_assumptions=high))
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
        rows.append(dict(model=model, fraction_increase=float(np.mean(delta > 1.e-10)),
                         **f4.quantiles(delta)))
    return rows


def reductions(rows):
    by_key = {(r['dashboard'], r['lactate_mM']): r for r in rows}
    require(len(by_key) == len(rows) == 6, "Painel duplicado ou ausente")
    out = []
    for panel in ("2D(c)", "2E(c)", "5E"):
        first, second = (by_key[panel, label] for label in ("0", "12"))
        for field in ('genotype', 'class', "y_zero", 'y_top', 'scale_top'):
            require(first[field] == second[field], f"Braços incompatíveis em {panel}")
        zero, top, high = [float(first[k]) for k in ("y_zero", 'y_top', 'scale_top')]
        y0, y12 = float(first['y_mean']), float(second['y_mean'])
        require(zero > top + 4 and high > 0 and zero > y0 + 4, "Escala ou denominador inválido")
        scale = high / (zero-top)
        # The common vertical scale cancels in the quotient, a single source per panel.
        sensitivity = [1 - (z-b)/(z-a) for z,a,b in product(
            (zero-2,zero+2), (y0-2,y0+2), (y12-2,y12+2))]
        out.append(dict(dashboard=panel, group=first['genotype']+" / "+first['class'],
                        without_lactate_ns_min=(zero-y0)*scale, with_lactate_ns_min=(zero-y12)*scale,
                        reduction=1-(zero-y12)/(zero-y0), minimum_px=min(sensitivity),
                        maximum_px=max(sensitivity)))
    return out


def lactate_predictions(rods, inner):
    return {"Conjunta estrita": 0., "Substituição completa": 1.,
            "Média WT": (rods + inner)/2, "Bastonetes WT": rods}


def score_lactate(groups):
    rods, inner, holdout = groups
    expected = lactate_predictions(rods['reduction'], inner['reduction'])
    limits = [(g['minimum_px'], g['maximum_px']) for g in groups]
    results = []
    for name, estimate in expected.items():
        corners = [(lactate_predictions(x, y)[name], z) for x, y, z in product(*limits)]
        signed = [value-actual for value, actual in corners]
        emin = 0 if min(signed) <= 0 <= max(signed) else min(map(abs, signed))
        results.append(dict(model=name, predicted=estimate, observed=holdout['reduction'],
                            error_absolute=abs(estimate-holdout['reduction']),
                            error_min_px=emin, error_max_px=max(map(abs, signed))))
    return results


def cone_contrasts(rows):
    """The intramedia reasons, the counts are from images, no IDs to infer retinas."""
    keys = {(row['dashboard'], row['medium']) for row in rows}
    required = {("4B", "glucose"), ("4B", "lactate"), ("4B", "pyruvate"),
                ("4C", "lactate"), ("4C", "pyruvate")}
    require(keys == required and len(rows) == len(keys), "Meios ausentes ou duplicados")
    data, ratios = [], {}
    for row in rows:
        z, ctrl, test = [float(row[key]) for key in ("y_zero", 'y_control', 'y_test')]
        top, scale = float(row['y_top']), float(row['scale_top'])
        require(z > ctrl + 4 and z > test + 4 and z > top + 4 and scale > 0,
                "Escala do repórter inválida")
        ratio = (z-test)/(z-ctrl)
        bounds = [(origin-b)/(origin-a) for origin, a, b in product(
            (z-2,z+2), (ctrl-2,ctrl+2), (test-2,test+2))]
        panel, medium = row['dashboard'], row['medium']
        ratios[panel, medium] = (ratio, min(bounds), max(bounds))
        data.append(dict(dashboard=panel, medium=medium, images_by_arm=row['images_by_arm'],
                         reference=(z-ctrl)*scale/(z-top), test=(z-test)*scale/(z-top),
                         ratio=ratio, minimum_px=min(bounds), maximum_px=max(bounds)))
    # Propagate marginal boundaries conservatively, including for common origin.
    anchor, low, high = ratios["4B", "lactate"]
    scores = []
    for model, forecast, pmin, pmax in (("Âncora lactato", anchor, low, high), ("Nulo", 1, 1, 1)):
        errors = []
        for held in ("glucose", "pyruvate"):
            value, lo, hi = ratios["4B", held]
            errors.append([abs(forecast-value), max(pmin-hi, lo-pmax, 0), max(pmax-lo, hi-pmin)])
            scores.append(dict(rule=model, medium=held, predicted=forecast, observed=value,
                               error=errors[-1][0], error_min_px=errors[-1][1], error_max_px=errors[-1][2]))
        mean, lower, upper = np.mean(errors, axis=0)
        scores.append(dict(rule=model, medium="média dos dois", predicted=forecast, observed="",
                           error=mean, error_min_px=lower, error_max_px=upper))
    lactate, lmin, lmax = ratios["4C", "lactate"]
    pyruvate, pmin, pmax = ratios["4C", "pyruvate"]
    delta = dict(contrast="siLdhb/siNC lactato menos piruvato", difference=lactate-pyruvate,
                 minimum_px=lmin-pmax, maximum_px=lmax-pmin)
    return data, scores, [delta]


def figure(groups, predictions, ratios):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.3))
    blue, orange = "#105574", "#a6481f"
    for y, group in enumerate(groups):
        color = blue if y < 2 else orange
        ax.errorbar(group['reduction'], y, fmt="o", markersize=4, color=color, capsize=5,
                    xerr=[[group['reduction']-group['minimum_px']],
                          [group['maximum_px']-group['reduction']]], lw=1.8, zorder=5)
        ax.text(group['reduction'], y-.24, f'{group['reduction']:.1%}',
                color=color, ha="center", weight="bold")
    ax.set_yticks(range(3), ['WT rods', 'WT inner\nneurons', 'P23H/+ rods'])
    ax.set_xlim(-.06, 1.1)
    ax.set_xticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"])
    ax.set_ylim(2.5, -.6)
    ax.set_title('Lactate during aglycemia in mice', loc="left", weight="bold", fontsize=12)
    ax.set_xlabel('Reduction in ATeam1.03 slope (%)')
    target = next(row for row in ratios if row['assay'] == "ATP")
    bx.axvspan(target['q025_lines'], target['q975_lines'], color=orange, alpha=.10)
    bx.axvline(target['ratio_RCS_NMN_water'], color=orange, lw=1.6)
    bx.text(target['ratio_RCS_NMN_water']+.02, len(predictions)-.05, 'Observed',
            va="center", color=orange, fontsize=9)
    for y, row in enumerate(predictions):
        if row['q025_assumptions'] != "":
            bx.hlines(y, row['q025_assumptions'], row['q975_assumptions'], color=blue, lw=2)
        bx.scatter(row['predicted'], y, s=36, color=blue, zorder=5)
    labels = {"RDY Restoration": "RDY restoration", "Persistência": "Persistence", "Restauração RDY": "RDY restoration",
              "Proporcional": "Proportional", "Reta RDY–RCS": "RDY–RCS line", "M3 somente N": "M3 N only"}
    bx.set_yticks(range(len(predictions)), [labels.get(row['model'], row['model']) for row in predictions])
    bx.set_ylim(len(predictions)+.7, -.7)
    bx.set_title('Retinal ATP in RCS rats', loc="left", weight="bold", fontsize=12)
    bx.set_xlabel('Mean ATP ratio (NMN / water)')
    for axis in (ax, bx):
        axis.spines[["top","right","left"]].set_visible(False)
        axis.tick_params(axis="y", length=0)
        axis.grid(axis="x", color="#e3ebee")
        axis.set_axisbelow(True)
    fig.subplots_adjust(wspace=.54, left=.14, right=.98, bottom=.24, top=.88)
    fig.text(.012, .08, 'Left • Means read from graphs, with ±2 px variation. Right • Orange band from resampling published inputs (95%).', fontsize=9)
    fig.text(.012, .036, 'Blue bars show the central 95% of assumed scenarios. Sources • Wögenstein et al., Figs. 2 and 5. Feng et al., Fig. 4 (2026).', fontsize=9)
    fig.savefig(OUT / 'tests.png', dpi=150)
    plt.close(fig)


def main(download=False):
    cache = sources(download)
    data = extract_feng(feng_cells(cache / "feng.zip"))
    estimates = energy_predictions(data["NAD+", "RCS+water"].mean(), data["NAD+", "RCS+NMN"].mean(),
                                   data["NAD+", "RDY+water"].mean(), data["ATP", "RCS+water"].mean(),
                                   data["ATP", "RDY+water"].mean())
    stats, audit, ratios = feng_summary(data)
    observed = next(row['ratio_RCS_NMN_water'] for row in ratios if row['assay'] == "ATP")
    for row in estimates:
        row.update(observed=observed, error_absolute=abs(row['predicted']-observed))
    groups = reductions(load_graphs(cache / 'woeg.pdf'))
    scores = score_lactate(groups)
    cones, transfer, interaction = cone_contrasts(xue_graph(cache / "xue4.jpg"))
    OUT.mkdir(parents=True, exist_ok=True)
    write('cones_chart.csv', cones)
    write('cones_transfer.csv', transfer)
    write('cones_ldhb.csv', interaction)
    write('feng_groups.csv', stats)
    write('feng_ratios.csv', ratios)
    write('feng_audit.csv', audit)
    write('atp_predictions.csv', estimates)
    write('lactate_chart.csv', groups)
    write('lactate_predictions.csv', scores)
    write('lactate_simulated.csv', lactate_simulations())
    figure(groups, estimates, ratios)
    print(f"5C · ATP RCS {observed:.6f} × | redução gráfica P23H {groups[-1]['reduction']:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", "--obter", dest="obter", action="store_true", help="Get public entries missing (13.1 MB).")
    main(parser.parse_args().obter)
