# Seção 1 — Fundação e arquitetura do sistema

> **Status:** proposta para revisão do Luis (2026-12-16). Nenhum passo desta seção foi aplicado ao repositório ainda; eles serão executados num PR próprio depois da revisão.
>
> **Teste de mesa:** todos os comandos e todo o código desta seção foram executados num clone descartável do repositório, com Python 3.12.3, antes de serem escritos aqui. Resultado no §1.14.
>
> **Fase de [08](../08-plano-de-execucao.md):** pré-requisito de F1 e F2. **Gate de saída:** CI verde no PR e revisão do Luis.

## 1.0 O que esta seção entrega

Quando a seção 1 termina, o repositório tem:

1. Ambiente reprodutível: Python 3.12, dependências de desenvolvimento com versões travadas num arquivo de restrições.
2. Qualidade automática: `ruff` (lint e formatação), `mypy --strict`, `pytest` com marcador para testes que gastam dinheiro, `pre-commit` e CI no GitHub Actions.
3. Estrutura de pastas definida, com o papel de cada uma.
4. Regra de dependência entre camadas da arquitetura hexagonal **imposta por um teste**: o domínio só importa a biblioteca padrão e não faz I/O.
5. Modelo de domínio que torna estruturais os invariantes do desenho: o gabarito não chega à Executora, o feedback só aceita casos do Treino (D1), o Teste Cego só abre com autorização, o zero-shot é a primeira versão estável.
6. Todas as portas (`Protocol`) que as seções 2 a 13 vão implementar.
7. Um esqueleto de **uma iteração** do loop rodando de ponta a ponta com adapters falsos.
8. Três ADRs (registros de decisão de arquitetura) e a documentação atualizada.

**Fica fora desta seção:** chamadas reais de LLM, datasets reais, configuração de run e logs em disco (seção 2), formato textual do `LEARNING.md` (seção 9), estatística do gate (seção 12) e o loop completo (seção 13).

## 1.1 Por que a arquitetura faz parte do método científico

Num artigo, "o Teste Cego nunca entrou no loop" e "a Aprendiz nunca viu casos da Validação" são afirmações que um revisor precisa poder confiar. Se elas dependem só de disciplina, basta um descuido (um `print`, um parâmetro trocado) para invalidar o experimento sem ninguém perceber. Por isso a arquitetura transforma cada invariante em algo que **o código não deixa quebrar**: um tipo que não tem o campo proibido, um construtor que levanta erro, um teste que falha no CI.

| Invariante (de [CLAUDE.md](../../CLAUDE.md) e [07](../07-protocolo-experimental.md)) | Mecanismo no código | Prova automática |
|---|---|---|
| Teste Cego nunca entra no loop 🔒 | `TrainValidationSource` não tem método para o Teste Cego; só `BlindTestVault.open(AuditTicket)` o abre; `TrainFeedback` recusa `BLIND_TEST` e `SEALED_RESERVE` | `test_feedback_recusa_teste_cego_e_reserva`; testes do cofre na seção 3 |
| D1: Aprendiz só recebe erros por caso do Treino 🔒 | `Learner.propose` aceita `TrainFeedback`, nunca `ValidationEvaluation`; `TrainFeedback.from_cases` levanta `LeakageError` para outro split | `mypy --strict`; `test_feedback_recusa_caso_de_validacao`; teste de fiação |
| D1: Validação só alimenta o gate 🔒 | `ValidationEvaluation` só é argumento de `GatePolicy.decide`; da Validação a Aprendiz recebe apenas `GateDecision` | `mypy --strict` |
| O gabarito não vai para a Executora 🔒 | `Executor.answer` recebe `TaskInput`, que não tem campo de gabarito | `mypy --strict` |
| A primeira candidata precisa superar o zero-shot | Todo run começa com `v0` (documento vazio) como estável; `LearningRepository.stable()` nunca devolve `None` | `test_candidata_que_nao_supera_o_zero_shot_e_descartada` |
| Commit/Rollback por score global, nunca por caso | O gate recebe duas `ValidationEvaluation` inteiras | Teste do gate |
| Orçamento por papel (base de D3) | `Usage` e `Budget` por `Role`, com USD em `Decimal` | `test_orcamento_estourado_por_qualquer_dimensao` |
| Scores comparáveis | `CaseScore` só aceita valores em [0, 1] | `test_score_fora_de_0_1_e_recusado` |
| Avaliação vazia não vira número | `ValidationEvaluation.mean` levanta `EmptyEvaluationError` | `test_media_de_avaliacao_vazia_levanta_erro` |
| Cada versão é rastreável | `version_id` = SHA-256 do conteúdo canônico | `test_hash_de_conteudo_e_deterministico` |
| Domínio puro (sem frameworks, SDKs, I/O, relógio) | Lista de importações permitidas por camada | `tests/architecture/test_layers.py` |

## 1.2 Pré-requisitos

- **Máquina:** Linux ou macOS (no Windows, use WSL2). Os comandos abaixo são para `bash`.
- **Git** configurado com acesso de escrita ao repositório.
- **Python 3.12.x** instalado e acessível como `python3.12`. Verifique com `python3.12 --version` → deve imprimir `Python 3.12.` seguido de um número. Se o comando não existir, instale o Python 3.12 pelo gerenciador do sistema ou pelo instalador oficial de python.org. Não use 3.13 nesta etapa: o projeto declara `>=3.12` e o CI roda em 3.12, a versão mínima, para garantir que nada dependa de recurso mais novo.
- **Nenhuma chave de API** é necessária nesta seção.

**Por que 3.12 e não "a mais recente":** o artigo precisa ser reproduzível por terceiros. Fixar a versão mínima no CI garante que o código roda nela; a versão exata de cada run real é registrada no log (seção 2).

## 1.3 Ambiente e ferramentas

### Passo 1.3.1 — Criar a branch da seção

- **Objetivo:** isolar o trabalho da seção 1 num branch próprio.
- **Depende de:** nada.
- **Entradas:** clone atualizado do repositório.
- **Faça exatamente:**
  1. `git checkout main`
  2. `git pull origin main`
  3. `git checkout -b secao-01-fundacao`
- **Saída:** branch `secao-01-fundacao`. Se o seu ambiente impõe um nome de branch (por exemplo, uma sessão de agente com branch pré-definido), use o nome imposto e troque-o também no passo 1.10.2.
- **Pronto quando:** `git branch --show-current` imprime `secao-01-fundacao`.
- **Por quê:** [CLAUDE.md](../../CLAUDE.md) proíbe commit direto na `main`; toda entrega passa por PR revisado pelo Luis.
- **Não faça:** não comece a partir de um branch antigo de outra seção.
- **Commit:** nenhum.

### Passo 1.3.2 — Criar o ambiente virtual

- **Objetivo:** ter um Python 3.12 isolado do sistema.
- **Depende de:** 1.3.1.
- **Entradas:** `python3.12` instalado.
- **Faça exatamente:**
  1. Na raiz do repositório: `python3.12 -m venv .venv`
  2. `source .venv/bin/activate`
  3. `python -m pip install --upgrade pip`
- **Saída:** pasta `.venv/` (já ignorada pelo `.gitignore`).
- **Pronto quando:** `python --version` imprime `Python 3.12.` seguido de um número, e `which python` termina em `.venv/bin/python`.
- **Por quê:** dependências do projeto não podem se misturar com as do sistema; isso também evita que um pacote instalado globalmente faça um teste passar por acaso.
- **Não faça:** não rode `pip install` fora do `.venv` ativado. Não commite a pasta `.venv/`.
- **Commit:** nenhum.

### Passo 1.3.3 — Declarar as ferramentas de desenvolvimento e suas regras no `pyproject.toml`

- **Objetivo:** um único arquivo define dependências de desenvolvimento e a configuração de lint, formatação, tipos e testes.
- **Depende de:** 1.3.2.
- **Entradas:** `pyproject.toml` atual.
- **Faça exatamente:**
  1. Substitua o conteúdo inteiro do `pyproject.toml` por:

```toml
[build-system]
requires = ["setuptools>=69"]
build-backend = "setuptools.build_meta"

[project]
name = "auto-refino"
version = "0.0.1"
description = "Auto refino de instruções (LEARNING.md versionado) como alternativa a Fine-Tuning e RAG"
readme = "README.md"
requires-python = ">=3.12"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=9.2",
    "pytest-cov>=7.1",
    "ruff>=0.17.7",
    "mypy>=2.5",
    "pre-commit>=4.7",
]

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
addopts = ["--strict-markers", "-m", "not llm"]
markers = ["llm: chama uma LLM real e custa dinheiro; rode só com -m llm"]
xfail_strict = true

[tool.ruff]
line-length = 100
target-version = "py312"
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "W", "F", "I", "N", "UP", "B", "SIM", "RET", "C90", "PT", "RUF"]

[tool.ruff.lint.mccabe]
max-complexity = 8

[tool.mypy]
python_version = "3.12"
strict = true
files = ["src", "tests"]
mypy_path = "src"
```

  2. `pip install -e ".[dev]"`
  3. `ruff format .` (formata o código existente uma vez)
- **Saída:** `pyproject.toml` alterado.
- **Pronto quando:** os quatro comandos abaixo terminam sem erro, com estas últimas linhas:
  - `ruff check .` → `All checks passed!`
  - `ruff format --check .` → `N files already formatted` (N é o número de arquivos)
  - `mypy` → `Success: no issues found in N source files`
  - `pytest` → `4 passed` (os testes atuais de `test_score_gate.py`)
- **Por quê, regra por regra:**
  - `dependencies = []`: o pacote ainda não depende de nada em tempo de execução. Cada seção adiciona só o que usar, com justificativa.
  - Versões mínimas (`>=`) no `pyproject.toml` e versões exatas no arquivo de restrições (passo 1.3.4): o `pyproject` diz o que é compatível; o arquivo de restrições diz o que foi efetivamente usado.
  - `--strict-markers` e `-m "not llm"`: um teste que chama LLM real custa dinheiro; ele só roda quando alguém pede explicitamente (`pytest -m llm`). Um marcador digitado errado vira erro, em vez de silenciosamente rodar o teste caro.
  - `xfail_strict = true`: um teste marcado como "falha esperada" que passa vira erro, para ninguém esquecer uma marcação velha.
  - Regras do ruff: `E`, `W`, `F` (erros básicos), `I` (ordem de imports), `N` (nomes PEP 8), `UP` (sintaxe moderna do 3.12), `B` (bugs comuns), `SIM` (simplificações), `RET` (proíbe `else` depois de `return`, o que força cláusulas de guarda e evita *arrow code*), `C90` com complexidade máxima 8 (funções pequenas, SOLID), `PT` (boas práticas do pytest), `RUF`.
  - `mypy` com `strict = true` em `src` e `tests`: os invariantes D1 e "gabarito não vai para a Executora" são garantidos por tipos; sem modo estrito, essa garantia não existe.
- **Não faça:** não adicione bibliotecas de execução (pandas, SDKs de LLM) aqui; elas entram nas seções que as usam. Não desligue regras do ruff para um arquivo sem registrar o motivo num comentário na mesma linha.
- **Commit:** `Configura ruff, mypy estrito e pytest com marcador de LLM real`

### Passo 1.3.4 — Travar as versões exatas das ferramentas

- **Objetivo:** qualquer pessoa instala exatamente as mesmas versões.
- **Depende de:** 1.3.3.
- **Faça exatamente:**
  1. `mkdir -p requirements`
  2. `pip freeze --exclude-editable | sort > requirements/dev-lock.txt`
  3. Abra o arquivo e confira que ele contém linhas `nome==versão` e **não** contém `auto-refino` nem caminhos locais (`file://`).
  4. Teste a instalação travada: `pip install -e ".[dev]" -c requirements/dev-lock.txt` deve terminar sem erro.
- **Saída:** `requirements/dev-lock.txt`.
- **Pronto quando:** o arquivo existe, tem as ferramentas abaixo nestas versões (as mais recentes em 2026-12-16, conferidas no PyPI) ou mais novas, e a instalação do item 4 funciona: `ruff==0.17.7`, `mypy==2.5.0`, `pytest==9.2.0`, `pytest-cov==7.1.0`, `pre-commit==4.7.0`.
- **Por quê:** uma mudança de versão do `mypy` ou do `ruff` pode fazer o CI ficar vermelho sem nenhuma mudança no nosso código. Com o arquivo de restrições, isso só acontece quando alguém atualiza o arquivo de propósito.
- **Como atualizar no futuro:** `pip install --upgrade <pacote>`, rodar todos os testes, regenerar o arquivo com o comando do item 2, e commitar com a mensagem explicando o motivo.
- **Não faça:** não edite o arquivo à mão.
- **Commit:** `Trava as versões das ferramentas de desenvolvimento`

### Passo 1.3.5 — Configurar o pre-commit

- **Objetivo:** barrar, antes do commit, código fora do padrão e arquivos proibidos (segredos e dados).
- **Depende de:** 1.3.4.
- **Faça exatamente:**
  1. Crie `.pre-commit-config.yaml` com:

```yaml
# Hooks locais: usam as versões instaladas no .venv (travadas em requirements/dev-lock.txt).
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --fix
        language: system
        types: [python]
      - id: ruff-format
        name: ruff format
        entry: ruff format
        language: system
        types: [python]
      - id: mypy
        name: mypy --strict
        entry: mypy
        language: system
        types: [python]
        pass_filenames: false
      - id: proibir-dados-e-segredos
        name: proibir .env, data/ e runs/ no commit
        entry: "Arquivo proibido no git (segredo ou dado): ver CLAUDE.md"
        language: fail
        files: '(^|/)\.env$|^data/|^runs/'
```

  2. `pre-commit install`
  3. `pre-commit run --all-files`
- **Saída:** `.pre-commit-config.yaml`; gancho instalado em `.git/hooks/pre-commit` (local, não vai para o git).
- **Pronto quando:** o item 3 mostra `Passed` ou `Skipped` em todos os ganchos. Verificação do bloqueio: `mkdir -p data && echo x > data/teste.csv && git add -f data/teste.csv && git commit -m teste` deve **falhar** com `Arquivo proibido no git (segredo ou dado)`. Depois desfaça: `git reset HEAD data/teste.csv && rm data/teste.csv`.
- **Por quê:** os ganchos usam `language: system`, ou seja, as ferramentas do `.venv`, travadas no passo 1.3.4; assim o pre-commit e o CI usam exatamente as mesmas versões. O gancho `proibir-dados-e-segredos` existe porque o `.gitignore` pode ser contornado com `git add -f`, e [CLAUDE.md](../../CLAUDE.md) proíbe commitar `.env` e dados com licença restritiva.
- **Não faça:** não use `git commit --no-verify` para pular os ganchos.
- **Commit:** `Adiciona pre-commit com lint, tipos e bloqueio de dados e segredos`

### Passo 1.3.6 — Configurar o CI no GitHub Actions

- **Objetivo:** todo PR e todo push na `main` passam pelas mesmas verificações, numa máquina limpa.
- **Depende de:** 1.3.4.
- **Faça exatamente:**
  1. `mkdir -p .github/workflows`
  2. Crie `.github/workflows/ci.yml` com:

```yaml
name: CI

on:
  pull_request:
  push:
    branches: [main]

jobs:
  qualidade:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: requirements/dev-lock.txt
      - name: Instalar dependências travadas
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]" -c requirements/dev-lock.txt
      - name: Lint
        run: ruff check .
      - name: Formatação
        run: ruff format --check .
      - name: Tipos (mypy estrito)
        run: mypy
      - name: Testes (sem LLM real) e cobertura do domínio
        run: pytest --cov=auto_refino.domain --cov-report=term-missing --cov-fail-under=90
```

- **Saída:** `.github/workflows/ci.yml`.
- **Pronto quando:** depois do push (passo 1.10.2), a aba *Checks* do PR mostra o job `qualidade` verde.
- **Por quê:** o CI roda numa máquina sem nada instalado, o que pega dependências esquecidas. A cobertura mínima de 90% vale só para o domínio, onde ficam as regras que sustentam a validade do experimento; adapters são cobertos por testes de contrato nas seções seguintes. As versões das *actions* (`checkout@v7`, `setup-python@v7`) são as da documentação oficial do `actions/setup-python` consultada em 2026-12-16.
- **Não faça:** não adicione chaves de API ao CI. Testes marcados `llm` nunca rodam no CI.
- **Commit:** `Adiciona CI com lint, tipos, testes e cobertura do domínio`

## 1.4 Estrutura de pastas

### Passo 1.4.1 — Adotar a estrutura de pastas

- **Objetivo:** cada tipo de arquivo tem um lugar único e conhecido.
- **Depende de:** 1.3.3.
- **Faça exatamente:** crie só as pastas marcadas com **(seção 1)**. As demais aparecem aqui para que todos saibam onde as coisas vão ficar, mas só são criadas na seção indicada (o git não guarda pastas vazias, e pastas vazias sugerem trabalho que não existe).

```text
auto-refino-instrucoes-llm/
├── CLAUDE.md, README.md, REFERENCIAS.md, referencias.bib
├── pyproject.toml                  # dependências e configuração das ferramentas
├── requirements/dev-lock.txt       # versões exatas (seção 1)
├── .pre-commit-config.yaml         # (seção 1)
├── .github/workflows/ci.yml        # (seção 1)
├── .env.example                    # nomes das variáveis de ambiente, sem valores (seção 6)
├── configs/                        # configurações de run versionadas, TOML (seção 2)
├── prompts/                        # prompts versionados por papel (seções 9 a 11)
├── docs/
│   ├── adr/                        # registros de decisão de arquitetura (seção 1)
│   ├── data-cards/                 # um card por dataset (seção 3)
│   ├── 12-roadmap/                 # este roadmap
│   └── templates/
├── src/auto_refino/
│   ├── domain/                     # entidades, regras puras e portas (seção 1)
│   ├── application/                # casos de uso que orquestram o loop (seção 1)
│   ├── adapters/                   # implementações concretas das portas (seções 2 a 11)
│   └── entrypoints/                # CLI: monta adapters e casos de uso (seção 2)
├── analysis/                       # scripts de análise estatística do artigo (seção 17)
├── tests/
│   ├── architecture/               # regras de camada (seção 1)
│   ├── fakes/                      # adapters falsos para testar o núcleo (seção 1)
│   ├── unit/domain/                # (seção 1)
│   ├── unit/application/           # (seção 1)
│   ├── contract/                   # testes que todo adapter de uma porta deve passar (seção 2)
│   └── integration/                # testes com LLM real, marcados `llm` (seção 6)
├── data/                           # NÃO versionado: brutos, splits, cofre (seção 3)
└── runs/                           # NÃO versionado: logs, cache, artefatos (seção 2)
```

  Comandos:
  1. `mkdir -p docs/adr tests/architecture tests/fakes tests/unit/domain tests/unit/application`
  2. `touch tests/__init__.py tests/architecture/__init__.py tests/fakes/__init__.py tests/unit/__init__.py tests/unit/domain/__init__.py tests/unit/application/__init__.py`
- **Saída:** pastas e arquivos `__init__.py` vazios.
- **Pronto quando:** `pytest` continua com `4 passed`.
- **Por quê:** `tests/` é um pacote (`__init__.py`) para que os testes possam importar os fakes como `tests.fakes.ports`. `analysis/` fica **fora** de `src/auto_refino`, porque a análise estatística do artigo é um consumidor dos logs e pode usar bibliotecas (pandas, scipy) que o sistema não deve carregar. `data/` e `runs/` já estão no `.gitignore` e no bloqueio do pre-commit.
- **Commit:** junto com o passo 1.5.1.

## 1.5 Camadas e regra de dependência

```mermaid
flowchart TB
    subgraph Hexagono ["Núcleo (só stdlib, sem I/O)"]
        D["domain<br/>entidades, regras puras, portas (Protocol)"]
        A["application<br/>casos de uso: orquestram via portas"]
        A --> D
    end
    AD["adapters<br/>LLMs, arquivos, datasets, tools"] --> D
    E["entrypoints<br/>CLI: monta tudo"] --> A
    E --> AD
    E --> D
```

Regras, em ordem de importância:

1. `domain` importa apenas a biblioteca padrão e o próprio `domain`. Dos módulos da biblioteca padrão, **não** pode importar os que fazem I/O, leem relógio ou ambiente, ou carregam código dinamicamente (`os`, `sys`, `pathlib`, `io`, `time`, `logging`, `subprocess`, `socket`, `importlib` e outros listados no teste).
2. `application` segue a mesma regra e pode importar também `domain`.
3. `adapters` pode importar `domain` e bibliotecas externas, mas **não** `application` nem `entrypoints`.
4. `entrypoints` pode importar tudo. É a raiz de composição: o único lugar que sabe quais adapters concretos são usados.
5. Imports relativos (`from . import x`) são proibidos no núcleo; use sempre o caminho absoluto `auto_refino.…`.

**Por que o domínio não pode nem ler o relógio:** tudo o que vem de fora (hora, aleatoriedade, arquivos, rede) entra por uma porta ou por parâmetro, como o `random.Random` com seed que o caso de uso recebe. Assim, o mesmo domínio com as mesmas entradas dá sempre o mesmo resultado, o que é a base da reprodutibilidade do artigo.

### Passo 1.5.1 — Impor as camadas com um teste

- **Objetivo:** uma importação proibida quebra o CI.
- **Depende de:** 1.4.1.
- **Faça exatamente:** crie `tests/architecture/test_layers.py` com:

```python
"""Impõe as regras de camada da arquitetura hexagonal (ADR-0001).

Cada camada tem uma lista do que pode importar. Uma importação fora da lista quebra o teste.
"""

import ast
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parents[2] / "src" / "auto_refino"
STDLIB = frozenset(sys.stdlib_module_names)

# Módulos da stdlib que fazem I/O, leem relógio/ambiente ou carregam código dinamicamente.
# O núcleo (domain e application) recebe essas capacidades por portas, nunca direto.
IMPURE_STDLIB = frozenset(
    {
        "asyncio",
        "http",
        "importlib",
        "io",
        "logging",
        "multiprocessing",
        "os",
        "pathlib",
        "shutil",
        "socket",
        "sqlite3",
        "ssl",
        "subprocess",
        "sys",
        "tempfile",
        "threading",
        "time",
        "urllib",
    }
)


def _imported_modules(path: Path) -> Iterator[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module
        if isinstance(node, ast.ImportFrom) and node.level > 0:
            yield "<relative>"


def _files(layer: str) -> list[Path]:
    return sorted((PACKAGE_ROOT / layer).rglob("*.py"))


def _is_allowed_in_core(module: str, own_layers: tuple[str, ...]) -> bool:
    top = module.split(".")[0]
    if top in STDLIB:
        return top not in IMPURE_STDLIB
    return any(module == own or module.startswith(f"{own}.") for own in own_layers)


@pytest.mark.parametrize(
    ("layer", "allowed_internal"),
    [
        ("domain", ("auto_refino.domain",)),
        ("application", ("auto_refino.domain", "auto_refino.application")),
    ],
)
def test_core_layers_import_only_pure_stdlib_and_inner_layers(
    layer: str, allowed_internal: tuple[str, ...]
) -> None:
    violations = [
        f"{path.relative_to(PACKAGE_ROOT)} importa {module}"
        for path in _files(layer)
        for module in _imported_modules(path)
        if not _is_allowed_in_core(module, allowed_internal)
    ]
    assert violations == []


def test_adapters_do_not_import_application_or_entrypoints() -> None:
    forbidden = ("auto_refino.application", "auto_refino.entrypoints")
    violations = [
        f"{path.relative_to(PACKAGE_ROOT)} importa {module}"
        for path in _files("adapters")
        for module in _imported_modules(path)
        if module.startswith(forbidden) or module == "<relative>"
    ]
    assert violations == []
```

- **Saída:** `tests/architecture/test_layers.py`.
- **Pronto quando:**
  1. `pytest tests/architecture` → `3 passed`.
  2. Teste negativo: acrescente a linha `import os` ao final de `src/auto_refino/domain/models.py`, rode `pytest tests/architecture` e confirme `1 failed` mencionando `importa os`. Remova a linha e confirme `3 passed` de novo.
- **Por quê:** a lista do que é **permitido** é mais segura que uma lista do que é proibido: uma biblioteca nova que ninguém lembrou de proibir já fica bloqueada. Considerei o `import-linter`, mas a regra principal ("o domínio só usa a biblioteca padrão") é uma lista de permissões, que o `import-linter` não expressa diretamente; o teste em Python resolve com zero dependências e roda junto com o `pytest`.
- **Não faça:** não adicione exceções à lista para "fazer passar". Uma exceção é uma decisão de arquitetura: registre um ADR e peça revisão.
- **Commit:** `Impõe as camadas da arquitetura hexagonal com teste de importações`

## 1.6 Modelo de domínio

O modelo atual (`models.py`, `score_gate.py`, `ports.py`) é substituído por módulos menores, cada um com uma responsabilidade. Mapa da migração:

| Hoje | Depois | Mudança e motivo |
|---|---|---|
| `Case(case_id, input, expected, split)` | `TaskInput` + `GoldLabel` + `LabeledCase` | Separa o que a LLM vê do gabarito: a Executora não tem como receber o gabarito |
| `Split` com 3 valores | `Split` com 4 valores | Acrescenta `SEALED_RESERVE` (Teste Cego v2 de [07 §2.3](../07-protocolo-experimental.md)) |
| `LearningVersion(version_id, content, parent_id)` | `Rule`, `LearningDocument`, `LearningVersion`, `content_hash` | Regras com ID estável (diffs, região de confiança, intervenção da H10); id da versão = hash do conteúdo |
| `CaseResult` + `ValidationReport` | `Prediction`, `CaseScore`, `TrainFeedback`, `ValidationEvaluation` | Os dois canais de D1 viram tipos diferentes |
| `ValidationReport.global_score` (0,0 se vazio) | `ValidationEvaluation.mean` (erro se vazio) | Falha silenciosa vira erro explícito |
| `score_gate.decide(candidate, stable or None)` | `GatePolicy` (Protocol) + `ThresholdGate` | Política plugável para D2; sem caso "sem estável" |
| — | `Usage`, `Budget`, `Role` | Base da contabilidade de custo (D3) |
| — | `CandidateProposed`, `GateDecided`, `RunEvent` | Eventos que a seção 2 grava em JSONL |
| — | `errors.py` | Erros do domínio com nomes que dizem qual invariante foi violado |

### Passo 1.6.1 — Substituir o modelo de domínio

- **Objetivo:** o domínio passa a expressar os invariantes do desenho em tipos.
- **Depende de:** 1.5.1.
- **Faça exatamente:**
  1. Apague `src/auto_refino/domain/models.py`, `src/auto_refino/domain/score_gate.py` e `tests/test_score_gate.py` (os casos desse teste migram para `tests/unit/domain/test_invariants.py` no item 10).
  2. Crie `src/auto_refino/domain/errors.py`:

```python
"""Erros do domínio. Toda violação de invariante científico levanta um destes."""


class DomainError(Exception):
    """Base de todos os erros do domínio."""


class LeakageError(DomainError):
    """Um dado entrou num lugar proibido pelo desenho (ex.: caso de Validação no feedback)."""


class EmptyEvaluationError(DomainError):
    """Tentativa de agregar uma avaliação sem casos."""


class InvalidScoreError(DomainError):
    """Score fora do intervalo [0, 1]."""
```

  3. Crie `src/auto_refino/domain/cases.py`:

```python
"""Casos, partições e a separação entre o que a LLM vê e o gabarito."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum

from auto_refino.domain.errors import DomainError

type CaseId = str
type Scalar = str | int | float | bool | None


class Split(StrEnum):
    """Partição de dados. Só TRAIN e VALIDATION entram no loop."""

    TRAIN = "train"
    VALIDATION = "validation"
    BLIND_TEST = "blind_test"
    SEALED_RESERVE = "sealed_reserve"


@dataclass(frozen=True, slots=True)
class TaskInput:
    """O que a LLM Executora pode ver de um caso. Nunca contém o gabarito."""

    case_id: CaseId
    text: str
    features: Mapping[str, Scalar] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class GoldLabel:
    """O gabarito de um caso. Só o Validador e a Aprendiz (no Treino) o recebem."""

    case_id: CaseId
    expected: str


@dataclass(frozen=True, slots=True)
class LabeledCase:
    """Um caso completo: entrada, gabarito e partição."""

    task: TaskInput
    gold: GoldLabel
    split: Split

    def __post_init__(self) -> None:
        if self.task.case_id != self.gold.case_id:
            raise DomainError(f"ids divergentes: {self.task.case_id} != {self.gold.case_id}")
```

  4. Crie `src/auto_refino/domain/learning.py`:

```python
"""O artefato aprendido: o LEARNING.md como estrutura de regras com IDs estáveis."""

import hashlib
from dataclasses import dataclass
from enum import StrEnum


class Section(StrEnum):
    """Seções fixas do LEARNING.md (CLAUDE.md, invariantes do desenho)."""

    STATISTICAL_PATTERNS = "Padrões Estatísticos"
    DECISION_HEURISTICS = "Heurísticas de Decisão"
    ANTI_PATTERNS = "Anti-padrões"


@dataclass(frozen=True, slots=True)
class Rule:
    """Uma regra. O rule_id sobrevive entre versões para permitir diffs e a intervenção da H10."""

    rule_id: str
    section: Section
    text: str


@dataclass(frozen=True, slots=True)
class LearningDocument:
    """Conteúdo de um LEARNING.md. A renderização canônica fica na seção 10 do roadmap."""

    rules: tuple[Rule, ...]


@dataclass(frozen=True, slots=True)
class LearningVersion:
    """Uma versão imutável. O id é o hash do conteúdo canônico."""

    version_id: str
    document: LearningDocument
    parent_id: str | None


def content_hash(canonical_text: str) -> str:
    """SHA-256 em hexadecimal do texto canônico; é o version_id."""
    return hashlib.sha256(canonical_text.encode("utf-8")).hexdigest()
```

  5. Crie `src/auto_refino/domain/evaluation.py`:

```python
"""Respostas, scores e os dois canais separados pela decisão D1."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Self

from auto_refino.domain.cases import CaseId, GoldLabel, LabeledCase, Split, TaskInput
from auto_refino.domain.errors import EmptyEvaluationError, InvalidScoreError, LeakageError


@dataclass(frozen=True, slots=True)
class Prediction:
    case_id: CaseId
    answer: str
    version_id: str


@dataclass(frozen=True, slots=True)
class CaseScore:
    case_id: CaseId
    value: float
    rationale: str = ""

    def __post_init__(self) -> None:
        if not 0.0 <= self.value <= 1.0:
            raise InvalidScoreError(f"score {self.value} fora de [0, 1] em {self.case_id}")


@dataclass(frozen=True, slots=True)
class CaseFeedback:
    task: TaskInput
    gold: GoldLabel
    prediction: Prediction
    score: CaseScore


@dataclass(frozen=True, slots=True)
class TrainFeedback:
    """Canal 1 (D1): erros por caso, só do Treino, para a LLM Aprendiz."""

    version_id: str
    items: tuple[CaseFeedback, ...]

    @classmethod
    def from_cases(
        cls,
        version_id: str,
        cases: Sequence[LabeledCase],
        predictions: Sequence[Prediction],
        scores: Sequence[CaseScore],
    ) -> Self:
        leaked = [case.task.case_id for case in cases if case.split is not Split.TRAIN]
        if leaked:
            raise LeakageError(f"casos fora do Treino no feedback: {leaked}")
        items = tuple(
            CaseFeedback(task=case.task, gold=case.gold, prediction=prediction, score=score)
            for case, prediction, score in zip(cases, predictions, scores, strict=True)
        )
        return cls(version_id=version_id, items=items)


@dataclass(frozen=True, slots=True)
class ValidationEvaluation:
    """Canal 2 (D1): scores por caso da Validação. Só o GatePolicy recebe isto."""

    version_id: str
    scores: tuple[CaseScore, ...]

    @property
    def mean(self) -> float:
        if not self.scores:
            raise EmptyEvaluationError(f"avaliação vazia da versão {self.version_id}")
        return sum(score.value for score in self.scores) / len(self.scores)
```

  6. Crie `src/auto_refino/domain/gate.py`:

```python
"""Gate de Commit/Rollback. A política estatística (D2) entra na seção 11, se aprovada."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from auto_refino.domain.evaluation import ValidationEvaluation


class GateDecision(StrEnum):
    COMMIT = "commit"
    ROLLBACK = "rollback"


@dataclass(frozen=True, slots=True)
class GateVerdict:
    decision: GateDecision
    candidate_mean: float
    stable_mean: float
    policy: str


class GatePolicy(Protocol):
    def decide(
        self, candidate: ValidationEvaluation, stable: ValidationEvaluation
    ) -> GateVerdict: ...


@dataclass(frozen=True, slots=True)
class ThresholdGate:
    """Regra atual do repositório: promove se a média supera a da estável + margem.

    Não há caso "sem estável": o loop começa com a versão vazia (zero-shot) como estável.
    """

    min_improvement: float = 0.0

    def decide(self, candidate: ValidationEvaluation, stable: ValidationEvaluation) -> GateVerdict:
        decision = (
            GateDecision.COMMIT
            if candidate.mean > stable.mean + self.min_improvement
            else GateDecision.ROLLBACK
        )
        return GateVerdict(decision, candidate.mean, stable.mean, "threshold")
```

  7. Crie `src/auto_refino/domain/budget.py`:

```python
"""Contabilidade de custo por papel, base da decisão D3 (orçamento igual)."""

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import Self


class Role(StrEnum):
    LEARNER = "learner"
    EXECUTOR = "executor"
    JUDGE = "judge"
    PRUNER = "pruner"


@dataclass(frozen=True, slots=True)
class Usage:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    usd: Decimal = Decimal("0")

    def __add__(self, other: Self) -> Self:
        return type(self)(
            calls=self.calls + other.calls,
            input_tokens=self.input_tokens + other.input_tokens,
            output_tokens=self.output_tokens + other.output_tokens,
            usd=self.usd + other.usd,
        )


@dataclass(frozen=True, slots=True)
class Budget:
    max_calls: int
    max_input_tokens: int
    max_output_tokens: int
    max_usd: Decimal

    def is_exceeded_by(self, usage: Usage) -> bool:
        return (
            usage.calls > self.max_calls
            or usage.input_tokens > self.max_input_tokens
            or usage.output_tokens > self.max_output_tokens
            or usage.usd > self.max_usd
        )
```

  8. Crie `src/auto_refino/domain/events.py`:

```python
"""Eventos do run. A seção 6 do roadmap os grava em JSONL, um por linha."""

from dataclasses import dataclass

from auto_refino.domain.gate import GateVerdict


@dataclass(frozen=True, slots=True)
class CandidateProposed:
    iteration: int
    version_id: str
    parent_id: str


@dataclass(frozen=True, slots=True)
class GateDecided:
    iteration: int
    candidate_id: str
    stable_id: str
    gate_query_index: int
    verdict: GateVerdict


type RunEvent = CandidateProposed | GateDecided
```

  9. Substitua `src/auto_refino/domain/ports.py` pelo conteúdo do passo 1.7.1.
  10. Crie `tests/unit/domain/test_invariants.py` (usa `make_case`, criado no passo 1.8.2; crie os dois arquivos antes de rodar os testes):

```python
from decimal import Decimal

import pytest

from auto_refino.domain.budget import Budget, Usage
from auto_refino.domain.cases import GoldLabel, LabeledCase, Split, TaskInput
from auto_refino.domain.errors import (
    DomainError,
    EmptyEvaluationError,
    InvalidScoreError,
    LeakageError,
)
from auto_refino.domain.evaluation import (
    CaseScore,
    Prediction,
    TrainFeedback,
    ValidationEvaluation,
)
from auto_refino.domain.gate import GateDecision, ThresholdGate
from auto_refino.domain.learning import content_hash
from tests.fakes.ports import make_case


def _evaluation(version_id: str, values: list[float]) -> ValidationEvaluation:
    scores = tuple(CaseScore(str(i), value) for i, value in enumerate(values))
    return ValidationEvaluation(version_id, scores)


def test_caso_com_ids_divergentes_e_recusado() -> None:
    with pytest.raises(DomainError):
        LabeledCase(TaskInput("a", "x"), GoldLabel("b", "y"), Split.TRAIN)


def test_feedback_recusa_caso_de_validacao() -> None:
    case = make_case("v1", "x", "y", Split.VALIDATION)
    with pytest.raises(LeakageError):
        TrainFeedback.from_cases("v0", [case], [Prediction("v1", "y", "v0")], [CaseScore("v1", 1)])


@pytest.mark.parametrize("split", [Split.BLIND_TEST, Split.SEALED_RESERVE])
def test_feedback_recusa_teste_cego_e_reserva(split: Split) -> None:
    case = make_case("c1", "x", "y", split)
    with pytest.raises(LeakageError):
        TrainFeedback.from_cases("v0", [case], [Prediction("c1", "y", "v0")], [CaseScore("c1", 1)])


@pytest.mark.parametrize("value", [-0.01, 1.01])
def test_score_fora_de_0_1_e_recusado(value: float) -> None:
    with pytest.raises(InvalidScoreError):
        CaseScore("c1", value)


def test_media_de_avaliacao_vazia_levanta_erro() -> None:
    with pytest.raises(EmptyEvaluationError):
        _ = _evaluation("v0", []).mean


def test_gate_promove_so_acima_da_margem() -> None:
    gate = ThresholdGate(min_improvement=0.1)
    stable = _evaluation("v0", [0.5])
    assert gate.decide(_evaluation("v1", [0.55]), stable).decision is GateDecision.ROLLBACK
    assert gate.decide(_evaluation("v2", [0.7]), stable).decision is GateDecision.COMMIT


def test_gate_empate_e_rollback() -> None:
    stable = _evaluation("v0", [1.0, 0.0])
    assert ThresholdGate().decide(_evaluation("v1", [0.0, 1.0]), stable).decision is (
        GateDecision.ROLLBACK
    )


def test_hash_de_conteudo_e_deterministico() -> None:
    assert content_hash("abc") == content_hash("abc")
    assert content_hash("abc") != content_hash("abd")


def test_orcamento_estourado_por_qualquer_dimensao() -> None:
    budget = Budget(max_calls=10, max_input_tokens=100, max_output_tokens=50, max_usd=Decimal("1"))
    assert not budget.is_exceeded_by(Usage(10, 100, 50, Decimal("1")))
    assert budget.is_exceeded_by(Usage(11, 0, 0, Decimal("0")))
    assert budget.is_exceeded_by(Usage(0, 0, 0, Decimal("1.01")))
```

- **Saída:** 7 módulos em `src/auto_refino/domain/`, um arquivo de teste; 3 arquivos apagados.
- **Pronto quando:** depois do passo 1.8.2, `pytest tests/unit/domain` → `11 passed`, e `mypy` sem erros.
- **Decisões de desenho e por quê:**
  - **`frozen=True, slots=True` em toda entidade:** imutável e sem atributos acidentais. Um objeto que já foi avaliado não pode ser alterado depois, o que torna os logs confiáveis.
  - **`TaskInput.features`:** além do texto, um caso tabular guarda os atributos originais. A Executora recebe o texto renderizado; as Tools da Aprendiz (seção 11) recebem os atributos do Treino para análise estatística.
  - **`GoldLabel.expected` é `str`:** todas as tarefas do portfólio têm saída serializável em texto (classe, número, JSON). A métrica de cada tarefa (seção 10) interpreta o texto.
  - **`Section` com os nomes em português como valor:** são exatamente os títulos de seção do `LEARNING.md` definidos em [01](../01-concepcao.md) e [CLAUDE.md](../../CLAUDE.md).
  - **`version_id` = SHA-256 do texto canônico:** duas versões com o mesmo conteúdo têm o mesmo id, e um id prova qual texto foi usado num run. A forma canônica do texto é definida na seção 9.
  - **USD em `Decimal`:** somas de milhares de chamadas em `float` acumulam erro de arredondamento; num artigo que compara custo, isso importa.
  - **`ThresholdGate` mantém a regra atual** (média da candidata > média da estável + margem). A política estatística de D2 só entra na seção 12, depois da aprovação do Luis ⏸.
- **Não faça:** não acrescente campos "por via das dúvidas". Cada campo novo em uma entidade precisa de um uso numa seção do roadmap.
- **Commit:** junto com os passos 1.7.1 e 1.8.x (o repositório só volta a ficar verde quando os três estão aplicados). Mensagem no passo 1.8.3.

## 1.7 Portas

Cada porta é um `typing.Protocol`: qualquer classe com os mesmos métodos satisfaz a porta, sem herdar nada. Isso permite trocar um adapter real por um falso nos testes e trocar de fornecedor de LLM sem tocar no núcleo.

| Porta | Quem chama | Implementação real | Seção |
|---|---|---|---|
| `TrainValidationSource` | casos de uso do loop | Carregador de splits em `data/splits/` | 3 e 4 |
| `BlindTestVault` 🔒 | só o caso de uso de auditoria | Cofre em `data/sealed/`; confere a tag `prereg-v1` no git, recusa reabertura para o mesmo `config_hash`, grava cada acesso | 3 e 16 |
| `Executor` | loop, baselines de ICL, auditoria | Prompt da Executora + adapter de LLM | 10 |
| `Scorer` | loop, auditoria | Métrica determinística por tarefa (+ juíza onde necessário ⏸) | 10 |
| `Learner` | loop | Prompt da Aprendiz + LLM com Tools em sandbox | 11 |
| `Pruner` | loop | Poda determinística e/ou por LLM, com orçamento de tokens | 9 |
| `LearningRepository` | loop | Pasta do run com todas as versões e o ponteiro da estável | 2 e 9 |
| `UsageMeter` | loop (orçamento) | Alimentado pelos adapters de LLM | 2 e 6 |
| `EventSink` | loop, auditoria | Arquivo JSONL do run | 2 |
| `GatePolicy` | loop | `ThresholdGate` hoje; política de D2 depois ⏸ | 12 |

`GatePolicy` fica em `domain/gate.py`, não em `ports.py`: o gate é uma regra pura do domínio, não uma comunicação com o mundo externo. Ele é um `Protocol` apenas para que as políticas possam ser trocadas (e comparadas na ablação).

### Passo 1.7.1 — Definir as portas

- **Objetivo:** todos os contratos que o núcleo precisa estão escritos e tipados.
- **Depende de:** 1.6.1.
- **Faça exatamente:** substitua o conteúdo de `src/auto_refino/domain/ports.py` por:

```python
"""Portas do domínio. Adapters concretos implementam estes contratos."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from auto_refino.domain.budget import Role, Usage
from auto_refino.domain.cases import GoldLabel, LabeledCase, TaskInput
from auto_refino.domain.evaluation import CaseScore, Prediction, TrainFeedback
from auto_refino.domain.events import RunEvent
from auto_refino.domain.gate import GateDecision
from auto_refino.domain.learning import LearningDocument, LearningVersion


class TrainValidationSource(Protocol):
    """Fonte dos dois bancos que entram no loop. Não existe método para o Teste Cego."""

    def train(self) -> Sequence[LabeledCase]: ...

    def validation(self) -> Sequence[LabeledCase]: ...


@dataclass(frozen=True, slots=True)
class AuditTicket:
    """Autorização para abrir o Teste Cego uma única vez por configuração."""

    run_id: str
    config_hash: str
    prereg_tag: str
    reason: str


class BlindTestVault(Protocol):
    """Cofre do Teste Cego. O adapter confere a tag, registra o acesso e recusa reabertura."""

    def open(self, ticket: AuditTicket) -> Sequence[LabeledCase]: ...


class Executor(Protocol):
    """LLM Executora. Recebe só TaskInput: o gabarito não chega ao prompt por construção.

    Zero-shot é esta mesma porta com a versão vazia (v0), não um caminho separado.
    """

    def answer(
        self, learning: LearningVersion, tasks: Sequence[TaskInput]
    ) -> Sequence[Prediction]: ...


class Scorer(Protocol):
    """Validador híbrido: métrica determinística e, só se necessário, LLM juíza (D4)."""

    def score(self, task: TaskInput, gold: GoldLabel, prediction: Prediction) -> CaseScore: ...


class Learner(Protocol):
    """LLM Aprendiz. Recebe feedback do Treino e, da Validação, só a decisão do último gate."""

    def propose(
        self,
        current: LearningVersion,
        feedback: TrainFeedback,
        last_gate: GateDecision | None,
    ) -> LearningDocument: ...


class Pruner(Protocol):
    """Compactação e Poda (GC): devolve um documento dentro do orçamento de tamanho."""

    def prune(self, document: LearningDocument, max_tokens: int) -> LearningDocument: ...


class LearningRepository(Protocol):
    """Guarda todas as versões e aponta a estável."""

    def save(self, version: LearningVersion) -> None: ...

    def get(self, version_id: str) -> LearningVersion: ...

    def stable(self) -> LearningVersion: ...

    def promote(self, version_id: str) -> None: ...


class UsageMeter(Protocol):
    """Lê o gasto acumulado por papel (preenchido pelos adapters de LLM)."""

    def total(self, role: Role | None = None) -> Usage: ...


class EventSink(Protocol):
    """Recebe os eventos do run (seção 6 grava em JSONL)."""

    def emit(self, event: RunEvent) -> None: ...
```

- **Saída:** `src/auto_refino/domain/ports.py`.
- **Pronto quando:** `mypy` sem erros (depois do passo 1.8.2).
- **Por quê, porta a porta:**
  - **`TrainValidationSource` não tem `blind_test()`:** é impossível, por engano, o loop pedir o Teste Cego. O único caminho é o cofre.
  - **`AuditTicket` carrega `prereg_tag` e `config_hash`:** o cofre (seção 3) só abre se a tag existir no git e se essa configuração ainda não tiver sido auditada. O `reason` fica no log de acesso.
  - **`Executor.answer` recebe uma lista de `TaskInput`:** a Executora responde em lote ([01](../01-concepcao.md)); o adapter decide se faz uma chamada por caso ou várias por chamada. A ordem e os ids da resposta têm que bater com a entrada (teste de contrato na seção 2).
  - **`Learner.propose` recebe `last_gate`:** é o único bit que a Validação devolve à Aprendiz ("sua última candidata foi aceita/rejeitada"), como no diagrama de [01](../01-concepcao.md) (`Rollback → Feedback`). Esse bit também é uma consulta ao gate, e por isso o número de consultas é registrado em cada `GateDecided` (risco de overfitting adaptativo, [07 §1](../07-protocolo-experimental.md)).
  - **`Learner.propose` devolve um `LearningDocument`, não uma versão:** quem cria a versão (e o hash) é o caso de uso, depois da Poda. A Aprendiz não controla ids nem o ponteiro da estável.
  - **`Pruner.prune(document, max_tokens)`:** o orçamento $B$ de [06 §3](../06-perguntas-e-hipoteses.md) é explícito na chamada.
  - **`LearningRepository.stable()` nunca devolve `None`:** o run sempre começa com a versão vazia (zero-shot) promovida.
- **Não faça:** não coloque nas portas tipos de bibliotecas externas (por exemplo, um `DataFrame` ou uma resposta do SDK). Uma porta só fala tipos do domínio.
- **Commit:** junto com o passo 1.8.3.

## 1.8 Fluxo de uma iteração e esqueleto com fakes

O diagrama abaixo é o **contrato** de uma iteração. A orquestração completa (critérios de parada, $k$ candidatas, gap gate, janela deslizante) é a seção 13; aqui só provamos que as peças se encaixam.

```mermaid
sequenceDiagram
    autonumber
    participant UC as Caso de uso (application)
    participant Repo as LearningRepository
    participant Src as TrainValidationSource
    participant Ex as Executor
    participant Sc as Scorer
    participant L as Learner
    participant P as Pruner
    participant G as GatePolicy
    participant Ev as EventSink

    UC->>Repo: stable()
    Repo-->>UC: versão estável (v0 = zero-shot no início)
    UC->>Src: train()
    UC->>UC: sorteia minibatch com random.Random(seed)
    UC->>Ex: answer(estável, TaskInputs do minibatch)
    UC->>Sc: score(task, gold, prediction) para cada caso
    UC->>UC: TrainFeedback.from_cases (recusa caso fora do Treino)
    UC->>L: propose(estável, TrainFeedback, última decisão do gate)
    L-->>UC: LearningDocument
    UC->>P: prune(documento, max_tokens)
    UC->>UC: versioner: hash do conteúdo → candidata
    UC->>Repo: save(candidata)
    UC->>Ev: CandidateProposed
    UC->>Src: validation()
    UC->>Ex: answer(candidata e estável, TaskInputs da Validação)
    UC->>Sc: score(...)
    UC->>G: decide(ValidationEvaluation candidata, ValidationEvaluation estável)
    G-->>UC: GateVerdict
    UC->>Ev: GateDecided (com o índice da consulta ao gate)
    alt COMMIT
        UC->>Repo: promote(candidata)
    else ROLLBACK
        UC->>UC: estável continua
    end
```

### Passo 1.8.1 — Escrever o esqueleto de uma iteração

- **Objetivo:** um caso de uso mínimo que usa só portas.
- **Depende de:** 1.7.1.
- **Faça exatamente:** crie `src/auto_refino/application/iteration.py`:

```python
"""Esqueleto de UMA iteração do loop, só para provar que as portas se encaixam.

A orquestração completa (critérios de parada, k candidatas, gap gate) é a seção 12.
"""

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from auto_refino.domain.cases import LabeledCase
from auto_refino.domain.evaluation import (
    CaseScore,
    Prediction,
    TrainFeedback,
    ValidationEvaluation,
)
from auto_refino.domain.events import CandidateProposed, GateDecided
from auto_refino.domain.gate import GateDecision, GatePolicy
from auto_refino.domain.learning import LearningDocument, LearningVersion
from auto_refino.domain.ports import (
    EventSink,
    Executor,
    Learner,
    LearningRepository,
    Pruner,
    Scorer,
    TrainValidationSource,
)


@dataclass(frozen=True, slots=True)
class IterationPorts:
    source: TrainValidationSource
    executor: Executor
    scorer: Scorer
    learner: Learner
    pruner: Pruner
    repository: LearningRepository
    gate: GatePolicy
    events: EventSink
    versioner: Callable[[LearningDocument, str | None], LearningVersion]


@dataclass(frozen=True, slots=True)
class IterationSettings:
    iteration: int
    minibatch_size: int
    max_learning_tokens: int
    gate_query_index: int


def _predict_and_score(
    ports: IterationPorts, version: LearningVersion, cases: Sequence[LabeledCase]
) -> tuple[Sequence[Prediction], list[CaseScore]]:
    predictions = ports.executor.answer(version, [case.task for case in cases])
    scores = [
        ports.scorer.score(case.task, case.gold, prediction)
        for case, prediction in zip(cases, predictions, strict=True)
    ]
    return predictions, scores


def _validate(ports: IterationPorts, version: LearningVersion) -> ValidationEvaluation:
    _, scores = _predict_and_score(ports, version, ports.source.validation())
    return ValidationEvaluation(version_id=version.version_id, scores=tuple(scores))


def start_from_zero_shot(ports: IterationPorts) -> LearningVersion:
    """Cria a versão vazia (v0) e a promove: o zero-shot é a primeira versão estável."""
    empty = ports.versioner(LearningDocument(rules=()), None)
    ports.repository.save(empty)
    ports.repository.promote(empty.version_id)
    return empty


def run_iteration(
    ports: IterationPorts,
    settings: IterationSettings,
    rng: random.Random,
    last_gate: GateDecision | None,
) -> GateDecision:
    stable = ports.repository.stable()
    stable_id = stable.version_id
    minibatch = rng.sample(list(ports.source.train()), settings.minibatch_size)
    predictions, scores = _predict_and_score(ports, stable, minibatch)
    feedback = TrainFeedback.from_cases(stable_id, minibatch, predictions, scores)

    proposal = ports.learner.propose(stable, feedback, last_gate)
    pruned = ports.pruner.prune(proposal, settings.max_learning_tokens)
    candidate = ports.versioner(pruned, stable_id)
    ports.repository.save(candidate)
    ports.events.emit(CandidateProposed(settings.iteration, candidate.version_id, stable_id))

    verdict = ports.gate.decide(_validate(ports, candidate), _validate(ports, stable))
    ports.events.emit(
        GateDecided(
            settings.iteration, candidate.version_id, stable_id, settings.gate_query_index, verdict
        )
    )
    if verdict.decision is GateDecision.COMMIT:
        ports.repository.promote(candidate.version_id)
    return verdict.decision
```

- **Saída:** `src/auto_refino/application/iteration.py`.
- **Por quê:**
  - **`start_from_zero_shot`:** o zero-shot é a versão `v0` (documento sem regras), promovida antes da primeira iteração. Assim a primeira candidata precisa superar o zero-shot na Validação para virar estável, e o zero-shot de H1 é exatamente a mesma Executora com o mesmo prompt, só sem regras.
  - **`rng: random.Random` como parâmetro:** o sorteio do minibatch depende só da seed recebida. O caso de uso nunca usa o `random` global.
  - **`versioner` injetado:** a forma canônica do texto (e portanto o hash) é definida na seção 9; até lá os testes usam um versionador simples.
  - **A estável é reavaliada na Validação a cada iteração:** é ineficiente, mas correto. A seção 2 coloca um cache por `version_id`, que torna a reavaliação gratuita.
  - **Feedback sobre a estável:** ver o ponto P1 em §1.13. As portas suportam as duas variantes.
- **Não faça:** não chame `print` nem `logging` aqui; tudo o que precisa ser registrado vira um evento no `EventSink`.
- **Commit:** junto com o passo 1.8.3.

### Passo 1.8.2 — Escrever os adapters falsos

- **Objetivo:** implementações determinísticas e sem rede de todas as portas, para testar o núcleo.
- **Depende de:** 1.7.1.
- **Faça exatamente:** crie `tests/fakes/ports.py`:

```python
"""Implementações falsas de todas as portas do domínio."""

from collections.abc import Sequence
from dataclasses import dataclass, field

from auto_refino.domain.budget import Role, Usage
from auto_refino.domain.cases import GoldLabel, LabeledCase, Split, TaskInput
from auto_refino.domain.evaluation import CaseScore, Prediction, TrainFeedback
from auto_refino.domain.events import RunEvent
from auto_refino.domain.gate import GateDecision
from auto_refino.domain.learning import (
    LearningDocument,
    LearningVersion,
    Rule,
    Section,
    content_hash,
)


def make_case(case_id: str, text: str, expected: str, split: Split) -> LabeledCase:
    return LabeledCase(TaskInput(case_id, text), GoldLabel(case_id, expected), split)


@dataclass
class FakeSource:
    train_cases: list[LabeledCase]
    validation_cases: list[LabeledCase]

    def train(self) -> Sequence[LabeledCase]:
        return self.train_cases

    def validation(self) -> Sequence[LabeledCase]:
        return self.validation_cases


class RuleFollowingExecutor:
    """Responde 'yes' se alguma regra do LEARNING.md aparece no texto; senão 'no'."""

    def answer(self, learning: LearningVersion, tasks: Sequence[TaskInput]) -> Sequence[Prediction]:
        keywords = [rule.text for rule in learning.document.rules]
        return [
            Prediction(
                task.case_id,
                "yes" if any(k in task.text for k in keywords) else "no",
                learning.version_id,
            )
            for task in tasks
        ]


class ExactMatchScorer:
    def score(self, task: TaskInput, gold: GoldLabel, prediction: Prediction) -> CaseScore:
        return CaseScore(task.case_id, 1.0 if prediction.answer == gold.expected else 0.0)


@dataclass
class ScriptedLearner:
    """Devolve, em ordem, os documentos roteirizados e guarda o que recebeu."""

    script: list[LearningDocument]
    received: list[TrainFeedback] = field(default_factory=list)

    def propose(
        self,
        current: LearningVersion,
        feedback: TrainFeedback,
        last_gate: GateDecision | None,
    ) -> LearningDocument:
        self.received.append(feedback)
        return self.script.pop(0)


class IdentityPruner:
    def prune(self, document: LearningDocument, max_tokens: int) -> LearningDocument:
        return document


@dataclass
class InMemoryLearningRepository:
    versions: dict[str, LearningVersion] = field(default_factory=dict)
    stable_id: str | None = None

    def save(self, version: LearningVersion) -> None:
        self.versions[version.version_id] = version

    def get(self, version_id: str) -> LearningVersion:
        return self.versions[version_id]

    def stable(self) -> LearningVersion:
        if self.stable_id is None:
            raise LookupError("repositório sem versão estável; rode start_from_zero_shot")
        return self.versions[self.stable_id]

    def promote(self, version_id: str) -> None:
        if version_id not in self.versions:
            raise KeyError(version_id)
        self.stable_id = version_id


@dataclass
class ListEventSink:
    events: list[RunEvent] = field(default_factory=list)

    def emit(self, event: RunEvent) -> None:
        self.events.append(event)


@dataclass
class ZeroUsageMeter:
    def total(self, role: Role | None = None) -> Usage:
        return Usage()


def naive_versioner(document: LearningDocument, parent_id: str | None) -> LearningVersion:
    canonical = "\n".join(f"{r.rule_id}|{r.section}|{r.text}" for r in document.rules)
    return LearningVersion(content_hash(canonical), document, parent_id)


def one_rule(text: str) -> LearningDocument:
    return LearningDocument((Rule("R-0001", Section.DECISION_HEURISTICS, text),))
```

- **Saída:** `tests/fakes/ports.py`.
- **Por quê:** os fakes vivem em `tests/` e nunca são importados por `src/`. A Executora falsa "segue regras" de verdade (responde `yes` se o texto contém uma palavra de alguma regra), o que permite testar que uma regra útil é promovida e uma inútil é descartada, sem LLM.
- **Commit:** junto com o passo 1.8.3.

### Passo 1.8.3 — Testar a fiação de uma iteração

- **Objetivo:** provar, com fakes, que uma candidata melhor que o zero-shot é promovida, que uma igual é descartada e que a Aprendiz só recebe casos do Treino.
- **Depende de:** 1.8.1 e 1.8.2.
- **Faça exatamente:** crie `tests/unit/application/test_iteration_wiring.py`:

```python
import random

from auto_refino.application.iteration import (
    IterationPorts,
    IterationSettings,
    run_iteration,
    start_from_zero_shot,
)
from auto_refino.domain.cases import Split
from auto_refino.domain.events import GateDecided
from auto_refino.domain.gate import GateDecision, ThresholdGate
from tests.fakes.ports import (
    ExactMatchScorer,
    FakeSource,
    IdentityPruner,
    InMemoryLearningRepository,
    ListEventSink,
    RuleFollowingExecutor,
    ScriptedLearner,
    make_case,
    naive_versioner,
    one_rule,
)


def _ports(learner: ScriptedLearner, sink: ListEventSink) -> IterationPorts:
    train = [make_case(f"t{i}", "refund please", "yes", Split.TRAIN) for i in range(4)]
    validation = [make_case(f"v{i}", "refund now", "yes", Split.VALIDATION) for i in range(3)]
    return IterationPorts(
        source=FakeSource(train, validation),
        executor=RuleFollowingExecutor(),
        scorer=ExactMatchScorer(),
        learner=learner,
        pruner=IdentityPruner(),
        repository=InMemoryLearningRepository(),
        gate=ThresholdGate(),
        events=sink,
        versioner=naive_versioner,
    )


def test_candidata_que_supera_o_zero_shot_vira_estavel() -> None:
    learner = ScriptedLearner([one_rule("refund")])
    sink = ListEventSink()
    ports = _ports(learner, sink)
    settings = IterationSettings(
        iteration=1, minibatch_size=2, max_learning_tokens=500, gate_query_index=1
    )

    zero_shot = start_from_zero_shot(ports)

    decision = run_iteration(ports, settings, random.Random(0), last_gate=None)

    assert decision is GateDecision.COMMIT
    assert ports.repository.stable().parent_id == zero_shot.version_id
    assert all(item.task.case_id.startswith("t") for item in learner.received[0].items)
    assert isinstance(sink.events[-1], GateDecided)


def test_candidata_que_nao_supera_o_zero_shot_e_descartada() -> None:
    learner = ScriptedLearner([one_rule("palavra-que-nao-aparece")])
    sink = ListEventSink()
    ports = _ports(learner, sink)
    settings = IterationSettings(
        iteration=1, minibatch_size=2, max_learning_tokens=500, gate_query_index=1
    )
    zero_shot = start_from_zero_shot(ports)

    decision = run_iteration(ports, settings, random.Random(0), last_gate=None)

    assert decision is GateDecision.ROLLBACK
    assert ports.repository.stable() == zero_shot
```

- **Saída:** `tests/unit/application/test_iteration_wiring.py`.
- **Pronto quando:** todos os comandos abaixo passam:
  - `ruff check .` → `All checks passed!`
  - `ruff format --check .` → sem arquivos a reformatar
  - `mypy` → `Success: no issues found in 23 source files`
  - `pytest --cov=auto_refino.domain --cov-report=term-missing --cov-fail-under=90` → `16 passed` e `Required test coverage of 90% reached`
- **Commit (passos 1.6.1 a 1.8.3 juntos):** `Torna D1 e a trava do Teste Cego estruturais no modelo de domínio`

## 1.9 Registros de decisão (ADR)

### Passo 1.9.1 — Criar o modelo de ADR e os três primeiros registros

- **Objetivo:** cada decisão de arquitetura tem um registro curto com contexto, alternativas e consequências, para o Luis aprovar e para o artigo citar.
- **Depende de:** 1.8.3.
- **Faça exatamente:**
  1. Crie `docs/adr/0000-modelo.md`:

```markdown
# ADR-NNNN — Título curto

- **Status:** proposta | aprovada pelo Luis em AAAA-MM-DD | substituída por ADR-XXXX
- **Data:**
- **Seção do roadmap:**

## Contexto
O problema e as restrições (científicas e de engenharia).

## Decisão
O que foi decidido, em uma ou duas frases.

## Alternativas consideradas
Cada alternativa e por que não foi escolhida.

## Consequências
O que fica mais fácil, o que fica mais difícil, e como verificar que a decisão está sendo cumprida.
```

  2. Crie `docs/adr/0001-arquitetura-hexagonal-e-dominio-puro.md` seguindo o modelo, com: **Contexto** = reprodutibilidade e troca de fornecedores de LLM; **Decisão** = camadas do §1.5, domínio só com stdlib e sem I/O; **Alternativas** = (a) sem camadas, mais rápido de começar mas sem garantia de reprodutibilidade; (b) `import-linter`, descartado porque não expressa lista de permissões; **Consequências** = estatística do gate em Python puro no domínio ou num adapter; análise do artigo fora de `src/`; verificação em `tests/architecture/test_layers.py`.
  3. Crie `docs/adr/0002-d1-imposta-por-tipos.md`: **Contexto** = D1 aprovada em 2026-12-16; **Decisão** = dois tipos separados (`TrainFeedback`, `ValidationEvaluation`), a Aprendiz recebe só o primeiro e o bit `last_gate`; **Alternativas** = checagem só em tempo de execução, descartada porque o erro apareceria tarde; **Consequências** = `mypy --strict` obrigatório; verificação nos testes `test_feedback_recusa_*` e no teste de fiação.
  4. Crie `docs/adr/0003-cofre-do-teste-cego-e-zero-shot-como-v0.md`: **Contexto** = regra 4 do [CLAUDE.md](../../CLAUDE.md) e o comportamento atual do gate sem estável; **Decisão** = `BlindTestVault` com `AuditTicket`; `v0` vazia como primeira estável; **Alternativas** = flag booleana no carregador (fácil de contornar); comparar com zero-shot só no final (a primeira candidata entraria sem gate); **Consequências** = auditoria só pelo caso de uso da seção 16; verificação em `test_candidata_que_nao_supera_o_zero_shot_e_descartada` e nos testes do cofre (seção 3).
  5. Todos com **Status: proposta**. O Luis aprova ao aprovar o PR; quem fizer o merge troca para "aprovada pelo Luis em <data>".
- **Saída:** 4 arquivos em `docs/adr/`.
- **Pronto quando:** os 4 arquivos existem e cada ADR tem as 4 seções do modelo preenchidas.
- **Commit:** `Registra as decisões de arquitetura da fundação (ADR 0001 a 0003)`

## 1.10 Documentação

### Passo 1.10.1 — Atualizar README e CLAUDE.md

- **Objetivo:** quem chega ao repositório encontra os comandos e as regras novas.
- **Depende de:** 1.9.1.
- **Faça exatamente:**
  1. Em `README.md`, na seção "Estrutura do repositório", substitua a árvore pela versão resumida do §1.4 (só pastas que existem) e acrescente `docs/adr/` e `docs/12-roadmap/` à tabela de documentação.
  2. Em `CLAUDE.md`, na seção "Comandos", substitua o bloco por:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" -c requirements/dev-lock.txt
pre-commit install
ruff check . && ruff format --check . && mypy && pytest
pytest -m llm   # só quando for gastar dinheiro com LLM real
```

  3. Em `CLAUDE.md`, na seção "Arquitetura hexagonal", acrescente: "As regras de importação por camada estão em `tests/architecture/test_layers.py` e no ADR-0001. Exceções exigem um novo ADR."
- **Saída:** `README.md` e `CLAUDE.md` alterados.
- **Pronto quando:** os comandos do item 2, rodados num clone limpo, funcionam na ordem em que aparecem.
- **Commit:** `Atualiza README e CLAUDE.md com comandos e regras da fundação`

### Passo 1.10.2 — Abrir o PR

- **Objetivo:** entregar a seção para revisão do Luis.
- **Depende de:** 1.10.1.
- **Faça exatamente:**
  1. `git push -u origin secao-01-fundacao`
  2. Abra o PR para a `main` com o título `Seção 1: fundação e arquitetura` e, na descrição, a lista do §1.0 com o estado de cada item e a saída do `pytest`.
- **Pronto quando:** o CI do PR está verde.
- **Commit:** nenhum.

## 1.11 Testes obrigatórios desta seção

| Arquivo | Teste | O que prova |
|---|---|---|
| `tests/architecture/test_layers.py` | `test_core_layers_import_only_pure_stdlib_and_inner_layers[domain]` | Domínio só usa stdlib pura |
| idem | `…[application]` | Casos de uso só usam stdlib pura e o domínio |
| idem | `test_adapters_do_not_import_application_or_entrypoints` | Adapters não dependem de casos de uso |
| `tests/unit/domain/test_invariants.py` | `test_caso_com_ids_divergentes_e_recusado` | Entrada e gabarito de um caso pertencem ao mesmo id |
| idem | `test_feedback_recusa_caso_de_validacao` | D1 |
| idem | `test_feedback_recusa_teste_cego_e_reserva` (2 casos) | Teste Cego e reserva fora do loop |
| idem | `test_score_fora_de_0_1_e_recusado` (2 casos) | Scores comparáveis |
| idem | `test_media_de_avaliacao_vazia_levanta_erro` | Sem falha silenciosa |
| idem | `test_gate_promove_so_acima_da_margem` | Regra atual do gate preservada |
| idem | `test_gate_empate_e_rollback` | Empate não promove |
| idem | `test_hash_de_conteudo_e_deterministico` | Rastreabilidade de versões |
| idem | `test_orcamento_estourado_por_qualquer_dimensao` | Contabilidade de orçamento |
| `tests/unit/application/test_iteration_wiring.py` | `test_candidata_que_supera_o_zero_shot_vira_estavel` | Fiação ponta a ponta; Aprendiz só recebe Treino |
| idem | `test_candidata_que_nao_supera_o_zero_shot_e_descartada` | Zero-shot é a barra mínima |

Total: 16 testes.

## 1.12 Critério de pronto da seção

A seção 1 está pronta quando **todos** os itens abaixo são verdadeiros:

- [ ] Num clone limpo, os comandos do passo 1.10.1 (item 2) rodam sem erro, na ordem.
- [ ] `pytest` → `16 passed`; cobertura do domínio ≥ 90%.
- [ ] `mypy` estrito sem erros em `src` e `tests`.
- [ ] O teste negativo do passo 1.5.1 (`import os` no domínio) faz o teste de camadas falhar.
- [ ] O teste negativo do passo 1.3.5 (arquivo em `data/`) faz o commit falhar.
- [ ] CI verde no PR.
- [ ] ADRs 0001 a 0003 escritos com status "proposta".
- [ ] 👤 Luis revisou e aprovou o PR.

## 1.13 Pontos para revisão do Luis

Nenhum destes bloqueia a seção 1; cada um tem uma recomendação, que é o que está escrito acima até você decidir.

- **P1. Sobre qual versão a Aprendiz recebe o feedback.** O diagrama de [01](../01-concepcao.md) roda a **candidata** no minibatch do Treino e manda os erros dela à Aprendiz (inclusive depois de um Rollback). O esqueleto acima roda a **estável** e manda à Aprendiz só o bit "a última candidata foi rejeitada", que é o padrão do ProTeGi e do GEPA. **Recomendo** a variante da estável: depois de um Rollback a Aprendiz parte da versão que está valendo, com erros dessa versão, e não de uma versão descartada. Como o diagrama da concepção só muda com sua aprovação ([CLAUDE.md](../../CLAUDE.md), regra 9), a decisão fica para a seção 13; as portas aceitam as duas.
- **P2. O que a Validação devolve à Aprendiz.** A tabela de D1 em [07 §1](../07-protocolo-experimental.md) fala em "no máximo, agregados por classe", mas também diz que só o gate vê a Validação. **Recomendo** a leitura estrita: a Aprendiz recebe só a decisão Commit/Rollback. Agregados por classe dariam mais sinal, mas cada informação a mais aumenta o overfitting adaptativo da Validação.
- **P3. Ferramenta de travamento de versões.** Mantive `pip` + arquivo de restrições, que preserva os comandos que já estão no [CLAUDE.md](../../CLAUDE.md). A alternativa é o `uv`, mais rápido e com lockfile nativo, mas que muda os comandos de todo mundo. **Recomendo** ficar com `pip` até haver um motivo concreto.
- **P4. Domínio só com a biblioteca padrão.** Consequência: o teste estatístico do gate (D2, seção 12) será escrito em Python puro (bootstrap pareado e McNemar exato cabem em poucas linhas com `random.Random` e `math.comb`) ou ficará num adapter. **Recomendo** Python puro no domínio, com testes comparando os resultados aos do `scipy` num teste separado.
- **P5. Zero-shot como `v0`.** Muda o comportamento atual (a primeira candidata deixa de ser promovida sem comparação). **Recomendo** aprovar: sem isso, o loop pode promover uma primeira versão pior que não usar `LEARNING.md` nenhum.

## 1.14 Teste de mesa (o que foi verificado antes de escrever)

Em 2026-12-16, num clone descartável da `main` (commit `1e66264`), com Python 3.12.3:

| Verificação | Resultado |
|---|---|
| `pip install -e ".[dev]"` com o `pyproject.toml` do passo 1.3.3 | instalou `ruff 0.17.7`, `mypy 2.5.0`, `pytest 9.2.0`, `pytest-cov 7.1.0`, `pre-commit 4.7.0` |
| `ruff check`, `ruff format --check`, `mypy` e `pytest` sobre o código **atual** | tudo verde (`4 passed`), ou seja, o passo 1.3.3 não quebra nada |
| Teste de camadas sobre o código atual | `3 passed`; com `import os` no domínio, `1 failed` |
| Código completo dos passos 1.5 a 1.8 | `ruff` e `mypy --strict` sem erros em 23 arquivos; `16 passed`; cobertura do domínio 99% |
| `pre-commit run` e commit de `data/b.csv` com `git add -f` | ganchos verdes; commit do dado **bloqueado** com a mensagem esperada |
| CI do passo 1.3.6 | **não executado** (só roda no GitHub); versões das actions conferidas na documentação oficial do `actions/setup-python` |
