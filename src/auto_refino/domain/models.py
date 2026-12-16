"""Entidades do domínio do loop de refino."""

from dataclasses import dataclass, field
from enum import StrEnum


class Split(StrEnum):
    """Partição de dados. O Teste Cego nunca entra no loop de refino."""

    TRAIN = "train"
    VALIDATION = "validation"
    BLIND_TEST = "blind_test"


@dataclass(frozen=True, slots=True)
class Case:
    """Um caso do dataset com o gabarito real."""

    case_id: str
    input: str
    expected: str
    split: Split


@dataclass(frozen=True, slots=True)
class LearningVersion:
    """Uma versão do LEARNING.md."""

    version_id: str
    content: str
    parent_id: str | None = None


@dataclass(frozen=True, slots=True)
class CaseResult:
    """Resultado da avaliação de um caso."""

    case_id: str
    answer: str
    score: float
    feedback: str = ""


@dataclass(frozen=True, slots=True)
class ValidationReport:
    """Avaliação agregada de uma versão sobre um lote."""

    version_id: str
    results: list[CaseResult] = field(default_factory=list)

    @property
    def global_score(self) -> float:
        if not self.results:
            return 0.0
        return sum(result.score for result in self.results) / len(self.results)
