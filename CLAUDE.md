# CLAUDE.md — Contexto para agentes

## Sobre o projeto

Repositório do artigo científico **"Auto Refino de Instruções para LLMs"** (autor: Luis). Tese: substituir Fine-Tuning/RAG, quando usados só para capturar padrões de um dataset, por um loop auto-supervisionado que refina um `LEARNING.md` versionado.

Leia antes de trabalhar:
- `docs/01-concepcao.md` — problema, proposta, diagrama de execução.
- `docs/02-pontos-fortes-e-riscos.md` — riscos e mitigações já decididos.
- `docs/03-posicionamento-cientifico.md` — related work, diferenciais, baselines, ablação, métricas.
- `docs/04-extensao-drift.md` — monitor de drift, janela deslizante, tipos de drift.
- `docs/05-roadmap.md` — próximos passos.

## Invariantes do desenho (não quebrar)

- **Três bancos:** Treino, Validação, Teste Cego. O Teste Cego **nunca** entra no loop de refino nem vaza para o feedback da LLM Aprendiz.
- **Commit/Rollback por score global** no lote de validação, nunca por caso isolado.
- **Validador híbrido:** métricas determinísticas em Python sempre que possível; LLM juíza só onde código não resolve, e de **modelo distinto** da Executora.
- **Poda (GC)** antes de salvar a candidata; `LEARNING.md` com seções fixas: Padrões Estatísticos, Heurísticas de Decisão, Anti-padrões.
- Sob concept drift, a validação usa **janela deslizante**.

## Idioma

Documentação, comentários e mensagens de commit em **português (PT-BR)**. Identificadores de código em inglês.

## Convenções de código (Python)

- **PEP 8 e Zen of Python:** código legível, explícito e idiomático.
- **Sem arrow code:** cláusulas de guarda / early returns em vez de `if/else` aninhados.
- **Type hints modernos** em todas as assinaturas (`list[str]`, `str | None`, `Self`), Python ≥ 3.12.
- **SOLID:** funções pequenas, responsabilidade única.
- **Arquitetura hexagonal:**
  - `src/auto_refino/domain/` — entidades e regras de negócio. **Nunca** importa frameworks web, ORMs, SDKs de LLM ou APIs externas.
  - Portas como `typing.Protocol` (ou `ABC`) em `domain/ports.py` para toda comunicação externa (LLMs, tools, armazenamento, datasets).
  - `src/auto_refino/application/` — casos de uso que orquestram o loop via portas.
  - `src/auto_refino/adapters/` — implementações concretas das portas.
- **Bibliotecas de terceiros:** seguir a documentação oficial mais recente; não inventar parâmetros nem usar APIs depreciadas.
- **Diagnóstico sem chute:** inspecionar dados reais (tipos, payloads, stack traces) antes de mudar lógica.
- **Limpeza pós-verde:** remover prints e variáveis de debug antes de entregar.

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
