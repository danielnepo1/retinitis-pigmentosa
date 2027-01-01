"""Cycle 6. Independent audit, robustness of the molecular signals, rival explanations and what would separate them.

Everything computed here is F1 (arithmetic or seeded simulation) or F2 (an exploratory reading of
public data collected by others), and each record says which. Nothing in this package promotes
evidence, opens a reserved cohort or changes the state of D01, D02, D03, G4 or G6. `clinical_n` is 0.

The audit modules derive their arithmetic from the written plans and do not import the Cycle 5
functions that they check. They were written by the same agent that wrote Cycle 5, with the recorded
results in view: this is an internal computational check, not an independent review.
"""

from pathlib import Path

ID = "RC6/1"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/cycle6"
DOCS = ROOT / "docs/cycle6"
PLANS = DATA / "plans"
RESULTS = DATA / "results"
CLINICAL_N = 0
