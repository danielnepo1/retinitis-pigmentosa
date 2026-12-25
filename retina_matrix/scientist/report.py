"""Report derived exclusively from sealed events. Translate the v4 wire codes only for display."""

from html import escape

from ..bench import MODELS
from .protocol import NOTICE

_VERDICTS = {
    "REFUTADO": "REFUTED",
    "CORROBORADO_IN_SILICO": "CORROBORATED_IN_SILICO",
    "INCONCLUSIVO": "INCONCLUSIVE",
    "BLOQUEADO_POR_DADOS": "BLOCKED_BY_DATA",
}
_CLASSIFICATIONS = {"PRÉ-REGISTRADA": "PREREGISTERED", "EXPLORATÓRIA": "EXPLORATORY"}
_READINGS = {
    "ok": "valid",
    "zero": "zero",
    "abaixo_ld": "below detection",
    "ausente": "missing",
    "saturado": "saturated",
}


def _interval(bounds):
    return " to ".join(f"{x:.6f}" for x in bounds) + " a.u."


def markdown(reg, run, evaluation, proposal):
    p, a = reg["protocol"], evaluation["analysis"]
    primary, cost = evaluation["primary"], run["cost"]
    direction = primary["direction"]
    question = escape(evaluation["hypothesis"])
    for char in ("\\", chr(96), "[", "]", "*", "_", "|"):
        question = question.replace(char, f"&#{ord(char)};")
    lines = [
        f"# {p['id']} · {_CLASSIFICATIONS[evaluation['classification']]}",
        "",
        NOTICE,
        "",
        reg["domain"],
        "",
        f"**{_VERDICTS[a['verdict']]}**",
        "",
        a["reason"],
        "",
        f"> {question}",
        "",
        (
            f"{MODELS[primary['model']]} at {primary['time']} τ. The threshold is a predicted "
            f"{direction} of {primary['margin']} a.u. relative to the negative control."
        ),
        "",
        (
            f"{p['batches']} batches, {p['n_per_group']} animals per arm, {p['technical']} readings "
            f"per animal, channel and time point. Total of {cost['animals']} simulated animals, "
            f"{cost['credits']} credits and {cost['minutes']} simulated operating minutes."
        ),
        "",
        f"QC passed {sum(c['passed'] for c in run['qc'])} of {len(run['qc'])} checks. "
        + ("Blinding maintained." if evaluation["blinded"] else "Groups unblinded after QC."),
        "",
    ]
    if a["n"]:
        lines += ["Evaluable animals by arm", ""]
        lines += [f"- {name} · {n}" for name, n in sorted(a["n"].items())] + [""]
    if a["counts"]:
        lines += ["Primary outcome readings", ""]
        lines += [
            " · ".join(f"{count} {_READINGS[status]}" for status, count in sorted(a["counts"].items())),
            "",
        ]
    for role, bounds in sorted(a["controls_ci"].items()):
        comparison = "Positive minus negative control" if role == "positive" else "Treatment minus sham"
        lines += [f"{comparison} with nominal 95% CI of {_interval(bounds)}", ""]
    if a["ci"] is not None:
        baseline = a["baseline"]
        lines += [
            (
                f"Treatment minus negative control was {a['effect']:.6f} a.u. "
                f"with nominal 95% CI of {_interval(a['ci'])}."
            ),
            "",
            (
                f"Leave-one-batch-out MAE was {baseline['null_mae']:.6f} a.u. for zero effect and "
                f"{baseline['model_mae']:.6f} a.u. for a constant effect."
            ),
            "",
            "| Scenario | Contrast range |",
            "|---|---|",
        ]
        for key, name in [("noise", "Noise"), ("batch", "Batches"), ("missing", "Losses and censoring")]:
            lines.append(f"| {name} | {_interval(a['sensitivity'][key])} |")
        lines += [""]
    if a.get("rival_mae"):
        lines += ["Mean absolute error of prior predictions across batches", ""]
        lines += [
            f"- {name} · {error:.6f} a.u." for name, error in sorted(a["rival_mae"].items())
        ] + [""]
    if proposal:
        lines += ["Next F1 study", "", proposal["reason"], ""]
        if proposal["protocol"]:
            lines += [
                (
                    f"Across {proposal['candidates']} designs, the highest estimated information gain was "
                    f"{proposal['expected_bits']:.4f} bits. [Check prediction and budget](proposal.json)."
                ),
                "",
            ]
    lines += [
        "Next biological experiment to test or refute this prediction",
        "",
        evaluation["wet_assay"],
        "",
        "# SHA-256 audit trail",
        "",
        f"- Preregistration `{reg['sha256']}`",
        f"- Blinded run `{run['sha256']}`",
        f"- Evaluation `{evaluation['sha256']}`",
        "",
    ]
    if proposal:
        lines.insert(-1, f"- Proposal `{proposal['sha256']}`")
    else:
        lines.insert(-1, f"- Exploratory amendment `{evaluation['previous']}`")
    return "\n".join(lines).encode()
