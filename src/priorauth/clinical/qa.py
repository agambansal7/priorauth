from __future__ import annotations

from priorauth.models.clinical import CoverageDecision


def decision_explainability(decision: CoverageDecision) -> dict:
    return {
        "eligible": decision.eligible,
        "reasons": decision.reasons,
        "missing_evidence": decision.missing_evidence,
        "auditable": True,
    }
