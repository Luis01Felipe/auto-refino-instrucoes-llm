# 08 — Plano de Execução

Sequência do projeto: **Conceito → Teste → Validação → Comparação → Bateria de testes → Artigo → (futuro) Lib, skill e sistema em produção**. Visão e escopo em [10](10-visao-e-escopo.md). Cada fase tem entregáveis e um **gate de saída**; não se avança sem cumprir o gate. Gates marcados com 👤 exigem aprovação do Luis.

## F0 — Fundamentos científicos (concluída neste PR)
- Perguntas de pesquisa, formalização e hipóteses ([06](06-perguntas-e-hipoteses.md)).
- Protocolo experimental ([07](07-protocolo-experimental.md)) e referências verificadas ([09](09-referencias.md)).
- Instruções de operação dos agentes ([CLAUDE.md](../CLAUDE.md)).
- **Gate 👤:** Luis aprova as decisões D1–D4 e a lista de hipóteses. (D1 aprovada em 2026-12-16.)

## F1 — Dados, modelos e orçamento
- Confirmar licenças pendentes e preencher um data card por dataset ([templates/data-card.md](templates/data-card.md)).
- Rodar sondas de contaminação (§2.4 do protocolo) para cada par dataset × executora.
- Implementar o gerador sintético T1 (regras conhecidas, renderização tabular e em texto, injeção de drift).
- Gerar splits fixos, salvar hashes, selar Teste Cego e reserva.
- Escolher o segundo modelo open-weight; registrar IDs exatos dos modelos de API.
- Estimar custo total da bateria (tokens × preço; GPU-hora do LoRA) e definir teto de orçamento.
- **Gate 👤:** data cards e orçamento aprovados.

## F2 — Núcleo do sistema (engenharia)
- Domínio: loop de refino, gate estatístico (D2), poda com orçamento $B$, região de confiança textual (máx. de regras editadas por iteração), população de $k$ candidatas.
- Portas e adapters: provedores de LLM (Anthropic, Google, servidor local compatível com OpenAI para open-weight), juíza, tools em sandbox (pandas, scikit-learn, estatística, clusterização), repositório versionado do `LEARNING.md`, dataset loaders com trava do Teste Cego.
- Infra de experimento: configuração versionada, logger JSONL + cache de chamadas, contabilidade de tokens/USD.
- Testes unitários com adapters falsos; teste ponta a ponta no T1 com um modelo pequeno.
- **Gate:** `pytest` verde; um run completo no T1 reproduzível a partir do cache.

## F3 — Piloto (prova de conceito)
- T1 + um dataset real, um modelo, orçamento pequeno, somente Treino/Validação.
- Calibrar hiperparâmetros do loop (iterações, tamanho de minibatch, $B$, $k$, margem do gate) **apenas na validação**.
- Medir variância entre execuções para a análise de poder.
- Calibrar a juíza contra rótulo humano onde ela for necessária (D4).
- **Gate 👤:** há sinal (Proposta > zero-shot na validação) e o desenho está estável. Congelar o pré-registro e criar a tag `prereg-v1`.

## F4 — Baselines
- ML clássico com busca de hiperparâmetros de orçamento fixo; LLM zero/few/many-shot; RAG (casos e documentos); GEPA, MIPROv2, ACE, TextGrad; LoRA/QLoRA no(s) open-weight; GRPO opcional.
- Sanidade: onde existe número publicado (ex.: Banking77, RuleArena), reproduzir na margem esperada antes de confiar no baseline.
- **Gate:** baselines reproduzem a literatura ou a diferença está explicada.

## F5 — Bateria principal (confirmatória)
- Matriz completa: tarefas × métodos × executoras × ≥ 5 seeds, com orçamento igual.
- Auditoria única no Teste Cego por configuração pré-registrada.
- Análise estatística conforme o pré-registro (H1–H4), sem mudar métricas ou limiares.
- **Gate:** relatório de resultados com IC, testes e desvios do pré-registro listados.

## F6 — Estudos secundários e ablações
- Ablações: sem tools, sem rollback, sem poda, $k$ = 1 vs. $k$ > 1, sem região de confiança.
- Transferência entre modelos (H6), curva de aprendizado vs. ML (H8), fidelidade das regras (H10).
- Drift: súbito e recorrente no T1 e em um dataset real com drift simulado (H9).
- Usuários simulados com feedback ruidoso, atrasado e adversarial (H11; ver [11](11-sistema-em-producao.md)).
- **Gate:** todas as análises exploratórias rotuladas como tal.

## F7 — Artigo e publicação
- Escrita em inglês (LaTeX), com seção de limitações e desvios do pré-registro.
- Seção de arquitetura proposta para produção com aprendizado contínuo ([11](11-sistema-em-producao.md)), rotulada como proposta.
- Release: código com tag de versão, splits/logs/artefatos/resultados no Hugging Face (repositório de dataset), página do paper no Hugging Face após o arXiv.
- Revisão interna: cada número do texto precisa apontar para um run e uma linha do log.
- Escolha de venue com prazos conferidos na data (BRACIS, ENIAC, workshops de NeurIPS/ICLR/ICML/ACL).
- **Gate 👤:** Luis aprova a submissão ao arXiv.

## F8 — Futuro: biblioteca e skill
- Extrair o núcleo como pacote `auto_refino` com API estável, ou integrar como otimizador em um framework existente (o DSPy já hospeda GEPA e MIPROv2, então a integração é um caminho natural).
- Skill de aprendizagem para agentes (Claude): o `LEARNING.md` como memória que o agente lê, aplica e melhora a cada sessão, com o mesmo gate.
- Só começa depois de F7; o código de pesquisa não deve ser otimizado para virar lib antes de os resultados existirem.

## F9 — Futuro: sistema em produção com usuários reais
- Implementar os níveis P1–P4 de [11](11-sistema-em-producao.md) num caso real, com pré-registro próprio e revisão de privacidade (LGPD). Candidato a um segundo artigo.

## Riscos de cronograma

| Risco | Plano B |
|---|---|
| Custo da bateria acima do teto | Reduzir para 3 tarefas e 2 executoras na confirmatória; mover o resto para exploratória |
| LoRA inviável por falta de GPU | Usar GPU de nuvem sob demanda (custo entra na comparação) ou reduzir para um open-weight |
| Baseline oficial sem código ou quebrado | Reimplementar e marcar como "reimplementação" no artigo |
| Resultado negativo em H3/H4 | Publicar como estudo comparativo honesto; os resultados negativos têm valor |
