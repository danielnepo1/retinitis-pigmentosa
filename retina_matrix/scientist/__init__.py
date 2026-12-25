"""Matrix v4 · Computational research · Not for clinical use."""

from .design import design_study
from .protocol import ProtocolSpec
from .workflow import (
    audit_study,
    evaluate_study,
    list_studies,
    preregister,
    propose_next,
    run_study,
)

__all__ = [
    "ProtocolSpec",
    "audit_study",
    "design_study",
    "evaluate_study",
    "list_studies",
    "preregister",
    "propose_next",
    "run_study",
]
