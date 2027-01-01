"""Cycle 5. Cone identity, abundance, structure and function kept apart.

Everything computed here is F1 (arithmetic or seeded simulation) unless a record says
otherwise. Nothing in this package reads a private object, promotes evidence or changes
the state of G4, G6, D02 or D03.
"""

from pathlib import Path

ID = "RC5/1"
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "manifests/cycle5"
DOCS = ROOT / "docs/cycle5"
