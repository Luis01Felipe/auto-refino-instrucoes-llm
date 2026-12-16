"""Regra de Commit/Rollback por score global."""

from enum import StrEnum

from auto_refino.domain.models import ValidationReport


class GateDecision(StrEnum):
    COMMIT = "commit"
    ROLLBACK = "rollback"


def decide(
    candidate: ValidationReport,
    stable: ValidationReport | None,
    min_improvement: float = 0.0,
) -> GateDecision:
    """Promove a candidata só se o score global superar o da versão estável."""
    if stable is None:
        return GateDecision.COMMIT
    if candidate.global_score > stable.global_score + min_improvement:
        return GateDecision.COMMIT
    return GateDecision.ROLLBACK
