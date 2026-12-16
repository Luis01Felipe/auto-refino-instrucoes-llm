from auto_refino.domain.models import CaseResult, ValidationReport
from auto_refino.domain.score_gate import GateDecision, decide


def _report(version_id: str, scores: list[float]) -> ValidationReport:
    results = [CaseResult(case_id=str(i), answer="", score=s) for i, s in enumerate(scores)]
    return ValidationReport(version_id=version_id, results=results)


def test_commit_quando_nao_ha_versao_estavel() -> None:
    assert decide(_report("v1", [0.5]), None) is GateDecision.COMMIT


def test_commit_quando_score_global_melhora() -> None:
    assert decide(_report("v2", [1.0, 1.0]), _report("v1", [1.0, 0.0])) is GateDecision.COMMIT


def test_rollback_quando_score_global_empata_ou_piora() -> None:
    stable = _report("v1", [1.0, 0.0])
    assert decide(_report("v2", [0.0, 1.0]), stable) is GateDecision.ROLLBACK
    assert decide(_report("v3", [0.0, 0.0]), stable) is GateDecision.ROLLBACK


def test_rollback_quando_melhora_nao_supera_margem_minima() -> None:
    stable = _report("v1", [0.5])
    assert decide(_report("v2", [0.55]), stable, min_improvement=0.1) is GateDecision.ROLLBACK
