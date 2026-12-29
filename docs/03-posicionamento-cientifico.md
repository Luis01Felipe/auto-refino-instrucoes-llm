# 03 — Posicionamento Científico

Para não ser barrado por "falta de novidade", o artigo precisa se posicionar claramente frente à literatura recente.

## Trabalhos relacionados

Referências conferidas, com IDs e venues, em [09 — Referências](09-referencias.md).

- **Otimização automática de prompts (APO) e gradientes textuais:** OPRO, ProTeGi, TextGrad, DSPy/MIPROv2 e **GEPA** (ICLR 2026, que já compara evolução reflexiva de prompt com GRPO nos pesos).
- **Engenharia de contexto que evolui:** **ACE** (*Agentic Context Engineering*, ICLR 2026) e **Dynamic Cheatsheet**. São os vizinhos mais próximos: um "playbook" textual atualizado incrementalmente a partir de feedback de execução.
- **"RL via contexto":** **Training-Free GRPO** (vantagem semântica relativa por grupo, conhecimento experiencial como *token prior*) e **Reflexion** (*verbal reinforcement learning*).
- **Aprendizado por experiência e memória agêntica:** ExpeL, Memento, EVOLVEMEM, StructMem.
- **Preservação de capacidades:** *Do Self-Evolving Agents Forget?* (UIUC). Agentes que reescrevem instruções/memória tendem a esquecer tarefas antigas sem travas de retenção.

### Lacuna honesta frente ao estado da arte

ACE, Dynamic Cheatsheet e Training-Free GRPO já mostram que "aprender no contexto, sem mexer nos pesos" funciona. Portanto **a ideia geral não é nova** e o artigo não pode se apresentar assim. A novidade precisa vir do que esses trabalhos não fazem ou não medem:

1. Extração de regras **guiada por tools analíticas** (estatística, ML, código) em dados tabulares **e** desestruturados; os trabalhos acima são centrados em agentes e raciocínio.
2. **Gate estatístico de Commit/Rollback** com separação rígida feedback/validação/teste (D1–D2 em [07](07-protocolo-experimental.md)).
   **Ressalva (atualizada em 2026-12-29):** nem o gate estatístico nem a validação antes de gravar são inéditos.
   - Shang et al. (arXiv:2608.05810) testam cada skill em tarefas separadas antes de aceitá-la e mostram que o acúmulo sem filtro acaba piorando o agente. Não relatam teste estatístico formal no aceite.
   - O *Hermes Agent Self-Evolution* (Nous Research) exige ganho positivo e p < 0,05 em permutação pareada, com veto opcional por categoria protegida. Em um experimento separado, com reparo de código, também usa um conjunto selado de confirmação, aberto uma única vez. *Correção: a versão anterior desta ressalva dizia que não havíamos encontrado teste selado ali.*
   - Não encontramos, nesses dois, uma regra de aceite própria para compactações (não-inferioridade, proposta em D2). É busca nossa, não prova de ausência.

   A contribuição do gate precisa ser formulada como **medir quando ele compensa** (poder, qualidade da proposta e tamanho do arquivo, ver [13](13-teoria-autoaprimoramento-hermes.md)), e não como a existência dele.
3. Comparação **frente a frente com ML clássico, LoRA, RAG e APO**, sob orçamento igual, em vários fornecedores e tamanhos de modelo.
4. **Portabilidade** do artefato entre modelos (H6) e **fidelidade** das regras (H10).
5. **Adaptação a drift** sem retreino (H9).

Se, na bateria, ACE ou GEPA empatarem com a Proposta sob o mesmo orçamento, o artigo se reposiciona como estudo empírico comparativo (ver [06 §5](06-perguntas-e-hipoteses.md)).

## Diferenciais (contribuições)

1. **Extração de regras guiada por ferramentas (*Tool-Augmented Rule Extraction*).** A maioria dos trabalhos de APO só olha para pares (entrada → erro). Aqui a Aprendiz usa Análise de Dados, Predição e Execução de Código para descobrir padrões estatísticos e traduzi-los em heurísticas legíveis. Forte para dados estruturados/tabulares e domínios analíticos.
2. **Anti-regressão com Poda (GC) + Rollback.** Compactação estruturada (limita tokens) + controle de versão por métrica global (impede queda em casos antigos).
3. **Custo-benefício e auditabilidade.** Engenharia de contexto interpretável comparada frente a frente com Fine-Tuning (LoRA) e RAG.
4. **Adaptação a drift sem retreino** (ver [04 — Drift](04-extensao-drift.md)). Ângulo potencialmente mais forte para o paper.

### Título/tema candidato

> *Adaptação Contínua a Concept Drift em Sistemas Baseados em LLM sem Retreinamento de Pesos (via Memória Simbólica Versionada e Ferramentas Analíticas)*

## Metodologia

> Versão completa e atualizada em [06 — Hipóteses](06-perguntas-e-hipoteses.md) e [07 — Protocolo](07-protocolo-experimental.md). O resumo abaixo é da fase de concepção.

### Tarefas / datasets
2 ou 3 tarefas em que regras ou padrões nos dados importam: classificação de risco/fraude, triagem médica/jurídica, predição sobre históricos, ou datasets tabulares públicos clássicos convertidos para texto.

### Baselines
1. LLM pura (*zero-shot*, instruções básicas).
2. LLM + RAG simples sobre os casos de treino.
3. Fine-Tuning real (modelo open-weight com LoRA/QLoRA no mesmo banco de treino).
4. **Arquitetura proposta** (`LEARNING.md` refinado).

### Ablação
- Proposta **sem Tools** de análise.
- Proposta **sem Rollback/Poda** (o arquivo explode em tokens ou regride?).
- (Drift) Proposta **sem janela deslizante** na validação.

### Métricas
- Acurácia / F1 no **Banco de Teste Cego**.
- Custo total da fase de "treino" (USD/tokens vs. horas de GPU do Fine-Tuning).
- Custo e latência por chamada em produção.
- Tamanho do `LEARNING.md` (tokens) ao longo das iterações.
- (Drift) Tempo/nº de exemplos até recuperar desempenho após o drift.

## Onde publicar

- **Brasil:** BRACIS, ENIAC (SBC; aceitam PT ou EN).
- **Exterior:** preprint no arXiv com o código no GitHub; workshops de NeurIPS, ICLR, ICML, ACL sobre *Agentic Memory*, *Automated Prompt Optimization* ou *LLM Evaluation*.

> TODO: conferir prazos de submissão atuais de cada venue.
