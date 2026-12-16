# 06 — Perguntas de Pesquisa, Formalização e Hipóteses

> **Status:** rascunho para revisão. As hipóteses só viram oficiais quando congeladas no pré-registro ([templates/preregistro.md](templates/preregistro.md)) com a tag git `prereg-v1`, **antes** de qualquer execução no Teste Cego.

## 1. Do objetivo às afirmações testáveis

O objetivo de longo prazo do projeto é ambicioso: reduzir a necessidade de Fine-Tuning e de boa parte dos sistemas de RAG usados para aplicar regras, normas e documentação. Um artigo respeitado **não pode afirmar isso de saída**; precisa transformar cada ambição em uma hipótese falseável, com critério numérico definido antes de ver os dados. A tabela abaixo é o contrato entre a ambição e o que o artigo pode, de fato, concluir.

| Ambição (linguagem do projeto) | Afirmação testável (linguagem do artigo) | Hipótese |
|---|---|---|
| "Substituir o Fine-Tuning" | Em tarefas cujo conhecimento é declarativo (regras/padrões de um dataset), o refino de `LEARNING.md` recupera uma fração pré-definida do ganho de um LoRA sobre o mesmo modelo base, a uma fração do custo de treino | H3 |
| "Acabar com a maior parte dos RAGs de regras/normas" | Em tarefas de aplicação de regras com corpus normativo compacto, o `LEARNING.md` destilado iguala ou supera RAG sobre os documentos, com menos tokens por consulta em produção | H4 |
| "Funciona com dados desestruturados" | O ganho sobre zero-shot se mantém em tarefas de texto livre (classificação, aplicação de normas, extração) | H1 (estratificada por tipo de dado) |
| "Aprendizado de máquina para LLM, via prompt" | O loop é uma otimização de política no espaço de texto com sinal de recompensa externo; seus componentes (tools, rollback, poda, população de candidatas) têm efeito mensurável por ablação | H5–H7 |
| "Reduzir o uso de modelos de ML" | Em regime de poucos dados, a proposta é não-inferior ao melhor modelo clássico; com muitos dados, quantificamos o gap (esperado: GBDT vence) | H8 |
| "Modular / transferível entre LLMs" | Um `LEARNING.md` aprendido com o modelo A mantém a maior parte do ganho quando executado pelo modelo B | H6 |

**Fora de escopo (declarado como limitação):** RAG sobre corpora grandes e dinâmicos de fatos (busca em milhões de documentos), ajuste de estilo/voz, destilação para latência mínima, tarefas cujo conhecimento não é compressível em regras legíveis. Ver [02 — riscos, item E](02-pontos-fortes-e-riscos.md).

## 2. Perguntas de pesquisa (RQ)

- **RQ1 — Eficácia.** O refino iterativo de um `LEARNING.md` melhora o desempenho de uma LLM congelada em dados não vistos, em tarefas tabulares e de texto desestruturado?
- **RQ2 — Comparação.** Como a proposta se compara, em desempenho e custo, a (a) ICL few-/many-shot, (b) RAG, (c) otimizadores de prompt/contexto do estado da arte (GEPA, MIPROv2, ACE, TextGrad), (d) Fine-Tuning LoRA e (e) modelos clássicos de ML?
- **RQ3 — Mecanismo.** Quais componentes explicam o ganho: tools analíticas, gate de Commit/Rollback, poda (GC), população de candidatas, limite de edição por iteração?
- **RQ4 — Portabilidade.** O conhecimento em `LEARNING.md` é transferível entre modelos de fornecedores e tamanhos diferentes?
- **RQ5 — Não-estacionariedade.** Sob drift (sudden/recurring), a proposta recupera desempenho com menos exemplos e menos custo que re-treinar? (estudo secundário, ver [04](04-extensao-drift.md))

## 3. Formalização: "aprendizado por reforço via prompt"

Para o artigo ser levado a sério, a analogia com RL precisa ser **formal e honesta**.

- **Política.** Uma LLM congelada $M$ condicionada a um contexto textual $L$ (o `LEARNING.md`) define a política $\pi_L(y \mid x) = M(y \mid s, L, x)$, onde $s$ é o system prompt fixo. Os "parâmetros" treináveis são o texto $L$, não os pesos.
- **Recompensa.** $R(x, \hat{y}, y^\*) \in [0,1]$ é dada pelo Validador híbrido (métrica determinística; LLM juíza de outra família só onde código não resolve).
- **Objetivo.** $\max_L \; \mathbb{E}_{(x,y^\*) \sim \mathcal{D}}\,[R(x, \pi_L(x), y^\*)]$ sujeito a $|L| \le B$ tokens (orçamento imposto pela Poda).
- **Operador de atualização.** A LLM Aprendiz é um operador estocástico $L' \sim U(L, \mathcal{F}, \mathcal{T})$ que recebe feedback textual $\mathcal{F}$ (erros agregados de um minibatch) e resultados de tools $\mathcal{T}$. O feedback textual faz o papel de um "gradiente" (como em ProTeGi/TextGrad) e a comparação entre várias candidatas de um mesmo lote faz o papel da *vantagem relativa* do GRPO (como em Training-Free GRPO).
- **Aceitação.** O gate Commit/Rollback é uma regra de aceitação gulosa: $L_{t+1} = L'$ se $\hat{J}_{val}(L') > \hat{J}_{val}(L_t) + \delta$, senão $L_{t+1} = L_t$. Com uma candidata por iteração, é uma estratégia evolutiva (1+1); com $k$ candidatas, (1+$k$).
- **Região de confiança textual.** Propomos limitar a distância de edição entre $L_t$ e $L'$ (nº máximo de regras alteradas por iteração). É o análogo textual do *clipping* do PPO e um hiperparâmetro de "taxa de aprendizado" testável (ablação).

**O que dizer no artigo, sem exagero:** isto é otimização de caixa-preta em espaço discreto de texto, guiada por recompensa — próximo de RL em espírito (recompensa, exploração, melhoria de política), **sem** gradiente nem atribuição de crédito temporal. Reflexion chama isso de *verbal reinforcement learning*; Training-Free GRPO, de otimização de política no espaço de contexto. Usar esses termos com citação, não como novidade nossa.

**Onde está a contribuição (a ser confirmada contra o related work em [03](03-posicionamento-cientifico.md)):** (i) extração de regras guiada por tools analíticas (estatística, ML, código) para dados tabulares **e** desestruturados; (ii) gate estatístico de Commit/Rollback com separação rígida feedback/validação/teste; (iii) avaliação frente a frente com ML clássico, LoRA, RAG e APO, sob o mesmo orçamento, em vários modelos e fornecedores; (iv) portabilidade do artefato entre modelos; (v) adaptação a drift.

## 4. Hipóteses

Notação: $S(\cdot)$ é a métrica primária no **Teste Cego**; ZS = zero-shot com o mesmo modelo executor; todas as comparações são pareadas (mesmos casos, mesmo modelo). Limiares abaixo são **propostas** para o pré-registro; podem ser ajustados com base no piloto (Fase 3), nunca depois de ver o Teste Cego.

### Família confirmatória (correção de Holm-Bonferroni, α = 0,05)

- **H1 — Eficácia.** $S(\text{Proposta}) > S(\text{ZS})$. Suportada se a diferença pareada for significativa e o IC95% excluir 0 em pelo menos 2/3 das tarefas, reportada separadamente para tabular e texto desestruturado.
- **H2 — Frente ao estado da arte em otimização de contexto.** Com o **mesmo orçamento** de chamadas/tokens de otimização, a Proposta é não-inferior ao melhor entre GEPA, MIPROv2 e ACE (margem de não-inferioridade δ = 2 p.p.), e superior nas tarefas tabulares (onde as tools devem importar).
- **H3 — Frente ao Fine-Tuning.** Em modelos open-weight (pré-requisito para LoRA), definimos a **fração de ganho recuperada** $\text{PGR} = \dfrac{S(\text{Proposta}) - S(\text{ZS})}{S(\text{LoRA}) - S(\text{ZS})}$. Suportada se o limite inferior do IC95% (bootstrap) de PGR for ≥ 0,8, com custo de treino da Proposta ≤ 25% do LoRA (em USD, ver [07 §6](07-protocolo-experimental.md)). Se $S(\text{LoRA}) \le S(\text{ZS})$, PGR é indefinido e reportamos as diferenças brutas.
- **H4 — Frente ao RAG em regras/normas.** Em tarefas de aplicação de regras com corpus normativo, a Proposta é não-inferior ao melhor RAG sobre os documentos (δ = 2 p.p.) usando ≤ 50% dos tokens de entrada por consulta em produção.

### Família exploratória (reportada com IC, sem alegação confirmatória)

- **H5 — Tools.** Remover as tools reduz $S$ nas tarefas tabulares mais do que nas de texto (interação tipo de dado × tools).
- **H6 — Portabilidade.** $\text{Retenção}_{A \to B} = \dfrac{S_B(L_A) - S_B(\text{ZS})}{S_B(L_B) - S_B(\text{ZS})} \ge 0,9$.
- **H7 — Anti-regressão.** Sem Rollback e sem Poda: maior taxa de regressão (casos certos em $L_{t}$ e errados em $L_{t+1}$), maior $|L|$ e menor $S$ final.
- **H8 — ML clássico.** Curva de aprendizado em $n_{treino} \in \{50, 100, 250, 500, 1000, \text{todos}\}$: não-inferioridade ao melhor modelo clássico para $n \le 250$; gap quantificado para $n$ maior. Comparação obrigatória com uma árvore de decisão / conjunto de regras **com o mesmo orçamento de regras** do `LEARNING.md` (se uma árvore rasa empatar, a LLM não está agregando na tarefa).
- **H9 — Drift.** Após drift súbito, a Proposta com janela deslizante recupera $S$ pré-drift com menos exemplos novos e menor custo que re-treinar o LoRA; sem janela, o Rollback trava (ver [04](04-extensao-drift.md)).
- **H10 — Fidelidade das regras.** Remover/alterar uma regra específica do `LEARNING.md` muda as respostas dos casos que ela cobre mais do que as dos demais (teste de intervenção causal sobre o artefato interpretável).
- **H11 — Aprendizado com usuários simulados (camada B, [11](11-sistema-em-producao.md)).** Com feedback ruidoso, atrasado, enviesado e parcialmente adversarial sobre o T1, o loop recupera a maior parte do desempenho obtido com gabarito limpo; suporte mínimo por regra reduz o efeito do envenenamento; uma fração de exploração reduz o viés de seleção.

## 5. Resultados que refutariam a proposta (e que serão publicados)

- Many-shot ICL com o mesmo modelo, ao mesmo custo de produção, empata ou vence → o `LEARNING.md` não agrega além de colocar exemplos no contexto.
- Uma árvore rasa com o mesmo orçamento de regras empata nas tarefas tabulares → a LLM não agrega na extração de regras.
- GEPA/ACE vencem com o mesmo orçamento → a contribuição se reduz a engenharia; reposicionar o artigo como estudo empírico comparativo.
- PGR < 0,5 → não há base para falar em "substituir Fine-Tuning" nem com ressalvas.

Resultados negativos fazem parte do artigo. Esta seção existe para impedir que o projeto ajuste a narrativa depois de ver os dados.
