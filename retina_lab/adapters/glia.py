"""Reanálise C. Mantém separados os desenhos de Lee e os pools de organoides."""

import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean

BASE = "resultados/fase5/glia/"
FILES = [
    BASE + name + ".csv"
    for name in (
        "prox1_perfis",
        "prox1_acuidade",
        "organoides_pseudobulk",
        "prox1_interacoes",
        "organoides_contrastes",
    )
] + [
    "docs/fase5/PROTOCOLOS/GLIA_RNA.md",
    "docs/fase4/PROTOCOLOS/RNA.md",
    "manifests/fase5/glia_fontes.csv",
    "manifests/fase5/glia_entradas.csv",
]
DESIGNS = {
    "SMART": ("GSE290470", "linhagem", "anti_Prox1", 2),
    "10x": ("GSE290239", "glia_putativa", "cKO", 1),
}
PANELS = ("ciclo", "progenitor", "ciclo_e_progenitor", "suporte")


def _read(root, name):
    with (root / BASE / (name + ".csv")).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def _check(value, reference):
    if not math.isclose(value, float(reference), abs_tol=1e-10, rel_tol=0):
        raise ValueError("Resultado de glia divergente da referência da Fase 5")


def _interaction(rows, design, quality, panel):
    series, selection, exposed, n_control = DESIGNS[design]
    fractions = defaultdict(list)
    seen = set()
    for row in rows:
        if (row["serie"], row["selecao"], row["filtro"], row["marcador"]) != (
            series,
            selection,
            quality,
            panel,
        ):
            continue
        n, k = int(row["total"]), int(row["positivas"])
        if n < 20 or not 0 <= k <= n or row["gsm"] in seen:
            raise ValueError("Cobertura insuficiente, fração inválida ou GSM repetido")
        seen.add(row["gsm"])
        fractions[row["grupo"], int(row["dia"])].append(100 * k / n)
    if {key: len(v) for key, v in fractions.items()} != {
        ("controle", 0): 1,
        ("controle", 4): n_control,
        (exposed, 0): 1,
        (exposed, 4): 1,
    }:
        raise ValueError("Desenho de Lee incompleto ou incompatível")
    baseline = fractions[exposed, 0][0] - fractions["controle", 0][0]
    contrasts = [fractions[exposed, 4][0] - c - baseline for c in fractions["controle", 4]]
    return {
        "basal_pp": baseline,
        "por_controle_d4_pp": contrasts,
        "interacao_pp": fmean(contrasts),
    }


def _lee(root):
    rows = _read(root, "prox1_perfis")
    checks = {
        (r["serie"], r["selecao"], r["filtro"], r["marcador"]): r["interacao_pp"]
        for r in _read(root, "prox1_interacoes")
    }
    result = {}
    for name, (series, selection, _, _) in DESIGNS.items():
        result[name] = {}
        for quality in ("principal", "estrito"):
            panels = {}
            for panel in PANELS:
                panels[panel] = _interaction(rows, name, quality, panel)
                _check(panels[panel]["interacao_pp"], checks[series, selection, quality, panel])
            result[name][quality] = panels
    return result


def _organoids(root):
    """Recalcula razões por classe. Cada par condição/dia tem só um pool por braço."""
    pairs = defaultdict(dict)
    ids = {}
    for row in _read(root, "organoides_pseudobulk"):
        if row["classe"] != "Glia_de_Muller" or row["gene"] not in ("CLRN1", "STAT3"):
            continue
        group = row["condicao"]
        key = (row["etiologia"], row["dia"], row["anotacao"], row["gene"])
        sample = row["amostra"]
        if group in pairs[key] or ids.setdefault(sample, (*key[:2], group)) != (*key[:2], group):
            raise ValueError("Identidade de pool inconsistente")
        k, n = int(row["contagem"]), int(row["biblioteca"])
        cells = int(row["celulas"])
        if n <= 0 or not 0 <= k <= n or not 0 < cells <= int(row["total_celulas"]):
            raise ValueError("Contagem ou denominador inválido")
        pairs[key][group] = {"cpm": 1e6 * k / n, "celulas": cells}
    checks = {
        (r["etiologia"], r["dia"], r["anotacao"], r["gene"]): r
        for r in _read(root, "organoides_contrastes")
        if r["classe"] == "Glia_de_Muller" and r["gene"] in ("CLRN1", "STAT3")
    }
    if pairs.keys() != checks.keys() or len(pairs) != 24 or len(ids) != 12:
        raise ValueError("Conjunto de organoides diferente do recorte congelado")
    result = {}
    for key, arms in pairs.items():
        if set(arms) != {"afetada", "controle"}:
            raise ValueError("Contraste sem controle ou condição afetada")
        eligible = all(a["celulas"] >= 20 and a["cpm"] >= 1 for a in arms.values())
        if eligible != bool(int(checks[key]["elegivel"])):
            raise ValueError("Elegibilidade divergente")
        effect = None
        if eligible:
            effect = math.log2((arms["afetada"]["cpm"] + 1) / (arms["controle"]["cpm"] + 1))
            _check(effect, checks[key]["log2_razao"])
        result["/".join(key)] = {**arms, "elegivel": eligible, "log2_razao": effect}
    return result


def _ambiguity(root):
    """Diagnóstico de posto, não estima um mecanismo ou eficácia."""
    rd10 = {}
    for row in _read(root, "prox1_acuidade"):
        if (row["modelo"], row["painel"]) != ("rd10", "7i"):
            continue
        delta = float(row["media_anti"]) - float(row["media_controle"])
        _check(delta, row["diferenca"])
        age = row["idade_medida"]
        if delta < 0 or age in rd10:
            raise ValueError("Recorte rd10 incompatível com o diagnóstico não negativo")
        # Δ = P + I. Os extremos projetam o mesmo contraste observado.
        extremes = {"preservacao": (delta, 0.0), "integracao": (0.0, delta)}
        rd10[age] = {
            "delta_escala_planilha": delta,
            "residuo_referencia_zero": delta,
            "residuos_ajuste": {name: delta - (p + i) for name, (p, i) in extremes.items()},
        }
    if set(rd10) != {"25", "35", "45", "60"}:
        raise ValueError("Faltam idades rd10")
    return {
        "rd10": rd10,
        "interpretacao": "P + I tem posto 1 para 2 contribuições por idade. "
        "O empate por construção não valida nenhuma via.",
    }


def analyze(root: Path) -> dict:
    """Aplica o protocolo 5E e o recorte de Müller de 5F a derivados locais."""
    panels = _lee(root)
    pools = _organoids(root)
    primary = panels["SMART"]["principal"]["ciclo"]["interacao_pp"]
    metrics = [
        {
            "label": f"{design} · {panel}",
            "value": results["principal"][panel]["interacao_pp"],
            "unit": "pp",
        }
        for design, results in panels.items()
        for panel in ("ciclo", "progenitor")
    ]
    for label, key in [
        ("RPGR D150", "RPGR/150/publicada/CLRN1"),
        ("RPGR D200", "RPGR/200/publicada/CLRN1"),
        ("PRPF31 D285", "PRPF31/285/painel/CLRN1"),
    ]:
        if pools[key]["elegivel"]:
            metrics.append(
                {"label": label + " · CLRN1", "value": pools[key]["log2_razao"], "unit": "log₂ razão"}
            )
    summary = (
        "O contraste de ciclo em SMART contraria o aumento previsto."
        if primary <= 0
        else "O contraste de ciclo em SMART é positivo."
    )
    reversal = {}
    for label in ("publicada", "painel"):
        a, b = [pools[f"RPGR/{day}/{label}/CLRN1"]["log2_razao"] for day in (150, 200)]
        reversal[label] = None if a is None or b is None else a * b < 0
    if all(reversal.values()):
        summary += " Em RPGR, CLRN1 muda de direção entre D150 e D200 nas duas anotações."
    return {
        "title": "Glia de Müller, ciclo e função",
        "summary": summary,
        "metrics": metrics,
        "limitations": [
            "SMART e 10x usam desenhos distintos do mesmo artigo. Faltam vínculos por animal.",
            "Um pool por condição e dia. A anotação e a maturação podem alterar os sinais.",
            "RNA não identifica destino celular, integração nem recuperação visual.",
        ],
        "details": {
            "criterio_5E": {"referencia_pp": 0, "aumento_contrariado": primary <= 0},
            "inversao_5F_clrn1_rpgr_150_200": reversal,
            "prox1": panels,
            "muller": pools,
            "ambiguidade": _ambiguity(root),
        },
    }
