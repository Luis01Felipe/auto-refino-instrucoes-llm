"""Portas do domínio. Adapters concretos implementam estes contratos."""

from collections.abc import Sequence
from typing import Protocol

from auto_refino.domain.models import Case, CaseResult, LearningVersion, Split, ValidationReport


class DatasetSource(Protocol):
    """Fornece os casos de cada partição."""

    def load(self, split: Split) -> Sequence[Case]: ...


class Learner(Protocol):
    """LLM Aprendiz: propõe um novo LEARNING.md a partir de dados e diagnóstico."""

    def propose(
        self,
        current: LearningVersion | None,
        training_cases: Sequence[Case],
        error_report: ValidationReport | None,
    ) -> str: ...


class Pruner(Protocol):
    """Compactação e Poda (GC) do conteúdo candidato."""

    def prune(self, content: str) -> str: ...


class Executor(Protocol):
    """LLM Executora: responde a um caso usando o LEARNING.md."""

    def answer(self, learning: LearningVersion, case: Case) -> str: ...


class Evaluator(Protocol):
    """Validador híbrido (métricas determinísticas + LLM juíza de modelo distinto)."""

    def evaluate(self, case: Case, answer: str) -> CaseResult: ...


class LearningRepository(Protocol):
    """Armazena versões do LEARNING.md e aponta qual é a estável."""

    def save_candidate(self, content: str, parent: LearningVersion | None) -> LearningVersion: ...

    def stable(self) -> LearningVersion | None: ...

    def promote(self, version: LearningVersion) -> None: ...
