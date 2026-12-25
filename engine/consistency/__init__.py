"""Plot consistency engine (Module E)."""

from engine.consistency.findings import CLASSIFICATION_ORDER, GENERATED_LEAN, build_findings
from engine.consistency.report import render_report

__all__ = ["CLASSIFICATION_ORDER", "GENERATED_LEAN", "build_findings", "render_report"]
