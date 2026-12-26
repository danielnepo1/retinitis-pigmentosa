"""Auditable extensions to the frozen Origins and Matrix editions."""

from retina_lab import ROOT

DATA = ROOT / "manifests/discovery"
DOCS = ROOT / "docs/discovery"


def read(name):
    from retina_matrix.validation import parse
    return parse((DATA / (name + ".json")).read_bytes())
