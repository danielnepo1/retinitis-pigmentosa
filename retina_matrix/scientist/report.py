"""Relatório derivado exclusivamente dos eventos selados."""

from html import escape

from ..bench import MODELS
from .protocol import NOTICE


def _interval(bounds):
    return " a ".join(f"{x:.6f}" for x in bounds) + " u.a."


def markdown(reg, run, evaluation, proposal):
    p, a = reg["protocol"], evaluation["analysis"]
    primary, cost = evaluation["primary"], run["cost"]
    direction = "aumento" if primary["direction"] == "increase" else "redução"
    question = escape(evaluation["hypothesis"])
    for char in ("\\", chr(96), "[", "]", "*", "_", "|"):
        question = question.replace(char, f"&#{ord(char)};")
    lines = [
        f"# {p['id']} · {evaluation['classification']}",
        "",
        NOTICE,
        "",
        reg["domain"],
        "",
        f"**{a['verdict']}**",
        "",
        a["reason"],
        "",
        f"> {question}",
        "",
        (
            f"{MODELS[primary['model']]} em {primary['time']} τ. Limiar de {direction} "
            f"de {primary['margin']} u.a. frente ao negativo."
        ),
        "",
        (
            f"{p['batches']} lotes, {p['n_per_group']} animais por braço, {p['technical']} leituras "
            f"por animal, canal e instante. Total de {cost['animals']} animais, "
            f"{cost['credits']} créditos e {cost['minutes']} minutos operacionais simulados."
        ),
        "",
        f"QC aprovado em {sum(c['passed'] for c in run['qc'])} de {len(run['qc'])} verificações. "
        + ("Cegamento mantido." if evaluation["blinded"] else "Grupos abertos após o QC."),
        "",
    ]
    if a["n"]:
        lines += ["Animais avaliáveis por braço", ""]
        lines += [f"- {name} · {n}" for name, n in sorted(a["n"].items())] + [""]
    if a["counts"]:
        lines += ["Leituras no desfecho primário", ""]
        lines += [
            " · ".join(f"{count} {status}" for status, count in sorted(a["counts"].items())),
            "",
        ]
    for role, bounds in sorted(a["controls_ci"].items()):
        comparison = "Positivo menos negativo" if role == "positive" else "Intervenção menos sham"
        lines += [f"{comparison} com IC nominal de 95% de {_interval(bounds)}", ""]
    if a["ci"] is not None:
        baseline = a["baseline"]
        lines += [
            (
                f"Intervenção menos negativo de {a['effect']:.6f} u.a. "
                f"com IC nominal de 95% de {_interval(a['ci'])}"
            ),
            "",
            (
                f"MAE ao omitir lotes de {baseline['null_mae']:.6f} u.a. para efeito zero e "
                f"{baseline['model_mae']:.6f} u.a. para efeito constante."
            ),
            "",
            "| Cenário | Faixa do contraste |",
            "|---|---|",
        ]
        for key, name in [("noise", "Ruído"), ("batch", "Lotes"), ("missing", "Perdas e censura")]:
            lines.append(f"| {name} | {_interval(a['sensitivity'][key])} |")
        lines += [""]
    if a.get("rival_mae"):
        lines += ["Erro absoluto médio das previsões anteriores por lote", ""]
        lines += [
            f"- {name} · {error:.6f} u.a." for name, error in sorted(a["rival_mae"].items())
        ] + [""]
    if proposal:
        lines += ["## Próximo estudo F1", "", proposal["reason"], ""]
        if proposal["protocol"]:
            lines += [
                (
                    f"Entre {proposal['candidates']} desenhos, a estimativa máxima foi de "
                    f"{proposal['expected_bits']:.4f} bits. [Conferir previsão e orçamento](proposal.json)."
                ),
                "",
            ]
    lines += [
        "## Próximo experimento real de bancada necessário para validar ou derrubar",
        "",
        evaluation["wet_assay"],
        "",
        "## Trilha SHA-256",
        "",
        f"- Pré-registro `{reg['sha256']}`",
        f"- Corrida cega `{run['sha256']}`",
        f"- Avaliação `{evaluation['sha256']}`",
        "",
    ]
    if proposal:
        lines.insert(-1, f"- Proposta `{proposal['sha256']}`")
    else:
        lines.insert(-1, f"- Emenda exploratória `{evaluation['previous']}`")
    return "\n".join(lines).encode()
