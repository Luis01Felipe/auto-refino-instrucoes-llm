# 03 — Posicionamento Científico

Para não ser barrado por "falta de novidade", o artigo precisa se posicionar claramente frente à literatura recente.

## Trabalhos relacionados

- **Otimização Automática de Prompts (APO) e gradientes textuais:** OPRO, ProTeGi, TextGrad, DSPy/MIPRO. Uma LLM avalia falhas num dataset e reescreve o prompt.
- **Aprendizado contínuo sem Fine-Tuning (memória agêntica):** Memento ("Fine-tuning LLM Agents without Fine-tuning LLMs"), EvolveMem, StructMem. Evoluem o sistema via memória externa estruturada.
- **Reflexão verbal:** Reflexion.
- **Preservação de capacidades em agentes auto-evolutivos:** "Do Self-Evolving Agents Forget?" (UIUC). Agentes que reescrevem instruções/memória tendem a esquecer tarefas antigas sem travas de retenção.

> TODO: levantar referências completas (autores, ano, venue, arXiv id) antes de escrever a seção. As referências acima vieram da fase de concepção e precisam ser conferidas.

## Diferenciais (contribuições)

1. **Extração de regras guiada por ferramentas (*Tool-Augmented Rule Extraction*).** A maioria dos trabalhos de APO só olha para pares (entrada → erro). Aqui a Aprendiz usa Análise de Dados, Predição e Execução de Código para descobrir padrões estatísticos e traduzi-los em heurísticas legíveis. Forte para dados estruturados/tabulares e domínios analíticos.
2. **Anti-regressão com Poda (GC) + Rollback.** Compactação estruturada (limita tokens) + controle de versão por métrica global (impede queda em casos antigos).
3. **Custo-benefício e auditabilidade.** Engenharia de contexto interpretável comparada frente a frente com Fine-Tuning (LoRA) e RAG.
4. **Adaptação a drift sem retreino** (ver [04 — Drift](04-extensao-drift.md)). Ângulo potencialmente mais forte para o paper.

### Título/tema candidato

> *Adaptação Contínua a Concept Drift em Sistemas Baseados em LLM sem Retreinamento de Pesos (via Memória Simbólica Versionada e Ferramentas Analíticas)*

## Metodologia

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
