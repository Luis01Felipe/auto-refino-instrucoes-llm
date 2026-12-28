# 07 — Protocolo Experimental

> **Status:** rascunho para revisão. Itens marcados **[a confirmar na Fase 1]** dependem de checagem de licença, contaminação ou orçamento.

## 1. Decisões de desenho que protegem a validade

### D1 — Separação feedback / gate / teste (aprovada pelo Luis em 2026-12-16; diagrama de [01](01-concepcao.md) atualizado)

No diagrama atual ([01](01-concepcao.md)), o relatório de erros da **Validação** volta para a LLM Aprendiz, e o mesmo banco decide o Commit/Rollback. Isso transforma a Validação em dado de treino e superestima o score do gate (*overfitting adaptativo do holdout*, Dwork et al., 2015). Além disso, o caminho "Não generalizou no Teste Cego → aumentar Poda" usa o resultado do Teste Cego para mudar o sistema, o que vaza o teste por decisão, mesmo sem vazar casos.

Regra adotada:

| Banco | Quem vê | O que sai dele |
|---|---|---|
| **Treino** | Aprendiz (casos, erros por caso, tools) | Minibatches: a Executora roda no treino e os erros por caso viram o feedback textual |
| **Validação** | Somente o gate | Um **escalar** (score global) e, no máximo, agregados por classe. Nenhum caso individual chega à Aprendiz |
| **Teste Cego** | Ninguém até a auditoria | Uma avaliação por configuração pré-registrada. O resultado é **reportado, nunca usado para ajustar** |

O teste de overfitting dentro do loop passa a ser o **gap treino − validação**. Se o Teste Cego revelar overfitting, isso é um resultado; qualquer correção posterior exige um novo Teste Cego (reserva selada separada, ver §2.3) e é reportada como tal.

### D2 — Gate estatístico, não só numérico

`decide()` hoje promove se `score_candidata > score_estável + margem`. Com validação finita, diferenças pequenas são ruído e o gate acaba "aprendendo" o ruído da validação. Na Fase 2: gate com teste pareado (bootstrap pareado ou McNemar) sobre os casos da validação, margem mínima $\delta$ calibrada no piloto, e registro do **número de consultas ao gate** (quanto mais consultas, maior o risco de overfitting adaptativo; reportar).

#### Refinamento proposto para D2 (2026-12-28, **aguarda aprovação do Luis**)

**Problema.** Um critério único de "melhorou" trata mal dois casos:

- **Compactação neutra é rejeitada.** Uma Poda que mantém a nota e reduz o arquivo empata, e empate é Rollback. Isso trava também a poda acionada pelo gap treino − validação.
- **Regra rara é invisível e regressão concentrada passa.** No McNemar exato unilateral, sem nenhum caso quebrado, são necessários 5 casos corrigidos para p < 0,05 (p = 0,031; com 4, p = 0,063). Na direção oposta, 50 casos corrigidos contra 30 quebrados passam (p = 0,016), mesmo que os 30 sejam da mesma classe crítica.

**Regra proposta.** O critério depende do tipo de edição, declarado antes da avaliação:

| Edição | Critério para Commit |
|---|---|
| Adiciona ou altera regras | **Superioridade** no teste pareado, com a margem mínima de D2 |
| Só remove ou compacta (o arquivo precisa ficar menor em tokens) | **Não-inferioridade**: o limite inferior do IC da diferença fica acima de −δ_poda |
| Qualquer uma | **Veto** se houver regressão acima do limite em classe ou grupo de casos **protegido**, definido antes do run |

**Cuidados.**

1. **Perdas pequenas se acumulam.** Várias podas seguidas, cada uma dentro da margem, podem somar uma perda grande. Por isso a não-inferioridade é medida contra a **melhor versão já aceita por superioridade**, e não contra a última estável.
2. **A margem precisa caber no tamanho da Validação.** Em uma poda de fato neutra que muda 6% das respostas (valor ilustrativo; aproximação normal, 5% unilateral), a chance de aprovação é de cerca de 36% com 1.000 casos e δ = 1 p.p., e de 83% com δ = 2 p.p. δ_poda e o tamanho mínimo da Validação saem do piloto (F3).
3. **Regras raras entram em lotes pequenos e coesos,** para somar casos suficientes sem esconder uma regra ruim entre as boas.
4. **O veto não chega à Aprendiz.** Ela continua recebendo só Commit ou Rollback (D1). O veto só vale para grupos com um número mínimo de casos, senão reage a ruído.
5. **Drift.** O grupo protegido evita que a janela deslizante apague casos raros, mas seus gabaritos também envelhecem e precisam de revisão quando houver concept drift.

**Como testar.** No T1 sintético, injetar uma regra rara correta, uma compactação neutra e uma regra que melhora a média, mas quebra uma classe protegida. Comparar o critério único com o proposto em rejeições indevidas e regressões aceitas.

### D3 — Orçamento igual

Toda comparação entre métodos de otimização (Proposta, GEPA, MIPROv2, ACE, TextGrad) usa o **mesmo orçamento** de chamadas e tokens de otimização, e o mesmo modelo executor. Baselines de ML recebem o mesmo orçamento de busca de hiperparâmetros (mesmo nº de trials, mesma validação). Reportar curvas desempenho × custo (fronteira de Pareto), não só o ponto final.

### D4 — Juíza independente e calibrada

A LLM juíza é sempre de **família diferente** da Executora e da Aprendiz. Antes de usar, calibrar contra rótulo humano em ≥ 200 itens por tarefa (concordância por κ de Cohen; meta κ ≥ 0,7). Se a métrica puder ser determinística, ela é determinística.

## 2. Dados

### 2.1 Critérios de inclusão (todos obrigatórios)

1. Pares **entrada → saída** com gabarito confiável.
2. **Licença** que permite pesquisa e redistribuição dos splits derivados (CC0, CC BY, ODbL, MIT, Apache, domínio público). Excluídos: licença "Unknown"/"Other" no Kaggle e dados de competição com regras restritivas.
3. **Risco de contaminação** avaliado (§2.4).
4. Métrica primária computável por código.
5. Tamanho que permita Teste Cego com poder estatístico (§5.4); alvo ≥ 1.000 casos no teste.
6. Data card preenchido ([templates/data-card.md](templates/data-card.md)).

### 2.2 Portfólio candidato

O portfólio cobre os tipos de dado da tese (tabular, texto livre, normas) e inclui um controle sintético sem contaminação.

| ID | Tarefa | Tipo | Fonte / licença | Papel no artigo |
|---|---|---|---|---|
| T1 | Gerador próprio com **regras conhecidas** (tabular e renderização em texto livre) | Sintético | Nosso (MIT) | Controle livre de contaminação; mede **recuperação de regras** (precisão/recall das regras escritas vs. verdadeiras); permite injetar drift |
| T2a | Bank Marketing (UCI #222; 45.211 linhas, 16 atributos, alvo `y`) | Tabular | CC BY 4.0 (verificado) | Tabular real clássico; contaminação provável → checar |
| T2b | ACS Income via `folktables`, ano de pesquisa recente | Tabular | Dados públicos do US Census; licença do pacote **[a confirmar]** | Tabular real de baixa contaminação (Bordt et al. não acharam memorização em ACS Income) |
| T3 | Banking77 (10.003 treino / 3.080 teste, 77 intenções) | Texto desestruturado | CC BY 4.0 (verificado) | Atendimento ao cliente; muitas classes finas |
| T4 | RuleArena (bagagem aérea, transações NBA, impostos; ACL 2025) | Regras/normas | Licença do repositório **[a confirmar]** | Teste direto de H4 (Proposta vs. RAG sobre o regulamento) |
| T5 | Subconjunto de tarefas do LegalBench (aplicação de regra jurídica) | Texto/normas | Licença **por tarefa** **[a confirmar]** | Segundo domínio normativo |
| T6 | Extração texto livre → JSON (ex.: CUAD) | Desestruturado → estruturado | **[a confirmar]** | Opcional; testa saída estruturada |

Extensões possíveis depois do núcleo: τ-bench (políticas de atendimento em ambiente agêntico) e tarefas de código. Ficam fora da bateria principal para não multiplicar o custo antes de haver sinal.

### 2.3 Splits

- Splits **fixos**, estratificados, gerados uma vez com seed registrada; arquivos com hash SHA-256 versionado no repositório.
- Proporção padrão: Treino 60% / Validação 20% / Teste Cego 20%, respeitando splits oficiais quando existirem (ex.: o teste oficial do Banking77 vira o Teste Cego).
- **Reserva selada**: 10% adicionais separados como "Teste Cego v2", só usado se for preciso corrigir algo depois da auditoria (D1).
- O carregador do Teste Cego exige uma flag explícita de auditoria e a existência da tag `prereg-v1`; qualquer leitura fica no log.

### 2.4 Contaminação

- Tabular: rodar os testes de memorização de Bordt et al. (header, row completion, feature completion; pacote `tabmemcheck`) em cada modelo executor. Resultado positivo não exclui o dataset, mas obriga a reportar e a comparar com uma versão perturbada (renomear colunas, reescalar valores).
- Texto: sonda de completamento de trechos do teste e comparação de desempenho entre o split original e uma versão parafraseada.
- T1 sintético é o controle: se a Proposta só funcionar em datasets possivelmente memorizados, isso aparece.

## 3. Modelos

### 3.1 Papéis

| Papel | Restrição |
|---|---|
| Aprendiz | Pode ser igual à Executora (auto-aprendizagem) ou maior (professor → aluno) |
| Executora | O modelo avaliado; usado por todos os métodos da comparação |
| Juíza | Família diferente da Executora e da Aprendiz |

### 3.2 Matriz candidata

| Modelo | Fornecedor | Classe | Pesos abertos | Uso |
|---|---|---|---|---|
| Qwen3-4B-Instruct-2507 | Alibaba/Qwen | Pequeno (4B) | Sim | **Obrigatório para H3** (LoRA exige pesos) e para reprodutibilidade |
| Segundo open-weight de outra família, 4–9B **[a escolher na Fase 1]** | — | Pequeno | Sim | Replica H3 em outra família |
| Gemini 4 Hydrogen | Google | Rápido/eficiente (lançado em 12/11/2026; contexto de 1M; US$ 1,50 / 7,50 por Mtok entrada/saída) | Não | Executora proprietária; contexto de 1M torna o baseline many-shot especialmente forte |
| Claude Haiku 5.5 | Anthropic | Rápido/eficiente | Não | Executora proprietária; juíza quando a Executora não for Anthropic |

"Hydrogen" foi confirmado como o **Gemini 4 Hydrogen**, o modelo rápido da família Gemini 4 do Google, posicionado abaixo dos modelos de fronteira (Carbon e Argon). Registrar o ID exato e a data de cada modelo de API em todo run: modelos de API mudam sem aviso, e isso é uma ameaça à reprodutibilidade (§7).

### 3.3 Desenho entre modelos

- **Principal:** Aprendiz = Executora (cada modelo aprende sozinho).
- **Professor → aluno:** Aprendiz grande, Executora pequena (Qwen3-4B), contra LoRA no mesmo Qwen3-4B. É o cenário de maior interesse prático para "substituir Fine-Tuning".
- **Transferência (H6):** matriz $L_A$ executado por $B$ para todos os pares A, B.

## 4. Baselines

### 4.1 Por família

| Família | Métodos | Observação |
|---|---|---|
| LLM sem otimização | Zero-shot; few-shot aleatório; few-shot por similaridade (kNN de embeddings); **many-shot ICL** (até o limite de contexto) | Many-shot é o rival mais direto do `LEARNING.md` (Agarwal et al., 2024) |
| RAG | RAG sobre casos de treino; RAG sobre os documentos de regras (T4/T5), com retriever e chunking ajustados na validação | Para H4 |
| Otimização de prompt/contexto | GEPA e MIPROv2 (implementações do DSPy); ACE (código oficial); TextGrad; OPRO/ProTeGi se o orçamento permitir | Mesmo orçamento (D3). Reflexion atua por episódio no teste, então entra como discussão, não como baseline direto |
| Fine-Tuning de pesos | LoRA/QLoRA SFT no mesmo open-weight; **opcional:** GRPO com recompensa verificável | GRPO responde à pergunta "RL nos pesos vs. RL via prompt", como no GEPA |
| ML supervisionado (tabular) | Regressão logística/linear; árvore de decisão rasa e conjunto de regras com **orçamento de regras igual** ao do `LEARNING.md`; Random Forest; GBDT (LightGBM ou XGBoost, ajustado); TabPFN (regime de poucos dados); MLP | A árvore rasa é o controle de interpretabilidade |
| ML supervisionado (texto) | TF-IDF + regressão logística; encoder ajustado (classe BERT/DeBERTa); kNN em embeddings | — |

### 4.2 Não supervisionado e reforço: onde entram de verdade

- **Não supervisionado** não gera rótulos para comparar com o gabarito, então não é competidor direto em tarefas supervisionadas. Entra como (a) **tool da Aprendiz** (clusterização para descobrir segmentos e regras, PCA, detecção de outliers), (b) **monitor de drift** (KS, PSI, MMD; ver [04](04-extensao-drift.md)) e (c) baseline se uma tarefa de anomalia entrar no portfólio.
- **RL clássico** só cabe em tarefas sequenciais (ambientes agênticos como τ-bench). Na bateria principal, a comparação com RL é o **GRPO nos pesos** do mesmo modelo, que é a pergunta cientificamente relevante.

## 5. Métricas e estatística

### 5.1 Desempenho
Métrica primária por tarefa (acurácia ou F1-macro em classificação, MAE em regressão, exact match / F1 de campos em extração), sempre no Teste Cego. Secundárias: calibração quando houver probabilidade, recuperação de regras (T1), taxa de regressão entre versões.

### 5.2 Custo e eficiência
- Otimização: tokens de entrada/saída por papel, nº de chamadas, USD (preço de tabela na data do run), tempo de parede.
- Fine-Tuning: horas de GPU, tipo de GPU, USD (preço de nuvem na data), energia estimada.
- Produção: tokens de entrada por consulta (system + `LEARNING.md` + caso), latência p50/p95, USD por 1.000 consultas.
- Artefato: tamanho do `LEARNING.md` (tokens, nº de regras) por iteração.

### 5.3 Repetições e aleatoriedade
- **≥ 5 execuções independentes** do loop completo por (método, modelo, tarefa), variando a seed de amostragem de minibatches e a ordem dos casos. Temperatura e demais parâmetros fixos e registrados.
- Ruído de avaliação: reavaliar 3 vezes um subconjunto do teste com a mesma versão para medir a variância da própria API.

### 5.4 Testes
- **Dentro de uma tarefa:** diferenças pareadas por caso; bootstrap pareado hierárquico (reamostra execuções e casos; 10.000 reamostras) para IC95%; McNemar para comparações binárias de uma execução.
- **Entre tarefas:** Wilcoxon pareado para dois métodos; Friedman + pós-teste de Nemenyi com diagrama de diferença crítica para vários métodos (Demšar, 2006).
- **Múltiplas comparações:** Holm-Bonferroni na família confirmatória (H1–H4).
- **Tamanho de efeito** sempre reportado (diferença absoluta em p.p. com IC), não só p-valor.
- **Poder:** usar a variância do piloto para calcular o tamanho de teste que detecta 3 p.p. com poder de 0,8; registrar no pré-registro.

## 6. Comparação de custo entre API e GPU

Custos são convertidos para **USD na data do experimento**: tokens × preço de tabela do fornecedor; GPU-hora × preço de nuvem sob demanda de uma instância equivalente. As duas tabelas de preço ficam versionadas no repositório com a data. A análise de custo total inclui um ponto de equilíbrio: a partir de quantas consultas em produção o custo extra por consulta do `LEARNING.md` supera o custo de treino economizado.

## 7. Ameaças à validade

| Tipo | Ameaça | Mitigação |
|---|---|---|
| Interna | Overfitting adaptativo da validação pelo gate | D1, D2, contagem de consultas ao gate, Teste Cego selado |
| Interna | Assimetria de esforço entre a Proposta e os baselines | D3 (orçamento igual), mesmo esforço de ajuste, código dos baselines oficial |
| Interna | Viés da juíza (*self-preference*) | D4: família distinta, calibração com humanos |
| Construto | Acurácia como proxy de "aprendizado" | Recuperação de regras no sintético, fidelidade das regras (H10), regressões |
| Externa | Poucos domínios; idioma predominantemente inglês | Portfólio diverso; reportar limites; opcionalmente uma tarefa em PT-BR |
| Externa | Modelos de API mudam sem aviso | IDs e datas registrados; resultados principais replicados em open-weight |
| Conclusão | Muitas comparações, pouco poder | Família confirmatória pequena, Holm, análise de poder |
| Contaminação | Dataset memorizado infla o resultado | §2.4 e o controle sintético T1 |

## 8. Reprodutibilidade

- **Pré-registro:** hipóteses, métricas, limiares, splits e análise congelados em [templates/preregistro.md](templates/preregistro.md) e marcados com a tag `prereg-v1` antes da bateria principal. Desvios posteriores são listados numa seção "Desvios do pré-registro" do artigo.
- **Configuração:** cada experimento é um arquivo de configuração versionado (dataset, split hash, modelos e IDs, hiperparâmetros, orçamento, seeds); o hash da configuração identifica o run.
- **Prompts versionados:** todo system prompt da Aprendiz, Executora, Juíza e Poda fica no repositório; o hash do prompt é logado em cada chamada.
- **Log completo:** toda chamada de LLM vira uma linha JSONL (modelo, parâmetros, hash do prompt, tokens, latência, resposta) com cache para replay sem custo.
- **Artefatos:** todas as versões de `LEARNING.md` de cada run, com diff e decisão do gate.
- **Publicação:** código no GitHub; splits, logs, artefatos e resultados num repositório de dataset no Hugging Face; checklist de reprodutibilidade estilo NeurIPS no apêndice.
