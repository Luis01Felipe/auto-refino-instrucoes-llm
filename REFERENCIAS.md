# Referências

Este arquivo lista as obras que nos ajudaram ou nos deram ideias. Citar quem veio antes é obrigação nossa: quem tentou caminhos parecidos, quem pesquisou peças que usamos (raciocínio, memória, avaliação, estatística) e quem mostrou onde as ideias falham.

**Como foi feito (2026-12-16).** Busca ampla no arXiv por 16 temas, incluindo trabalhos de 2025 e 2026. Cada entrada foi conferida na página `arxiv.org/abs/<id>` (título, autores, data da primeira versão). Venue só aparece quando consta na própria página do arXiv (campo *Comments* ou *Journal-ref*) ou no DOI; as demais estão como preprint e devem ser confirmadas na F7, ao gerar a versão final do BibTeX. Nada foi incluído sem conferência na fonte.

**BibTeX:** [`referencias.bib`](referencias.bib) (158 entradas, chave `sobrenomeAnoPalavra`, ex.: `huai2026textualrl`). As obras já catalogadas em `docs/09-referencias.md` (PR #1) estão resumidas na última seção e não foram duplicadas aqui.

**Legenda de "como nos ajuda".**
- Hipóteses: H1 eficácia vs zero-shot · H2 não-inferior a GEPA/MIPROv2/ACE · H3 fração do ganho do LoRA (PGR) · H4 vs RAG em normas · H5 efeito das tools · H6 portabilidade entre modelos · H7 anti-regressão (rollback + poda) · H8 curva vs ML clássico · H9 drift · H10 fidelidade das regras.
- Fases: F1 dados/modelos/orçamento · F2 núcleo do sistema · F3 piloto · F4 baselines · F5 bateria confirmatória · F6 ablações · F7 artigo · F8 biblioteca.
- Componentes: Aprendiz, Executora, Validador (Python + juíza), Gate (commit/rollback), Poda/GC, `LEARNING.md`, Tools, Monitor de drift, Teste Cego.
- ⭐ = leitura prioritária.

---

## 1. O que muda no nosso desenho (leia primeiro)

1. **Já existem loops quase iguais ao nosso, e são de 2026.** TextualRL ([2610.18216](https://arxiv.org/abs/2610.18216)) revisa um contexto textual compartilhado e só adota a atualização se a recompensa em validação *held-out* melhorar: é o nosso commit/rollback. Experience-Handoff RL ([2611.16409](https://arxiv.org/abs/2611.16409)) treina um modelo para curar playbooks dentro do harness do ACE. Os dois entram em related work e TextualRL deve ser considerado como baseline adicional de H2.
2. **Overfitting de prompt é real e mensurável.** Lumer et al. ([2610.12601](https://arxiv.org/abs/2610.12601)) mostram que quase metade do prompt vencedor do GEPA era um gabarito memorizado, que o ganho em validação foi inflado por seleção em amostra pequena com juiz ruidoso, e que feedback escalar único levou a transferência *negativa*. Isso reforça D1 (Teste Cego fora do loop) e pede três itens no protocolo: tópicos/casos disjuntos, várias seeds e ablação do verificador.
3. **H3 tem um adversário direto.** Spiegelhalter, Franke e Hutter ([2612.05231](https://arxiv.org/abs/2612.05231)) usam exatamente Qwen3 de 0,6B a 4B e acham que **cerca de 50 exemplos rotulados bastam para o LoRA superar ICL e GEPA** em tarefas estreitas. Nosso modelo obrigatório (Qwen3-4B) está nesse regime. Precisamos replicar o cenário deles ou explicar por que o nosso difere.
4. **H8 deve esperar derrota com muitos dados.** Ding ([2609.20218](https://arxiv.org/abs/2609.20218)): modelo clássico treinado vence a melhor configuração de LLM em ~86% dos casos tabulares; crossover mediano em ~6% do treino. Bate com o que já previmos ("GBDT vence").
5. **Mais regras não é melhor.** Jayaram et al. ([2611.26361](https://arxiv.org/abs/2611.26361)): ~29 diretrizes selecionadas superaram 199; IFScale ([2507.11538](https://arxiv.org/abs/2507.11538)) e Eliav ([2607.19257](https://arxiv.org/abs/2607.19257)) mostram adesão caindo com o número de instruções (resposta perfeita chega a zero com 80 regras). Justifica a Poda/GC e um orçamento explícito de tamanho do `LEARNING.md`; abre a opção de selecionar subconjunto de regras por caso.
6. **Datasets tabulares públicos estão contaminados.** Silvestri et al. ([2510.20351](https://arxiv.org/abs/2510.20351)) encontraram contaminação clara em 4 de 8 datasets populares. Reforça T1 sintético e testes de memorização na F1.
7. **Estatística de amostra pequena exige cuidado.** Não usar IC por CLT com menos de algumas centenas de casos ([2503.01747](https://arxiv.org/abs/2503.01747)); corrigir a taxa de acerto medida pela juíza pela sensibilidade/especificidade ([2511.21140](https://arxiv.org/abs/2511.21140)); PPI e recomendações para N<100 ([2609.35815](https://arxiv.org/abs/2609.35815)).
8. **Auto-correção só funciona com feedback externo confiável** ([2310.01798](https://arxiv.org/abs/2310.01798), [2406.01297](https://arxiv.org/abs/2406.01297), [2305.11738](https://arxiv.org/abs/2305.11738)). É exatamente o papel do Validador e das Tools: é o argumento teórico para não deixar a Aprendiz se autoavaliar.
9. **Explicações de LLM não são prova de causa** ([2305.04388](https://arxiv.org/abs/2305.04388), [2503.08679](https://arxiv.org/abs/2503.08679)). H10 precisa de teste de intervenção (remover/alterar regra), como já planejado, e não de leitura das justificativas.
10. **Há baselines fortes de "LLM que induz regras/árvores"** ([2610.14006](https://arxiv.org/abs/2610.14006), [2509.21465](https://arxiv.org/abs/2509.21465), [2610.10227](https://arxiv.org/abs/2610.10227), [2404.09491](https://arxiv.org/abs/2404.09491)). Entram em H8 como comparação com o mesmo orçamento de regras.

---

## 2. Vizinhos diretos: aprender contexto/playbook sem treinar pesos

- ⭐ **Huai et al. (2026).** *TextualRL: Textual Reinforcement Learning for Context Management.* [arXiv:2610.18216](https://arxiv.org/abs/2610.18216)
  Resumo: RL sem gradiente que melhora um agente revisando o contexto textual compartilhado; agrupa rollouts da mesma tarefa para crítica e usa recompensa em validação *held-out* para aceitar ou não cada atualização. +24,4 pts (GPT-5.5) e +15,3 (Qwen3.8-27B) em seis benchmarks.
  Como nos ajuda: é o trabalho mais parecido com nosso Gate; obriga a explicitar o que temos a mais (tools analíticas, Poda/GC, gate estatístico, Teste Cego, drift). Candidato a baseline em H2. `[H2, F4, Gate, F7]`
- ⭐ **Kim, Jeon, Zhang, Yang (2026).** *Experience-Handoff Reinforcement Learning for Recursive Self-Improvement.* [arXiv:2611.16409](https://arxiv.org/abs/2611.16409)
  Resumo: argumenta que RL por recompensa escalar descarta feedback útil (logs de erro); treina um modelo para agir, refletir e curar playbooks dentro do harness do ACE, pontuando artefatos pelo efeito em rollouts futuros.
  Como nos ajuda: mostra a direção "treinar a Aprendiz" como extensão futura; apoia nosso uso de feedback rico em vez de escalar. `[F8, Aprendiz]`
- **Sundaram, Sancaktar, Isola (2026).** *Do LLM Agents Still Need to Be Told How to Self-Improve?* [arXiv:2611.23219](https://arxiv.org/abs/2611.23219)
  Resumo: agente congelado com tools, orçamento e objetivo genérico constrói o próprio procedimento de aprendizado; os artefatos de texto transferem para outros benchmarks.
  Como nos ajuda: evidência de que artefatos textuais aprendidos transferem; útil para H6 e para discutir quanto do nosso loop precisa ser fixo. `[H6, F7]`
- **Song et al. (2026).** *Hippo: Training-Free Agent Self-Evolution via Hippocampal Replay.* [arXiv:2610.24453](https://arxiv.org/abs/2610.24453)
  Resumo: compara várias tentativas da mesma tarefa, funde experiências sobrepostas e resolve conflitos com condições explícitas de aplicabilidade; guarda menos entradas que a acumulação simples.
  Como nos ajuda: "condição de aplicabilidade" por regra é uma boa prática para o `LEARNING.md` e para a Poda resolver conflitos. `[Poda/GC, LEARNING.md]`
- **Allard et al. (2026).** *Experiential Reflective Learning for Self-Improving LLM Agents.* [arXiv:2603.24639](https://arxiv.org/abs/2603.24639)
  Resumo: reflexão sobre trajetórias gera heurísticas reutilizáveis, recuperadas por tarefa no teste; +7,8% sobre ReAct no Gaia2.
  Como nos ajuda: mesma ideia do nosso modo "RAG de lições"; referência para essa variante de produção. `[H4, LEARNING.md]`
- **Jayaram et al. (2026).** *How Much Should an Agent Remember? Deployment Lessons from Self-Distilled Memory for LLM Agents.* [arXiv:2611.26361](https://arxiv.org/abs/2611.26361)
  Resumo: lições destiladas das próprias execuções viram diretrizes; no AppWorld, ~29 diretrizes selecionadas (55,4%) superaram todas as 199 (51,2%); relata falhas reais (diretriz de alto suporte que piorou, proveniência perdida).
  Como nos ajuda: dados concretos para o orçamento de tamanho do `LEARNING.md` e para registrar proveniência de cada regra. `[Poda/GC, H7, F2]`
- **Cao et al. (2025).** *Remember Me, Refine Me: A Dynamic Procedural Memory Framework for Experience-Driven Agent Evolution.* [arXiv:2512.10696](https://arxiv.org/abs/2512.10696)
  Resumo: ReMe extrai experiências de sucessos e falhas, adapta-as e poda as de baixa utilidade; Qwen3-8B com ReMe superou Qwen3-14B sem memória.
  Como nos ajuda: suporte empírico à Poda por utilidade e a "modelo menor + memória > modelo maior". `[Poda/GC, H1]`
- **Li et al. (2026).** *Just-In-Time Reinforcement Learning: Continual Learning in LLM Agents Without Gradient Updates.* [arXiv:2601.18510](https://arxiv.org/abs/2601.18510)
  Resumo: memória não paramétrica de experiências cujas vantagens recuperadas modulam os logits; prova que é a solução fechada do objetivo com restrição KL; supera WebRL (fine-tuning) com custo 30× menor.
  Como nos ajuda: fundamentação teórica de "RL sem gradiente" e comparação de custo com fine-tuning. `[H3, F7]`
- **Kansal et al. (2026).** *Don't Forget What You Just Learned: Self-Directed Repair Turns Agent Mistakes Into Lasting Lessons.* [arXiv:2610.31846](https://arxiv.org/abs/2610.31846)
  Resumo: destila cada lição de um erro num adaptador low-rank minúsculo (0,02% dos parâmetros), roteado por tarefa; +8,9 a 17 pontos.
  Como nos ajuda: alternativa híbrida (lição em texto vs lição em adaptador) para discutir em H3 e em trabalhos futuros. `[H3, F8]`
- **Lumer, Sen, Subbiah, Paul (2026).** *Reflective Prompt Optimization of a Deep-Research Agent: A Topic-Disjoint, Multi-Seed Protocol for Measuring Transferable Gains and Prompt-Level Overfitting.* [arXiv:2610.12601](https://arxiv.org/abs/2610.12601) ⭐
  Resumo: GEPA num agente; em 500 tarefas *held-out*, 0,702 → 0,781 (IC95% [0,051; 0,107]); o prompt vencedor tinha um gabarito memorizado; feedback por dimensão transferiu, escalar único não (−0,021).
  Como nos ajuda: protocolo pronto para medir overfitting de prompt; motiva Validador com feedback por critério e ablação dele. `[D1, D2, H2, F5, F6, Validador]`

## 3. Otimização automática de prompts

- **Zhou et al. (2022).** *Large Language Models Are Human-Level Prompt Engineers* (APE). [arXiv:2211.01910](https://arxiv.org/abs/2211.01910)
  Resumo: a LLM gera instruções candidatas e escolhe pela pontuação. Como nos ajuda: baseline mínimo de "gerar e selecionar" para a ablação sem tools. `[F4, F6]`
- **Fernando et al. (2023).** *Promptbreeder: Self-Referential Self-Improvement Via Prompt Evolution.* [arXiv:2309.16797](https://arxiv.org/abs/2309.16797)
  Resumo: evolui os prompts e também os prompts de mutação. Como nos ajuda: ideia de evoluir as instruções da própria Aprendiz (meta-nível) em F8. `[F8, Aprendiz]`
- **Guo et al. (2023).** *EvoPrompt: Connecting LLMs with Evolutionary Algorithms Yields Powerful Prompt Optimizers.* [arXiv:2309.08532](https://arxiv.org/abs/2309.08532) — ICLR 2024
  Resumo: algoritmos genéticos e evolução diferencial com a LLM como operador. Como nos ajuda: referência para a população de candidatas e operadores de mutação/cruzamento. `[F2, H2]`
- **Wang et al. (2023).** *PromptAgent: Strategic Planning with Language Models Enables Expert-level Prompt Optimization.* [arXiv:2310.16427](https://arxiv.org/abs/2310.16427)
  Resumo: busca em árvore (MCTS) sobre prompts guiada por reflexão sobre erros, gerando prompts com conhecimento de especialista. Como nos ajuda: alternativa de busca ao nosso loop guloso com rollback. `[F2, H2]`
- **Honovich, Shaham, Bowman, Levy (2022).** *Instruction Induction: From Few Examples to Natural Language Task Descriptions.* [arXiv:2205.10782](https://arxiv.org/abs/2205.10782)
  Resumo: LLMs inferem a instrução de uma tarefa a partir de exemplos. Como nos ajuda: origem da ideia "exemplos → instrução em linguagem natural", base conceitual da Aprendiz. `[F7]`
- **Xiang et al. (2025).** *Self-Supervised Prompt Optimization* (SPO). [arXiv:2502.06855](https://arxiv.org/abs/2502.06855)
  Resumo: otimiza prompts sem rótulos, comparando saídas aos pares; 1,1% a 5,6% do custo dos métodos anteriores. Como nos ajuda: baseline barato e alternativa quando não há rótulo (texto aberto). `[F4, H2]`
- **Choi, Baek, Hwang (2025).** *System Prompt Optimization with Meta-Learning* (MetaSPO). [arXiv:2505.09666](https://arxiv.org/abs/2505.09666)
  Resumo: otimiza um prompt de sistema agnóstico de tarefa que generaliza para tarefas novas. Como nos ajuda: separar regras gerais (reutilizáveis) das específicas da tarefa no `LEARNING.md`. `[LEARNING.md, H6]`
- **Zhang, Yuan, Avestimehr (2024).** *Revisiting OPRO: The Limitations of Small-Scale LLMs as Optimizers.* [arXiv:2405.10276](https://arxiv.org/abs/2405.10276)
  Resumo: OPRO funciona mal com LLMs pequenas como otimizadoras. Como nos ajuda: a Aprendiz deve ser um modelo capaz; justificar a escolha na F1 e testar a sensibilidade. `[F1, H6]`
- **Fu et al. (2026).** *TextReg: Mitigating Prompt Distributional Overfitting via Regularized Text-Space Optimization.* [arXiv:2605.21318](https://arxiv.org/abs/2605.21318)
  Resumo: overfitting de prompt como produto de comprimento (capacidade) e estreiteza das regras; regulariza as edições; até +11,8% fora da distribuição sobre TextGrad.
  Como nos ajuda: justificativa formal para a Poda/GC penalizar regras longas e estreitas. `[Poda/GC, H7]`
- **Li et al. (2026).** *The Optimizer Is the Agent: Reasoning-Driven Search across Prompts, Programs, and ML Workflows* (ReASearch). [arXiv:2608.06714](https://arxiv.org/abs/2608.06714)
  Resumo: um único agente com tools controla todo o loop de otimização; competitivo em 14 tarefas. Como nos ajuda: apoia "Aprendiz com tools" e é comparação útil para H5. `[H5, Tools]`
- **Ramnath et al. (2025).** *A Systematic Survey of Automatic Prompt Optimization Techniques.* [arXiv:2502.16923](https://arxiv.org/abs/2502.16923)
  Como nos ajuda: taxonomia para posicionar o trabalho na seção de related work. `[F7]`
- **Schulhoff et al. (2024).** *The Prompt Report: A Systematic Survey of Prompt Engineering Techniques.* [arXiv:2406.06608](https://arxiv.org/abs/2406.06608)
  Como nos ajuda: vocabulário padronizado de técnicas de prompting para o artigo. `[F7]`
- **Sclar, Choi, Tsvetkov, Suhr (2023).** *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting.* [arXiv:2310.11324](https://arxiv.org/abs/2310.11324) — ICLR 2024 ⭐
  Resumo: só a formatação muda a acurácia em até 76 pontos (LLaMA-2-13B). Como nos ajuda: o formato do `LEARNING.md` é variável de confusão; fixar formato entre métodos e reportar a sensibilidade. `[F5, D3, LEARNING.md]`

## 4. Indução de regras, hipóteses e destilação simbólica

- ⭐ **Zhu et al. (2023).** *Large Language Models can Learn Rules* (Hypotheses-to-Theories). [arXiv:2310.07064](https://arxiv.org/abs/2310.07064)
  Resumo: no treino, a LLM propõe regras e mantém as que levam a acertos com frequência; no teste, consulta essa biblioteca. Como nos ajuda: precedente direto de "regras aprendidas + filtro por evidência"; a contagem de suporte por regra serve à Poda. `[Poda/GC, H1, F7]`
- ⭐ **Zhou, Liu, Srivastava, Mei, Tan (2024).** *Hypothesis Generation with Large Language Models* (HypoGeniC). [arXiv:2404.04326](https://arxiv.org/abs/2404.04326) — NLP4Science @ EMNLP 2024
  Resumo: gera hipóteses a partir de exemplos rotulados e as refina com recompensa tipo *bandit*; supera few-shot e às vezes o supervisionado. Como nos ajuda: mecanismo de exploração/aproveitamento para escolher quais regras testar. `[Aprendiz, H8]`
- **Qiu et al. (2023).** *Phenomenal Yet Puzzling: Testing Inductive Reasoning Capabilities of Language Models with Hypothesis Refinement.* [arXiv:2310.08559](https://arxiv.org/abs/2310.08559)
  Resumo: LLMs propõem bem regras, mas as aplicam mal; com interpretador simbólico vão muito melhor. Como nos ajuda: argumento para Tools que executam regras em código quando possível, e para medir separadamente "regra certa" vs "aplicação certa". `[H5, H10, Tools]`
- **Wang et al. (2023).** *Hypothesis Search: Inductive Reasoning with Language Models.* [arXiv:2309.05660](https://arxiv.org/abs/2309.05660)
  Resumo: hipóteses em linguagem natural viram programas Python verificados nos exemplos; ARC de 17% para 30%. Como nos ajuda: padrão "hipótese → código → verificação" para a Tool de código. `[Tools, H5]`
- **Zhang et al. (2024).** *In-Context Principle Learning from Mistakes* (LEAP). [arXiv:2402.05403](https://arxiv.org/abs/2402.05403)
  Resumo: induz erros, reflete e deriva princípios; +7,5% no DROP. Como nos ajuda: forma de gerar regras a partir dos erros do Treino (feedback por caso, D1). `[Aprendiz, D1]`
- **Singh et al. (2022).** *Explaining Patterns in Data with Language Models via Interpretable Autoprompting* (iPrompt). [arXiv:2210.01848](https://arxiv.org/abs/2210.01848)
  Resumo: LLM propõe explicações em linguagem natural do dataset e as reordena pela eficácia como prompt; recupera a descrição verdadeira. Como nos ajuda: precedente de "explicação do dataset = prompt útil", base da tese. `[F7, H10]`
- **Wang et al. (2024).** *Large Language Models are Interpretable Learners* (LSP). [arXiv:2406.17224](https://arxiv.org/abs/2406.17224)
  Resumo: módulos LLM geram conceitos e um programa simbólico os combina em regras; generaliza para outras LLMs. Como nos ajuda: comparação para interpretabilidade e para portabilidade (H6). `[H6, H10]`
- ⭐ **Kumar, Cohen, Cohen (2026).** *Coding LLMs Can Be Harnessed to Learn Interpretable Models from Data.* [arXiv:2610.14006](https://arxiv.org/abs/2610.14006)
  Resumo: harness que pede a uma LLM de código "a próxima regra" de um conjunto, dado uma amostra rotulada; competitivo com rule learners de ponta em tabular pequeno e bem melhor em texto. Como nos ajuda: baseline obrigatório de H8 com o mesmo orçamento de regras. `[H8, F4]`
- **Yakushev et al. (2025).** *Talking Trees: Reasoning-Assisted Induction of Decision Trees for Tabular Data.* [arXiv:2509.21465](https://arxiv.org/abs/2509.21465)
  Resumo: LLM de raciocínio com toolkit induz árvores pequenas que superam CART e ficam perto de ensembles, com traço legível para auditar viés e vazamento. Como nos ajuda: mesma filosofia (LLM + tools + artefato auditável); baseline de H8. `[H8, Tools]`
- **Qiu et al. (2026).** *From Prompts to Trees: Effective LLM-Guided Tree Generation for Few-Shot Tabular Classification* (LLMT). [arXiv:2610.10227](https://arxiv.org/abs/2610.10227)
  Resumo: regras → árvore → refino das folhas; 0,753 vs 0,701 do FeatLLM com 2 exemplos por classe, em 11 datasets. Como nos ajuda: baseline few-shot de H8. `[H8]`
- **Knauer et al. (2024).** *Oh LLM, I'm Asking Thee, Please Give Me a Decision Tree: Zero-Shot Decision Tree Induction and Embedding with Large Language Models.* [arXiv:2409.18594](https://arxiv.org/abs/2409.18594) — KDD 2025
  Resumo: árvores geradas só com nomes de features, sem dados. Como nos ajuda: controle "conhecimento prévio da LLM" (quanto vem do dado vs do pré-treino). `[F1, contaminação]`
- **Ye et al. (2025).** *LLM Meeting Decision Trees on Tabular Data* (DeLTa). [arXiv:2505.17918](https://arxiv.org/abs/2505.17918)
  Resumo: LLM refina regras de árvores sem serializar os dados. Como nos ajuda: alternativa de privacidade (a LLM vê regras, não linhas). `[Tools, F7]`
- **Phua (2026).** *A Foundation Model for Zero-Shot Logical Rule Induction.* [arXiv:2605.04916](https://arxiv.org/abs/2605.04916)
  Resumo: modelo pré-treinado induz regras lógicas descrevendo variáveis por propriedades estatísticas; treinado em dados sintéticos. Como nos ajuda: contraponto neural-simbólico sem LLM; ideia de dados sintéticos com regras conhecidas (T1). `[F1, H8]`
- **Singh, Askari, Caruana, Gao (2022).** *Augmenting Interpretable Models with LLMs during Training.* [arXiv:2209.11799](https://arxiv.org/abs/2209.11799) — Nature Communications (DOI)
  Resumo: LLM só no treino, gerando modelos transparentes rápidos na inferência. Como nos ajuda: mesmo argumento de custo de produção. `[F7]`
- **Bordt, Lengerich, Nori, Caruana (2024).** *Data Science with LLMs and Interpretable Models.* [arXiv:2402.14474](https://arxiv.org/abs/2402.14474) — XAI4Sci @ AAAI-24
  Resumo: LLMs leem, explicam e criticam GAMs. Como nos ajuda: Tool de análise pode entregar um GAM/árvore para a Aprendiz interpretar. `[Tools, H5]`
- **Zhong, Snell, Klein, Steinhardt (2022).** *Describing Differences between Text Distributions with Natural Language.* [arXiv:2201.12323](https://arxiv.org/abs/2201.12323) — ICML 2022
  Resumo: descreve em linguagem natural como dois corpora diferem. Como nos ajuda: o Monitor de drift pode explicar *o que* mudou entre janelas. `[H9, Monitor de drift]`
- **Zhong et al. (2023).** *Goal Driven Discovery of Distributional Differences via Language Descriptions* (D5). [arXiv:2302.14233](https://arxiv.org/abs/2302.14233)
  Resumo: descoberta guiada por objetivo, com métricas de validade, relevância e novidade. Como nos ajuda: métricas para avaliar regras propostas (H10). `[H9, H10]`

## 5. Aprendizado em contexto (ICL)

- **Brown et al. (2020).** *Language Models are Few-Shot Learners.* [arXiv:2005.14165](https://arxiv.org/abs/2005.14165) — Como nos ajuda: origem do ICL; baseline few-shot. `[F4]`
- **Min et al. (2022).** *Rethinking the Role of Demonstrations: What Makes In-Context Learning Work?* [arXiv:2202.12837](https://arxiv.org/abs/2202.12837) — EMNLP 2022
  Resumo: rótulos corretos nas demonstrações importam pouco; formato e distribuição importam. Como nos ajuda: sugere que exemplos ensinam formato, e regras explícitas ensinam o mapeamento: argumento para o `LEARNING.md`. `[H1, F7]`
- **Zhao et al. (2021).** *Calibrate Before Use: Improving Few-Shot Performance of Language Models.* [arXiv:2102.09690](https://arxiv.org/abs/2102.09690)
  Resumo: vieses de rótulo majoritário e de recência; calibração contextual. Como nos ajuda: checar viés de classe nas saídas da Executora. `[Validador]`
- **Lu et al. (2021).** *Fantastically Ordered Prompts and Where to Find Them.* [arXiv:2104.08786](https://arxiv.org/abs/2104.08786)
  Resumo: a ordem das demonstrações vai de quase aleatório a estado da arte. Como nos ajuda: a ordem das regras é variável; randomizar ou fixar. `[F5, LEARNING.md]`
- **Wei et al. (2023).** *Larger language models do in-context learning differently.* [arXiv:2303.03846](https://arxiv.org/abs/2303.03846)
  Resumo: só modelos grandes sobrepõem priors semânticos com rótulos invertidos. Como nos ajuda: prevê que regras contraintuitivas sejam seguidas pior por modelos pequenos (H6). `[H6]`
- **Bertsch et al. (2024).** *In-Context Learning with Long-Context Models: An In-Depth Exploration.* [arXiv:2405.00200](https://arxiv.org/abs/2405.00200)
  Resumo: ganho continua com milhares de demonstrações; menos sensível à ordem. Como nos ajuda: many-shot é rival sério; comparar a igual número de tokens. `[F4, D3]`
- **Dai et al. (2022).** *Why Can GPT Learn In-Context? Language Models Implicitly Perform Gradient Descent as Meta-Optimizers.* [arXiv:2212.10559](https://arxiv.org/abs/2212.10559)
- **von Oswald et al. (2022).** *Transformers learn in-context by gradient descent.* [arXiv:2212.07677](https://arxiv.org/abs/2212.07677)
- **Xie, Raghunathan, Liang, Ma (2021).** *An Explanation of In-context Learning as Implicit Bayesian Inference.* [arXiv:2111.02080](https://arxiv.org/abs/2111.02080)
  Como nos ajudam (os três): base teórica para dizer que contexto "atua como" atualização de parâmetros, o que sustenta a analogia "treinar via prompt" na introdução. `[F7]`
- **Snell, Klein, Zhong (2022).** *Learning by Distilling Context.* [arXiv:2209.15189](https://arxiv.org/abs/2209.15189)
  Resumo: destila instruções do contexto para os pesos. Como nos ajuda: caminho futuro (destilar o `LEARNING.md` num LoRA) e ponte com H3. `[H3, F8]`

## 6. Cadeia de pensamento e raciocínio

- **Wei et al. (2022).** *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)
- **Kojima et al. (2022).** *Large Language Models are Zero-Shot Reasoners.* [arXiv:2205.11916](https://arxiv.org/abs/2205.11916) — NeurIPS 2022
  Como nos ajudam: baselines zero-shot e zero-shot-CoT; a Executora deve ter as mesmas condições de raciocínio em todos os métodos. `[F4, D3]`
- **Wang et al. (2022).** *Self-Consistency Improves Chain of Thought Reasoning in Language Models.* [arXiv:2203.11171](https://arxiv.org/abs/2203.11171) — ICLR 2023
  Como nos ajuda: votação por maioria reduz variância da Executora no Gate; custo extra deve entrar no orçamento. `[Gate, D3]`
- **Yao et al. (2023).** *Tree of Thoughts: Deliberate Problem Solving with Large Language Models.* [arXiv:2305.10601](https://arxiv.org/abs/2305.10601) — NeurIPS 2023
  Como nos ajuda: busca deliberada como inspiração para a Aprendiz explorar várias candidatas. `[Aprendiz]`
- **Chen, Ma, Wang, Cohen (2022).** *Program of Thoughts Prompting.* [arXiv:2211.12588](https://arxiv.org/abs/2211.12588) — TMLR 2023
- **Gao et al. (2022).** *PAL: Program-aided Language Models.* [arXiv:2211.10435](https://arxiv.org/abs/2211.10435)
  Como nos ajudam: delegar cálculo ao Python é exatamente a Tool de código; justificam H5 em tarefas numéricas. `[Tools, H5]`
- ⭐ **Sprague et al. (2024).** *To CoT or not to CoT? Chain-of-thought helps mainly on math and symbolic reasoning.* [arXiv:2409.12183](https://arxiv.org/abs/2409.12183) — ICLR 2025
  Resumo: meta-análise de 100+ artigos e 20 datasets × 14 modelos: CoT ajuda sobretudo em matemática e lógica. Como nos ajuda: não presumir que CoT ajuda em classificação; incluir como fator controlado. `[F5, F6]`
- **Zelikman et al. (2022).** *STaR: Bootstrapping Reasoning With Reasoning.* [arXiv:2203.14465](https://arxiv.org/abs/2203.14465)
  Como nos ajuda: o par "gerar racionalização → manter só as que acertam" é o análogo, nos pesos, ao nosso filtro por validação. `[F7]`
- **DeepSeek-AI et al. (2025).** *DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning.* [arXiv:2501.12948](https://arxiv.org/abs/2501.12948) — Nature 645 (2025)
- **Shao et al. (2024).** *DeepSeekMath* (introduz GRPO). [arXiv:2402.03300](https://arxiv.org/abs/2402.03300)
  Como nos ajudam: referência do GRPO (pendência do PR #1) e do contraste "RL nos pesos" vs "RL no texto" (Training-Free GRPO). `[F7, H3]`
- **Turpin, Michael, Perez, Bowman (2023).** *Language Models Don't Always Say What They Think.* [arXiv:2305.04388](https://arxiv.org/abs/2305.04388) — NeurIPS 2023
- **Lanham et al. (2023).** *Measuring Faithfulness in Chain-of-Thought Reasoning.* [arXiv:2307.13702](https://arxiv.org/abs/2307.13702)
- **Arcuschin et al. (2025).** *Chain-of-Thought Reasoning in the Wild Is Not Always Faithful.* [arXiv:2503.08679](https://arxiv.org/abs/2503.08679)
  Como nos ajudam: explicações podem ser racionalizações (até 13% em modelos de produção). H10 deve usar intervenções no `LEARNING.md`, e as justificativas da Executora não contam como evidência de que a regra foi usada. `[H10]`

## 7. Auto-refino e auto-correção

- **Madaan et al. (2023).** *Self-Refine: Iterative Refinement with Self-Feedback.* [arXiv:2303.17651](https://arxiv.org/abs/2303.17651)
  Como nos ajuda: ancestral do loop gerar → criticar → refinar; contraste: nosso refino é do artefato, não da resposta. `[F7]`
- ⭐ **Huang et al. (2023).** *Large Language Models Cannot Self-Correct Reasoning Yet.* [arXiv:2310.01798](https://arxiv.org/abs/2310.01798) — ICLR 2024
- **Kamoi et al. (2024).** *When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs.* [arXiv:2406.01297](https://arxiv.org/abs/2406.01297) — TACL 2024
- **Gou et al. (2023).** *CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing.* [arXiv:2305.11738](https://arxiv.org/abs/2305.11738) — ICLR 2024
  Como nos ajudam: auto-correção intrínseca falha; funciona com feedback externo confiável (tools, verificadores). É o argumento para Validador determinístico + Tools e contra a Aprendiz se autoavaliar. `[Validador, Tools, H5, F7]`
- **Chen, Lin, Schärli, Zhou (2023).** *Teaching Large Language Models to Self-Debug.* [arXiv:2304.05128](https://arxiv.org/abs/2304.05128)
  Como nos ajuda: feedback de execução de código como sinal; útil para a Tool de código. `[Tools]`
- **Bai et al. (2022).** *Constitutional AI: Harmlessness from AI Feedback.* [arXiv:2212.08073](https://arxiv.org/abs/2212.08073)
  Como nos ajuda: precedente de princípios em linguagem natural guiando comportamento; o `LEARNING.md` funciona como uma "constituição" aprendida dos dados. `[F7]`

## 8. RL verbal / RL via linguagem

- **Yao et al. (2023).** *Retroformer: Retrospective Large Language Agents with Policy Gradient Optimization.* [arXiv:2308.02151](https://arxiv.org/abs/2308.02151)
  Resumo: um modelo pequeno treinado por policy gradient gera reflexões; o ator fica congelado. Como nos ajuda: alternativa futura de treinar só a Aprendiz. `[F8]`
- **Park et al. (2023).** *Generative Agents: Interactive Simulacra of Human Behavior.* [arXiv:2304.03442](https://arxiv.org/abs/2304.03442)
  Como nos ajuda: reflexão periódica que condensa memórias em insights; análogo da consolidação na Poda. `[Poda/GC]`
- **Majumder et al. (2023).** *CLIN: A Continually Learning Language Agent for Rapid Task Adaptation and Generalization.* [arXiv:2310.10134](https://arxiv.org/abs/2310.10134)
  Resumo: memória textual de abstrações causais ("X é necessário para Y"), atualizada a cada tentativa; supera Reflexion e transfere. Como nos ajuda: formato causal de regra é candidato para a seção Heurísticas de Decisão. `[LEARNING.md, H6]`
- **Fu et al. (2024).** *AutoGuide: Automated Generation and Selection of Context-Aware Guidelines for Large Language Model Agents.* [arXiv:2403.08978](https://arxiv.org/abs/2403.08978)
  Resumo: diretrizes condicionais (contexto → ação) extraídas de experiência offline e selecionadas por contexto. Como nos ajuda: modelo de regra "quando X, faça Y" e seleção por caso. `[LEARNING.md, H4]`
- **Zhang et al. (2025).** *Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents.* [arXiv:2505.22954](https://arxiv.org/abs/2505.22954)
  Resumo: valida empiricamente cada auto-modificação em vez de provar; arquivo aberto de variantes; SWE-bench de 20% para 50%. Como nos ajuda: arquivo de versões do `LEARNING.md` (não só a melhor) e validação empírica como critério. `[Gate, F2]`

## 9. Memória agêntica e aprendizado contínuo

- ⭐ **Sumers, Yao, Narasimhan, Griffiths (2023).** *Cognitive Architectures for Language Agents* (CoALA). [arXiv:2309.02427](https://arxiv.org/abs/2309.02427) — TMLR
  Como nos ajuda: vocabulário para classificar o `LEARNING.md` como memória procedural/semântica, diferente de memória episódica (RAG de casos). `[F7]`
- **Ouyang et al. (2025).** *ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory.* [arXiv:2509.25140](https://arxiv.org/abs/2509.25140) — ICLR 2026
  Resumo: destila estratégias de raciocínio de sucessos *e* falhas. Como nos ajuda: usar falhas como fonte de Anti-padrões. `[LEARNING.md]`
- **Wang, Mao, Fried, Neubig (2024).** *Agent Workflow Memory.* [arXiv:2409.07429](https://arxiv.org/abs/2409.07429)
  Como nos ajuda: indução de rotinas reutilizáveis; contraponto procedural às nossas regras declarativas. `[F7]`
- **Wang et al. (2023).** *Voyager: An Open-Ended Embodied Agent with Large Language Models.* [arXiv:2305.16291](https://arxiv.org/abs/2305.16291)
  Como nos ajuda: biblioteca de skills em código, verificada antes de entrar; paralelo com regras verificadas antes do commit. `[Gate]`
- **Packer et al. (2023).** *MemGPT: Towards LLMs as Operating Systems.* [arXiv:2310.08560](https://arxiv.org/abs/2310.08560)
- **Xu et al. (2025).** *A-MEM: Agentic Memory for LLM Agents.* [arXiv:2502.12110](https://arxiv.org/abs/2502.12110)
  Como nos ajudam: arquiteturas de memória para contrastar no related work; A-MEM mostra atualização de notas antigas quando chegam novas (análogo à Poda). `[F7]`
- **Zhang et al. (2024).** *A Survey on the Memory Mechanism of Large Language Model based Agents.* [arXiv:2404.13501](https://arxiv.org/abs/2404.13501)
- **Gao et al. (2025).** *A Survey of Self-Evolving Agents: What, When, How, and Where to Evolve on the Path to Artificial Super Intelligence.* [arXiv:2507.21046](https://arxiv.org/abs/2507.21046)
- **Shi et al. (2024).** *Continual Learning of Large Language Models: A Comprehensive Survey.* [arXiv:2404.16789](https://arxiv.org/abs/2404.16789)
  Como nos ajudam (surveys): enquadramento da seção de related work. `[F7]`
- **Dadhich (2026).** *Agentic Context Management: Solving Agent Memory and Cost by Treating Them as Lifecycle and Architecture Problems.* [arXiv:2607.21503](https://arxiv.org/abs/2607.21503)
  Como nos ajuda: argumento de custo (contexto que só cresce tem custo quadrático) para justificar consolidação. `[Poda/GC]`

## 10. Esquecimento e regressão

- **Kirkpatrick et al. (2016).** *Overcoming catastrophic forgetting in neural networks* (EWC). [arXiv:1612.00796](https://arxiv.org/abs/1612.00796) — PNAS (DOI)
  Como nos ajuda: referência clássica de esquecimento catastrófico; nossa contraparte é o Rollback. `[H7, F7]`
- **Luo et al. (2023).** *An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning.* [arXiv:2308.08747](https://arxiv.org/abs/2308.08747)
- ⭐ **Biderman et al. (2024).** *LoRA Learns Less and Forgets Less.* [arXiv:2405.09673](https://arxiv.org/abs/2405.09673) — TMLR 2024
  Como nos ajudam: medir também o esquecimento do LoRA (tarefas de controle) em H3; nossa vantagem pode estar em não esquecer nada fora da tarefa. `[H3, H7, F5]`
- **Gekhman et al. (2024).** *Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?* [arXiv:2405.05904](https://arxiv.org/abs/2405.05904)
  Como nos ajuda: risco do fine-tuning ensinar fatos novos; argumento a favor do conhecimento explícito em texto. `[H3, F7]`
- **Chen, Zaharia, Zou (2023).** *How is ChatGPT's behavior changing over time?* [arXiv:2307.09009](https://arxiv.org/abs/2307.09009)
  Como nos ajuda: o modelo da API muda entre versões; fixar versões/datas e testar portabilidade (H6) como proteção. `[F1, H6]`
- **Rakotonirina et al. (2026).** *Where Should a Document Live: Context, Representations, or Parameters?* [arXiv:2609.17346](https://arxiv.org/abs/2609.17346)
  Resumo: compara contexto, representações (Cartridges) e paramétrico (LoRA, adapters); representações vencem, mas causam esquecimento (−6% em controles). Como nos ajuda: medir esquecimento em todos os braços e citar como comparação de "onde guardar conhecimento". `[H3, H4, H7]`

## 11. LLM-como-juíza e seus vieses

- **Zheng et al. (2023).** *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena.* [arXiv:2306.05685](https://arxiv.org/abs/2306.05685) — NeurIPS 2023 D&B
- **Wang et al. (2023).** *Large Language Models are not Fair Evaluators.* [arXiv:2305.17926](https://arxiv.org/abs/2305.17926)
  Como nos ajudam: vieses de posição, verbosidade e autopromoção; trocar a ordem e usar formato fixo na juíza. `[Validador, D4]`
- **Liu et al. (2023).** *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment.* [arXiv:2303.16634](https://arxiv.org/abs/2303.16634)
  Como nos ajuda: rubrica + CoT + nota ponderada por probabilidades na juíza. `[Validador]`
- **Verga et al. (2024).** *Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models.* [arXiv:2404.18796](https://arxiv.org/abs/2404.18796)
  Resumo: painel de juízes menores e diversos supera um juiz grande, com menos viés e 7× mais barato. Como nos ajuda: alternativa a uma juíza única em D4. `[D4, Validador]`
- **Thakur et al. (2024).** *Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges.* [arXiv:2406.12624](https://arxiv.org/abs/2406.12624) — GEM 2025
- ⭐ **Norman, Rivera, Hughes (2026).** *Reliability without Validity: A Systematic, Large-Scale Evaluation of LLM-as-a-Judge Models Across Agreement, Consistency, and Bias.* [arXiv:2606.19544](https://arxiv.org/abs/2606.19544)
  Resumo: 21 juízes, ~541 mil julgamentos; % de acordo superestima a qualidade em 33 a 41 pontos frente ao kappa; juízes estáveis podem ter viés de posição alto. Propõe um protocolo mínimo de validação. Como nos ajudam: reportar kappa (não % de acordo) na calibração de D4 (κ ≥ 0,7) e adotar o protocolo. `[D4, F3]`
- **Shankar et al. (2024).** *Who Validates the Validators? Aligning LLM-Assisted Evaluation of LLM Outputs with Human Preferences.* [arXiv:2404.12272](https://arxiv.org/abs/2404.12272)
  Resumo: *criteria drift*: os critérios mudam ao ver as saídas. Como nos ajuda: congelar a rubrica da juíza antes do F5 (pré-registro). `[Validador, F5]`
- ⭐ **Lee et al. (2025).** *How to Correctly Report LLM-as-a-Judge Evaluations.* [arXiv:2511.21140](https://arxiv.org/abs/2511.21140) — ICML 2026
  Resumo: a taxa de acerto medida pela juíza é enviesada por sensibilidade/especificidade; estimador corrigido com IC usando calibração humana. Como nos ajuda: aplicar a correção quando o score depender da juíza. `[Validador, F5]`
- **Arawjo (2026).** *How to Run Statistics over LLM Judges and Trust the Results: Calibrated Inference for Small-Sample AI Evaluation with evalstats.* [arXiv:2609.35815](https://arxiv.org/abs/2609.35815)
  Resumo: testes com inferência *prediction-powered* para N<100; pacote `evalstats`. Como nos ajuda: estatística do Gate e do F5 quando houver juíza. `[D2, Gate, F5]`
- **Gu et al. (2024).** *A Survey on LLM-as-a-Judge.* [arXiv:2411.15594](https://arxiv.org/abs/2411.15594) — Como nos ajuda: panorama para o artigo. `[F7]`

## 12. LLMs com tools e agentes de ciência de dados

- **Yao et al. (2022).** *ReAct: Synergizing Reasoning and Acting in Language Models.* [arXiv:2210.03629](https://arxiv.org/abs/2210.03629) — ICLR 2023
- **Schick et al. (2023).** *Toolformer: Language Models Can Teach Themselves to Use Tools.* [arXiv:2302.04761](https://arxiv.org/abs/2302.04761)
  Como nos ajudam: padrões de uso de tools pela Aprendiz. `[Tools, F2]`
- ⭐ **Hollmann, Müller, Hutter (2023).** *Large Language Models for Automated Data Science: Introducing CAAFE for Context-Aware Automated Feature Engineering.* [arXiv:2305.03403](https://arxiv.org/abs/2305.03403)
  Resumo: LLM gera features em Python com explicação, aceitas só se melhoram a validação cruzada; AUC média de 0,798 para 0,822. Como nos ajuda: o mesmo padrão "propor → validar → aceitar" em tabular; candidato a Tool e a baseline. `[Tools, Gate, H5, H8]`
- ⭐ **Han, Yoon, Arik, Pfister (2024).** *Large Language Models Can Automatically Engineer Features for Few-Shot Tabular Learning* (FeatLLM). [arXiv:2404.09491](https://arxiv.org/abs/2404.09491)
  Resumo: LLM gera regras que viram features de um modelo simples, sem LLM na inferência; ~10% sobre TabLLM. Como nos ajuda: baseline de H8 e alternativa de produção ainda mais barata ("compilar" regras em código). `[H8, F4, F8]`
- **Guo et al. (2024).** *DS-Agent: Automated Data Science by Empowering Large Language Models with Case-Based Reasoning.* [arXiv:2402.17453](https://arxiv.org/abs/2402.17453)
  Resumo: fase de desenvolvimento (modelo forte, iterativo) e de implantação (reusa soluções, modelo menor). Como nos ajuda: mesma divisão Aprendiz cara / Executora barata. `[H6, F7]`
- **Hong et al. (2024).** *Data Interpreter: An LLM Agent For Data Science.* [arXiv:2402.18679](https://arxiv.org/abs/2402.18679)
- **Wang et al. (2024).** *Chain-of-Table: Evolving Tables in the Reasoning Chain for Table Understanding.* [arXiv:2401.04398](https://arxiv.org/abs/2401.04398)
  Como nos ajudam: desenho das Tools de análise tabular. `[Tools]`
- **Fang et al. (2024).** *Large Language Models (LLMs) on Tabular Data: Prediction, Generation, and Understanding – A Survey.* [arXiv:2402.17944](https://arxiv.org/abs/2402.17944) — Como nos ajuda: related work tabular. `[F7]`

## 13. LLM vs ML clássico em dados tabulares

- ⭐ **Ding (2026).** *Is It Still Worth Training a Classical Model in the Era of LLMs? A Crossover Benchmark on Tabular Data.* [arXiv:2609.20218](https://arxiv.org/abs/2609.20218)
  Resumo: em 18 datasets, modelo clássico treinado vence a melhor configuração de LLM em ~86% dos casos; crossover mediano em ~6% do treino. Como nos ajuda: calibra expectativas de H8 e sugere o mesmo desenho de curva de crossover. `[H8]`
- **Grinsztajn, Oyallon, Varoquaux (2022).** *Why do tree-based models still outperform deep learning on tabular data?* [arXiv:2207.08815](https://arxiv.org/abs/2207.08815)
- **Shwartz-Ziv, Armon (2021).** *Tabular Data: Deep Learning is Not All You Need.* [arXiv:2106.03253](https://arxiv.org/abs/2106.03253)
  Como nos ajudam: justificar GBDT como baseline forte. `[H8, F4]`
- **Hollmann, Müller, Eggensperger, Hutter (2022).** *TabPFN: A Transformer That Solves Small Tabular Classification Problems in a Second.* [arXiv:2207.01848](https://arxiv.org/abs/2207.01848) — Como nos ajuda: versão arXiv do baseline TabPFN (a versão Nature está no PR #1). `[H8]`
- **Gardner, Perdomo, Schmidt (2024).** *Large Scale Transfer Learning for Tabular Data via Language Modeling* (TabuLa-8B). [arXiv:2406.12031](https://arxiv.org/abs/2406.12031)
  Resumo: Llama 3-8B ajustado supera XGBoost e TabPFN em 5 a 15 pontos com 1 a 32 exemplos. Como nos ajuda: mostra onde LLMs ganham (poucos dados), o regime da nossa H8. `[H8]`
- **Vacareanu et al. (2024).** *From Words to Numbers: Your Large Language Model Is Secretly A Capable Regressor When Given In-Context Examples.* [arXiv:2404.07544](https://arxiv.org/abs/2404.07544) — Como nos ajuda: extensão para regressão. `[F8]`
- **Borisov et al. (2022).** *Language Models are Realistic Tabular Data Generators* (GReaT). [arXiv:2210.06280](https://arxiv.org/abs/2210.06280) — Como nos ajuda: opção para gerar dados sintéticos realistas além do T1 com regras conhecidas. `[F1]`

## 14. Concept drift e mudança de distribuição

- **Lu et al. (2020).** *Learning under Concept Drift: A Review.* [arXiv:2004.05785](https://arxiv.org/abs/2004.05785) — IEEE TKDE (DOI)
  Como nos ajuda: taxonomia (súbito, gradual, incremental, recorrente) e métodos para o doc 04. `[H9, Monitor de drift]`
- **Lu et al. (2025).** *Autonomous Concept Drift Threshold Determination.* [arXiv:2511.09953](https://arxiv.org/abs/2511.09953) — AAAI 2026 (segundo a página)
  Resumo: prova que um limiar adaptativo supera qualquer limiar fixo; algoritmo DTD. Como nos ajuda: limiar do Monitor de drift não deve ser fixo. `[H9, Monitor de drift]`
- ⭐ **Rabanser, Günnemann, Lipton (2018).** *Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift.* [arXiv:1810.11953](https://arxiv.org/abs/1810.11953)
  Resumo: testes de duas amostras sobre representações reduzidas são os melhores detectores. Como nos ajuda: receita concreta para o Monitor de Data Drift. `[H9, Monitor de drift]`
- **Yao et al. (2022).** *Wild-Time: A Benchmark of in-the-Wild Distribution Shift over Time.* [arXiv:2211.14238](https://arxiv.org/abs/2211.14238)
  Resumo: queda de ~20% de dentro para fora da distribuição temporal. Como nos ajuda: possível tarefa real de drift temporal para H9. `[H9, F1]`
- **Koh et al. (2020).** *WILDS: A Benchmark of in-the-Wild Distribution Shifts.* [arXiv:2012.07421](https://arxiv.org/abs/2012.07421)
- **Lazaridou et al. (2021).** *Mind the Gap: Assessing Temporal Generalization in Neural Language Models.* [arXiv:2102.01951](https://arxiv.org/abs/2102.01951)
  Como nos ajudam: benchmarks e evidência de degradação temporal. `[H9]`

## 15. Contaminação de benchmarks

- ⭐ **Silvestri et al. (2025).** *When Large Language Models Know the Table: A Framework for Assessing Data Contamination in Tabular Datasets.* [arXiv:2510.20351](https://arxiv.org/abs/2510.20351)
  Resumo: contaminação clara em 4 de 8 datasets tabulares populares. Como nos ajuda: rodar esse teste nos datasets da F1 junto com o `tabmemcheck`. `[F1, T2]`
- **Golchin, Surdeanu (2023).** *Time Travel in LLMs: Tracing Data Contamination in Large Language Models.* [arXiv:2308.08493](https://arxiv.org/abs/2308.08493)
- **Oren et al. (2023).** *Proving Test Set Contamination in Black Box Language Models.* [arXiv:2310.17623](https://arxiv.org/abs/2310.17623)
- **Roberts et al. (2023).** *Data Contamination Through the Lens of Time.* [arXiv:2310.10628](https://arxiv.org/abs/2310.10628)
  Como nos ajudam: métodos de detecção (completação guiada, teste de permutação, corte por data). `[F1]`
- **Wu et al. (2023).** *Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through Counterfactual Tasks.* [arXiv:2307.02477](https://arxiv.org/abs/2307.02477)
  Como nos ajuda: tarefas contrafactuais são a melhor defesa; T1 sintético deve ter regras que contrariam o senso comum. `[F1, H6]`
- **Reddy M, Karmakar (2026).** *Benchmark Contamination, Surface-Pattern Reliance, and Behavioral Memorization Across Six Frontier Models.* [arXiv:2603.16197](https://arxiv.org/abs/2603.16197)
  Resumo: paráfrase derruba 7,4 pontos em média no MMLU. Como nos ajuda: paráfrase do Teste Cego como verificação de robustez. `[Teste Cego, F5]`
- **Xu et al. (2024).** *Benchmark Data Contamination of Large Language Models: A Survey.* [arXiv:2406.04244](https://arxiv.org/abs/2406.04244) — `[F7]`

## 16. Metodologia de avaliação estatística

- ⭐ **Miller (2024).** *Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations.* [arXiv:2411.00640](https://arxiv.org/abs/2411.00640)
  Como nos ajuda: análise pareada, erros-padrão agrupados e poder; base do D2. `[D2, F5]`
- ⭐ **Bowyer, Aitchison, Ivanova (2025).** *Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints.* [arXiv:2503.01747](https://arxiv.org/abs/2503.01747)
  Como nos ajuda: validação e Teste Cego pequenos exigem métodos exatos/bayesianos. `[D2, Gate]`
- **Card et al. (2020).** *With Little Power Comes Great Responsibility.* [arXiv:2010.06595](https://arxiv.org/abs/2010.06595) — EMNLP 2020
  Como nos ajuda: cálculo de poder para dimensionar o Teste Cego antes do F5. `[F1, F5]`
- **Blum, Hardt (2015).** *The Ladder: A Reliable Leaderboard for Machine Learning Competitions.* [arXiv:1502.04585](https://arxiv.org/abs/1502.04585)
  Resumo: só aceita uma submissão se ela melhora acima de um limiar, o que resiste a overfitting adaptativo. Como nos ajuda: fundamento teórico direto do nosso Gate (commit só com melhora mínima). `[Gate, D2]`
- **Recht et al. (2019).** *Do ImageNet Classifiers Generalize to ImageNet?* [arXiv:1902.10811](https://arxiv.org/abs/1902.10811)
  Como nos ajuda: medir a queda Validação → Teste Cego como sinal de overfitting adaptativo. `[Teste Cego, D1]`
- **Dodge et al. (2019).** *Show Your Work: Improved Reporting of Experimental Results.* [arXiv:1909.03004](https://arxiv.org/abs/1909.03004)
  Como nos ajuda: curva de desempenho esperado vs orçamento; base do D3 (orçamento igual). `[D3, F5]`
- **Agarwal et al. (2021).** *Deep Reinforcement Learning at the Edge of the Statistical Precipice.* [arXiv:2108.13264](https://arxiv.org/abs/2108.13264)
  Como nos ajuda: poucas seeds: IC por bootstrap estratificado, média interquartil, perfis de desempenho (`rliable`). `[F5]`
- **Mizrahi et al. (2023).** *State of What Art? A Call for Multi-Prompt LLM Evaluation.* [arXiv:2401.00595](https://arxiv.org/abs/2401.00595)
  Como nos ajuda: baselines com vários prompts, não um só, para comparação justa. `[F4, D3]`
- **Bouthillier et al. (2021).** *Accounting for Variance in Machine Learning Benchmarks.* [arXiv:2103.03098](https://arxiv.org/abs/2103.03098) — MLSys 2021
- **Madaan et al. (2024).** *Quantifying Variance in Evaluation Benchmarks.* [arXiv:2406.10229](https://arxiv.org/abs/2406.10229)
  Como nos ajudam: randomizar seeds, ordem e partições, e reportar a variância. `[F5]`
- **Benavoli, Corani, Demšar, Zaffalon (2016).** *Time for a change: a tutorial for comparing multiple classifiers through Bayesian analysis.* [arXiv:1606.04316](https://arxiv.org/abs/1606.04316)
  Como nos ajuda: alternativa bayesiana com ROPE para as não-inferioridades (H2, H4). `[H2, H4]`
- **Liang et al. (2022).** *Holistic Evaluation of Language Models* (HELM). [arXiv:2211.09110](https://arxiv.org/abs/2211.09110) — TMLR 2023
  Como nos ajuda: reportar várias métricas (acurácia, calibração, robustez, custo). `[F5, F7]`

## 17. Tamanho de contexto, densidade de instruções e compressão

- **Liu et al. (2023).** *Lost in the Middle: How Language Models Use Long Contexts.* [arXiv:2307.03172](https://arxiv.org/abs/2307.03172) — TACL
  Como nos ajuda: regras no meio do `LEARNING.md` são menos usadas; colocar as críticas no início/fim e testar posição. `[LEARNING.md, H10]`
- **Shi et al. (2023).** *Large Language Models Can Be Easily Distracted by Irrelevant Context.* [arXiv:2302.00093](https://arxiv.org/abs/2302.00093)
  Como nos ajuda: regra irrelevante atrapalha; justificativa direta da Poda/GC. `[Poda/GC, H7]`
- **Levy, Jacoby, Goldberg (2024).** *Same Task, More Tokens: the Impact of Input Length on the Reasoning Performance of Large Language Models.* [arXiv:2402.14848](https://arxiv.org/abs/2402.14848)
- **Hsieh et al. (2024).** *RULER: What's the Real Context Size of Your Long-Context Language Models?* [arXiv:2404.06654](https://arxiv.org/abs/2404.06654) — COLM 2024
  Como nos ajudam: o contexto útil é bem menor que o anunciado; métrica "tamanho do `LEARNING.md`" tem custo de qualidade, não só de tokens. `[LEARNING.md, F5]`
- ⭐ **Jaroslawicz et al. (2025).** *How Many Instructions Can LLMs Follow at Once?* (IFScale). [arXiv:2507.11538](https://arxiv.org/abs/2507.11538)
- **Harada et al. (2025).** *When Instructions Multiply: Measuring and Estimating LLM Capabilities of Multiple Instructions Following.* [arXiv:2509.21051](https://arxiv.org/abs/2509.21051)
- **Eliav (2026).** *Prompt Design at Scale: How Format, Instruction Count, and Context Length Shape Instruction Adherence and Hallucination in Large Language Models.* [arXiv:2607.19257](https://arxiv.org/abs/2607.19257)
  Como nos ajudam: adesão cai com o número de instruções (até ~68% com 500; zero respostas perfeitas com 80 regras; previsível por regressão logística). Definir teto de regras por modelo e incluir "nº de regras" como covariável. `[Poda/GC, H6, H7]`
- **Zhou et al. (2023).** *Instruction-Following Evaluation for Large Language Models* (IFEval). [arXiv:2311.07911](https://arxiv.org/abs/2311.07911)
  Como nos ajuda: instruções verificáveis por código; inspira medir a adesão às regras do `LEARNING.md` (H10). `[H10]`
- **Jiang et al. (2023).** *LLMLingua: Compressing Prompts for Accelerated Inference of Large Language Models.* [arXiv:2310.05736](https://arxiv.org/abs/2310.05736)
  Como nos ajuda: baseline de compressão para comparar com a Poda semântica. `[Poda/GC, F6]`

## 18. RAG vs contexto longo vs fine-tuning

- **Lewis et al. (2020).** *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* [arXiv:2005.11401](https://arxiv.org/abs/2005.11401) — NeurIPS 2020 — `[H4, F4]`
- **Ovadia et al. (2023).** *Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs.* [arXiv:2312.05934](https://arxiv.org/abs/2312.05934)
  Como nos ajuda: RAG supera fine-tuning não supervisionado para conhecimento; apoia ter RAG como baseline forte em H4. `[H3, H4]`
- **Li et al. (2024).** *Retrieval Augmented Generation or Long-Context LLMs? A Comprehensive Study and Hybrid Approach.* [arXiv:2407.16833](https://arxiv.org/abs/2407.16833) — EMNLP 2024 Industry
- **Xu et al. (2023).** *Retrieval meets Long Context Large Language Models.* [arXiv:2310.03025](https://arxiv.org/abs/2310.03025) — ICLR 2024
- **Chan et al. (2024).** *Don't Do RAG: When Cache-Augmented Generation is All You Need for Knowledge Tasks.* [arXiv:2412.15605](https://arxiv.org/abs/2412.15605) — WWW 2025 (DOI)
  Como nos ajudam: incluir "colocar o corpus inteiro no contexto" como baseline de H4 e medir tokens por consulta. `[H4, F4]`
- **Hu et al. (2021).** *LoRA: Low-Rank Adaptation of Large Language Models.* [arXiv:2106.09685](https://arxiv.org/abs/2106.09685)
- **Dettmers et al. (2023).** *QLoRA: Efficient Finetuning of Quantized LLMs.* [arXiv:2305.14314](https://arxiv.org/abs/2305.14314)
  Como nos ajudam: baselines de H3 (pendência do PR #1 resolvida). `[H3, F4]`
- ⭐ **Mosbach et al. (2023).** *Few-shot Fine-tuning vs. In-context Learning: A Fair Comparison and Evaluation.* [arXiv:2305.16938](https://arxiv.org/abs/2305.16938)
  Como nos ajuda: controlando tamanho e exemplos, FT e ICL generalizam parecido; modelo de comparação justa para H3. `[H3, D3]`
- ⭐ **Spiegelhalter, Franke, Hutter (2026).** *When Does Fine-Tuning Overtake Prompting? An Accuracy and Cost Analysis of Small Language Models on Narrow Tasks.* [arXiv:2612.05231](https://arxiv.org/abs/2612.05231)
  Resumo: ICL vs LoRA vs GEPA em 17 tarefas estreitas com Qwen3 de 0,6B a 4B; com ~50 exemplos o LoRA supera todo ICL; o orçamento de dados decide o custo ótimo. Como nos ajuda: principal ameaça a H3; replicar parte das tarefas e usar a mesma análise de custo. `[H3, F4, F5]`

---

## 19. Já catalogadas no PR #1 (`docs/09-referencias.md`)

Conferidas na fonte em 2026-12-16 pela fase F0. Listadas aqui para que este arquivo seja a lista completa de quem nos ajudou; detalhes e venues estão no `docs/09`.

| Obra | ID | Papel |
|---|---|---|
| Yang et al., *Large Language Models as Optimizers* (OPRO) | arXiv:2309.03409 | LLM como otimizadora |
| Pryzant et al., *Automatic Prompt Optimization with "Gradient Descent" and Beam Search* (ProTeGi) | arXiv:2305.03495 | gradiente textual |
| Yuksekgonul et al., *TextGrad* | arXiv:2406.07496 | retropropagação textual |
| Khattab et al., *DSPy* | arXiv:2310.03714 | framework de GEPA/MIPROv2 |
| Opsahl-Ong et al., MIPRO | arXiv:2406.11695 | baseline H2 |
| Agrawal et al., *GEPA* | arXiv:2507.19457 | baseline principal H2 |
| Zhang et al., *Agentic Context Engineering* (ACE) | arXiv:2510.04618 | trabalho mais próximo |
| Cai et al., *Training-Free GRPO* | arXiv:2510.08191 | RL via prompt |
| Suzgun et al., *Dynamic Cheatsheet* | arXiv:2504.07952 | memória em tempo de teste |
| Shinn et al., *Reflexion* | arXiv:2303.11366 | RL verbal |
| Zhao et al., *ExpeL* | arXiv:2308.10144 | insights de experiência |
| Zhou et al., *Memento* | arXiv:2508.16153 | memória de casos |
| Liu et al., *EVOLVEMEM* | arXiv:2605.13941 | memória auto-ajustável |
| Xu et al., *StructMem* | arXiv:2604.21748 | memória estruturada |
| Yu et al., *Do Self-Evolving Agents Forget?* | arXiv:2605.09315 | erosão de capacidades (H7) |
| Hegselmann et al., *TabLLM* | arXiv:2210.10723 | serialização tabular |
| Bordt et al., *Elephants Never Forget* | arXiv:2404.06209 | memorização tabular |
| Agarwal et al., *Many-Shot In-Context Learning* | arXiv:2404.11018 | rival do `LEARNING.md` |
| Hollmann et al., TabPFN (Nature 2025) | doi:10.1038/s41586-024-08328-6 | baseline tabular |
| Zhou et al., *RuleArena* | arXiv:2412.08972 | tarefa T4 |
| Guha et al., *LegalBench* | arXiv:2308.11462 | tarefa T5 |
| Yao et al., *τ-bench* | arXiv:2406.12045 | extensão agêntica |
| Panickssery et al., *LLM Evaluators Recognize and Favor Their Own Generations* | arXiv:2404.13076 | juíza distinta (D4) |
| Dwork et al., *The reusable holdout* | arXiv:1506.02629 | overfitting adaptativo |
| Dror et al., *Hitchhiker's Guide to Testing Statistical Significance in NLP* | ACL 2018 | testes |
| Demšar, *Statistical Comparisons of Classifiers over Multiple Data Sets* | JMLR 2006 | Friedman/Nemenyi |

## 20. Pendências

- Confirmar venues das entradas sem venue (preprint aqui) antes da submissão (F7).
- Ler na íntegra, na F3, os ⭐ da seção 2 e as obras 2610.12601, 2612.05231 e 2609.20218, e decidir se TextualRL entra como baseline de H2.
- Manter este arquivo vivo: toda obra que inspirar decisão de desenho entra aqui com o "como nos ajuda".
