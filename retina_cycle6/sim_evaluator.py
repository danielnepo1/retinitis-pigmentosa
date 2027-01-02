"""C6-MODELS/1, evaluator (F1). Reads a table and returns a verdict for each rule. It receives no truth and no scenario name."""

from math import log2

from . import artifact_audit as aa

SETS = dict(A=dict(markers=["i1", "i2", "x1", "x2"], outcome=["o1", "o2", "o3", "o4", "o5"]),
            B=dict(markers=["i1", "i2"], outcome=["o1", "o2", "o3", "o4", "o5"]))
RULES = ("A_recorded", "B_recorded", "B_refit", "B_abstain")
GAP = log2(1.5)


def registered_rule():
    rule = aa.plan()["rule"]
    return {k: rule[k] for k in ("alpha", "fraction", "minimum_genes", "floor")}


def discordant(per_gene):
    a, b = per_gene["i1"]["log2_ratio"], per_gene["i2"]["log2_ratio"]
    return a is None or b is None or a * b < 0 or abs(a - b) > GAP


def judge(table, one, rule=None):
    rule = rule or registered_rule()
    main, identity = aa.read_contrast(table, one, SETS["A"], rule), aa.read_contrast(table, one, SETS["B"], rule)
    refit = identity["R1_refit"]["verdict"]
    return dict(A_recorded=main["R0_recorded"]["verdict"], B_recorded=identity["R0_recorded"]["verdict"], B_refit=refit,
                B_abstain="INDETERMINATE" if discordant(identity["per_gene"]) else refit), 2 * main["assignments"]
