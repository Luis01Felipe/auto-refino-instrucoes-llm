# 12 — Roadmap em instruções exatas: índice

> **Status:** proposta para revisão do Luis (2026-12-16). Só a [seção 1](01-fundacao-e-arquitetura.md) está escrita. As demais seções serão escritas uma de cada vez, depois que a anterior for revisada.
>
> **Relação com os outros documentos:** este roadmap **operacionaliza** o plano de [08](../08-plano-de-execucao.md) (fases F0–F8 e gates), o protocolo de [07](../07-protocolo-experimental.md) e as hipóteses de [06](../06-perguntas-e-hipoteses.md). Ele não muda nenhuma hipótese, decisão ou gate. Onde este roadmap diverge do plano ou do código atual, a divergência está listada no §6 abaixo para o Luis decidir.

## 1. Para que serve

O objetivo é que **qualquer pessoa ou IA** consiga executar o projeto do início ao artigo **sem adivinhar nada**, no espírito do *Exact Instructions Challenge*: se um passo puder ser lido de dois jeitos, alguém vai ler do jeito errado. Por isso cada passo diz exatamente o que entra, o que fazer, o que sai, como saber que terminou e por que ele existe.

Num artigo científico isso tem uma segunda função: cada passo deixa um rastro (arquivo, commit, log, hash) que permite a um revisor refazer o caminho e conferir que nenhum resultado foi ajustado depois de visto.

## 2. Como ler e executar

### 2.1 Formato de cada passo

Todo passo, em todas as seções, segue este molde. Um passo sem algum destes campos está incompleto.

```markdown
### Passo S.N — Título no imperativo

- **Objetivo:** uma frase com o resultado do passo.
- **Depende de:** passos que precisam estar prontos antes.
- **Entradas:** arquivos, dados, decisões ou credenciais necessários.
- **Faça exatamente:** lista numerada de ações, com comandos e conteúdo de arquivo.
- **Saída:** arquivos criados ou alterados (caminho exato).
- **Pronto quando:** comando(s) de verificação e o resultado esperado, literal.
- **Por quê:** a razão científica ou de engenharia.
- **Não faça:** os erros previsíveis de quem segue o passo ao pé da letra.
- **Commit:** a mensagem exata do commit (PT-BR, imperativo).
```

### 2.2 Regras para quem executa

1. **Ordem.** Execute as seções na ordem numérica e os passos na ordem dentro da seção. Só pule um passo se o próprio passo disser que é opcional.
2. **"Pronto quando" é obrigatório.** Rode a verificação de cada passo e confira o resultado esperado literalmente. Se não bater, pare: não siga para o próximo passo com um passo vermelho.
3. **Ambiguidade = parar.** Se um passo puder ser lido de dois jeitos, não escolha sozinho: registre a dúvida na seção "Pontos para revisão" da seção e pergunte ao Luis. Depois de respondida, corrija o texto do passo para que a dúvida não volte.
4. **Um passo, um commit.** Cada passo termina com o commit indicado. Isso permite reverter um passo sem perder os outros.
5. **Branch e PR.** Nunca commitar na `main`. Toda seção é entregue por pull request para revisão do Luis ([CLAUDE.md](../../CLAUDE.md)).
6. **Integridade científica vem antes do cronograma.** As regras de [CLAUDE.md](../../CLAUDE.md) (Teste Cego sagrado, pré-registro, resultados negativos publicados, nada de número sem run) valem em todos os passos, mesmo quando o passo não as repete.
7. **Decisões pendentes não são assumidas.** Um passo marcado com ⏸ depende de uma decisão que o Luis ainda não aprovou. O passo descreve as alternativas e a recomendação; a implementação só acontece depois da aprovação.

### 2.3 Legenda

| Marca | Significado |
|---|---|
| 👤 | Gate que exige aprovação explícita do Luis (como em [08](../08-plano-de-execucao.md)) |
| 🔒 | Passo que protege um invariante científico (Teste Cego, D1, pré-registro, orçamento) |
| ⏸ | Depende de decisão pendente (D2, D3, D4, TextualRL, segundo open-weight, teto de orçamento) |
| 💲 | Passo que gasta dinheiro (chamadas de API pagas ou GPU) |

## 3. Glossário: termo do projeto → identificador no código

Documentação em PT-BR, código em inglês ([CLAUDE.md](../../CLAUDE.md)). Esta tabela é a única fonte da tradução; não invente sinônimos.

| Termo (docs) | Identificador (código) | Definição curta |
|---|---|---|
| Banco de Treino | `Split.TRAIN` | Fonte única do feedback por caso para a Aprendiz (D1) |
| Banco de Validação | `Split.VALIDATION` | Usado só pelo gate; a Aprendiz não vê casos dele (D1) |
| Teste Cego | `Split.BLIND_TEST` | Selado; uma auditoria por configuração pré-registrada |
| Reserva selada (Teste Cego v2) | `Split.SEALED_RESERVE` | Só usada se for preciso corrigir algo depois da auditoria |
| Cofre do Teste Cego | `BlindTestVault` | Porta que só abre o Teste Cego com um `AuditTicket` |
| Entrada do caso (o que a LLM vê) | `TaskInput` | Texto e atributos; nunca contém o gabarito |
| Gabarito | `GoldLabel` | Resposta esperada; nunca vai para a Executora |
| Caso rotulado | `LabeledCase` | `TaskInput` + `GoldLabel` + partição |
| `LEARNING.md` | `LearningDocument` | Conjunto de regras em três seções fixas |
| Regra | `Rule` | Uma linha do `LEARNING.md`, com `rule_id` estável |
| Versão | `LearningVersion` | Versão imutável; `version_id` = SHA-256 do conteúdo canônico |
| Versão vazia / zero-shot | versão `v0` (documento sem regras) | Primeira versão estável de todo run |
| Versão estável / candidata | `stable` / `candidate` | A que está valendo / a proposta em avaliação |
| LLM Aprendiz | `Learner` | Propõe o novo `LEARNING.md` |
| LLM Executora | `Executor` | Responde aos casos usando o `LEARNING.md` |
| Validador híbrido | `Scorer` | Métrica em Python e, só se necessário, LLM juíza |
| LLM Juíza | `Judge` (dentro de um `Scorer`) | Família distinta da Executora e da Aprendiz (D4) |
| Compactação e Poda (GC) | `Pruner` | Mantém o `LEARNING.md` dentro do orçamento de tamanho |
| Score Gate / Commit / Rollback | `GatePolicy`, `GateDecision.COMMIT` / `ROLLBACK` | Decide se a candidata vira estável |
| Relatório de erros por caso | `TrainFeedback` | Canal 1 de D1: só casos do Treino |
| Avaliação na Validação | `ValidationEvaluation` | Canal 2 de D1: só o gate recebe |
| Orçamento / gasto | `Budget` / `Usage` | Chamadas, tokens e USD por papel (D3) |
| Papel | `Role` | `LEARNER`, `EXECUTOR`, `JUDGE`, `PRUNER` |
| Evento do run | `RunEvent` | Linha do log JSONL (seção 2) |

## 4. Índice completo das seções

Antes de escrever este índice, levantei tudo o que o artigo precisa para sustentar a tese com método científico: um sistema que funcione, dados limpos e selados, baselines justos, estatística pré-registrada, rastreabilidade de cada número e um artigo escrito a partir dos logs. As seções abaixo cobrem isso na ordem em que o trabalho realmente depende um do outro (não na ordem dos capítulos do artigo).

Cada seção indica a fase de [08](../08-plano-de-execucao.md) que ela realiza.

### Bloco I — Fundação (antes e durante a F1)

**1. Fundação e arquitetura do sistema** ✍️ *escrita* — [01-fundacao-e-arquitetura.md](01-fundacao-e-arquitetura.md)
Ambiente, ferramentas de qualidade (ruff, mypy estrito, pytest, pre-commit, CI), estrutura de pastas, regra de dependência entre camadas imposta por teste, modelo de domínio, portas, esqueleto de uma iteração com adapters falsos e os primeiros ADRs. Torna D1 e a trava do Teste Cego **estruturais** (impostas por tipos e testes, não por disciplina).
*Fase:* pré-requisito de F1 e F2. *Gate:* CI verde e revisão do Luis.

**2. Infraestrutura de experimento: configuração, identidade do run, logs e custos**
Arquivo de configuração TOML versionado; `run_id` = hash da configuração + commit + hashes dos prompts e dos splits; logger JSONL de eventos e de toda chamada de LLM; cache em disco para replay sem custo; contabilidade de tokens e USD por papel; tabela de preços versionada com data; seeds; layout de `runs/`; CLI (raiz de composição).
*Fase:* F1/F2 (antecipada, porque as sondas de contaminação da F1 já chamam LLM). *Gate:* um run falso gravado e reproduzido bit a bit a partir do cache.

**3. Dados reais: licenças, data cards, carregadores e splits selados** 🔒
Para T2a, T2b, T3, T4, T5 (e T6 opcional): conferir licença na fonte e registrar o texto; preencher o data card; baixar com checksum; converter para o formato canônico de `LabeledCase`; gerar splits com seed (60/20/20 + 10% de reserva selada, respeitando splits oficiais); salvar hashes; implementar `TrainValidationSource` e o `BlindTestVault` (exige `AuditTicket`, tag `prereg-v1` e registra cada acesso).
*Fase:* F1. *Decisões pendentes:* licenças de folktables, RuleArena, LegalBench e CUAD.

**4. Gerador sintético T1 com regras conhecidas e drift**
Especificação formal das regras verdadeiras; geração tabular e renderização em texto livre; controle de ruído de rótulo; injeção de drift súbito, gradual e recorrente; métrica de recuperação de regras (precisão e recall das regras escritas contra as verdadeiras).
*Fase:* F1. *Usado em:* H1, H7, H9, H10 e no teste ponta a ponta da F2.

**5. Modelos e fornecedores** ⏸
Escolha documentada do segundo open-weight (critérios: família distinta do Qwen, 4–9B, licença, suporte a LoRA); IDs exatos e datas de Qwen3-4B-Instruct-2507, Gemini 4 Hydrogen e Claude Haiku 5.5 conferidos na documentação oficial; matriz de papéis (Aprendiz, Executora, Juíza) respeitando a regra de família distinta; parâmetros de amostragem fixos.
*Fase:* F1. *Decisão pendente:* segundo open-weight.

**6. Adapters de LLM** 💲
Um adapter por fornecedor (Anthropic, Google, servidor local compatível com OpenAI para os open-weight), seguindo a documentação oficial mais recente de cada SDK; retries com backoff; limite de taxa; saída estruturada; captura de uso (tokens) para o `UsageMeter`; decorator de cache e de log; testes de contrato com fakes e testes reais marcados `llm`.
*Fase:* F1/F2.

**7. Sondas de contaminação** 💲
`tabmemcheck` (header, row completion, feature completion) por dataset tabular × Executora; sondas de completamento e de paráfrase para texto; versões perturbadas quando houver sinal; resultado registrado no data card.
*Fase:* F1.

**8. Estimativa de custo e teto de orçamento** 👤 ⏸
Planilha versionada: tarefas × métodos × executoras × seeds × chamadas por run × tokens por chamada × preço; GPU-hora do LoRA; margem de segurança; proposta de teto e de plano B (cortes pré-definidos de [08](../08-plano-de-execucao.md)).
*Fase:* **gate de saída da F1** (data cards e orçamento aprovados pelo Luis).

### Bloco II — Núcleo do sistema (F2)

**9. Formato do `LEARNING.md`, Poda (GC) e região de confiança**
Gramática canônica do arquivo (três seções fixas, regras com ID); parser e renderizador; contagem de tokens; `Pruner` com orçamento $B$; distância de edição entre versões em número de regras (região de confiança textual); diff legível salvo em cada versão.

**10. Executora e Validador híbrido** ⏸
Prompts versionados da Executora; parsing robusto da resposta; métricas determinísticas por tarefa (acurácia, F1-macro, MAE, exact match/F1 de campos); a LLM juíza só onde código não resolve, com o protocolo de calibração contra rótulo humano (D4).
*Decisão pendente:* D4.

**11. LLM Aprendiz e Tools em sandbox**
Prompt da Aprendiz; formato do relatório de erros (só Treino); Tools de análise de dados, predição e execução de código em sandbox isolada (sem rede, com limite de tempo e memória, recebendo apenas dados do Treino); registro de cada chamada de tool.

**12. Gate de Commit/Rollback, gap gate e critérios de parada** 🔒 ⏸
Política do gate (D2: teste pareado com bootstrap ou McNemar, margem calibrada no piloto); contagem de consultas ao gate; gap treino − validação; população de $k$ candidatas; critérios de parada (meta, orçamento, paciência).
*Decisão pendente:* D2.

**13. Loop completo e teste ponta a ponta no T1**
Orquestração de todas as peças; janela deslizante da validação (para drift); retomada de um run interrompido; um run completo no T1 com modelo pequeno reproduzido a partir do cache.
*Fase:* **gate de saída da F2** (`pytest` verde e run reproduzível).

### Bloco III — Piloto e pré-registro (F3)

**14. Piloto, calibração, análise de poder e pré-registro** 👤 💲
T1 + um dataset real, um modelo, só Treino e Validação; calibração dos hiperparâmetros do loop apenas na validação; medição de variância entre execuções; análise de poder; calibração da juíza onde houver; preenchimento de [templates/preregistro.md](../templates/preregistro.md); commit e tag `prereg-v1`.
*Fase:* **gate de saída da F3** (Luis aprova o pré-registro).

### Bloco IV — Comparação e bateria (F4–F6)

**15. Baselines** 💲 ⏸
ML clássico (com árvore rasa de orçamento de regras igual), ICL zero/few/many-shot, RAG sobre casos e sobre documentos, GEPA e MIPROv2 (DSPy), ACE, TextGrad, LoRA/QLoRA, GRPO opcional; orçamento igual (D3); reprodução de números publicados para sanidade.
*Fase:* F4. *Decisões pendentes:* D3; TextualRL como baseline de H2.

**16. Bateria principal confirmatória e auditoria do Teste Cego** 🔒 💲
Matriz completa com ≥ 5 seeds; agendamento e retomada; critérios de exclusão pré-registrados para reexecução; auditoria única no Teste Cego por configuração, com `AuditTicket`.
*Fase:* F5.

**17. Análise estatística e relatório de resultados**
Scripts de análise escritos e congelados **antes** de abrir o Teste Cego; bootstrap pareado hierárquico; Holm-Bonferroni em H1–H4; Wilcoxon, Friedman + Nemenyi; PGR com IC; relatório com desvios do pré-registro.
*Fase:* F5.

**18. Ablações e estudos secundários (H5–H10, drift)**
Ablações (sem tools, sem rollback, sem poda, $k$, sem região de confiança); transferência entre modelos; curva de aprendizado contra ML; fidelidade das regras por intervenção; drift súbito e recorrente. Tudo rotulado como exploratório.
*Fase:* F6.

### Bloco V — Publicação (F7)

**19. Reprodutibilidade e release**
Tag do código; splits, logs, artefatos e resultados num repositório de dataset no Hugging Face; replay de qualquer número a partir do cache; checklist de reprodutibilidade estilo NeurIPS.

**20. Escrita do artigo** 👤
Estrutura LaTeX; cada número do texto gerado por script a partir dos resultados (nada digitado à mão); figuras por script; limitações e desvios do pré-registro; revisão interna; escolha de venue com prazos conferidos na data; aprovação do Luis para o arXiv.

### Apêndices (fora do núcleo confirmatório)

- **A. Sistema em produção (camada B):** ponte para [11](../11-sistema-em-producao.md); sem passos de execução, porque é extra demonstrativo e não consome a bateria ([10](../10-visao-e-escopo.md)). Os docs 10 e 11 estão no PR #3, ainda aberto.
- **B. Biblioteca e skill (camadas C e D):** F8, só depois do artigo.

## 5. Dependências entre seções

```mermaid
flowchart LR
    S1["1 Fundação"] --> S2["2 Infra de experimento"]
    S1 --> S3["3 Dados reais"]
    S1 --> S4["4 Sintético T1"]
    S2 --> S6["6 Adapters de LLM"]
    S5["5 Modelos"] --> S6
    S3 --> S7["7 Contaminação"]
    S6 --> S7
    S3 --> S8["8 Orçamento 👤"]
    S4 --> S8
    S5 --> S8
    S7 --> S8
    S8 --> S9["9 LEARNING.md e Poda"]
    S8 --> S10["10 Executora e Validador"]
    S8 --> S11["11 Aprendiz e Tools"]
    S9 --> S12["12 Gate"]
    S10 --> S12
    S11 --> S12
    S12 --> S13["13 Loop e ponta a ponta"]
    S13 --> S14["14 Piloto e pré-registro 👤"]
    S14 --> S15["15 Baselines"]
    S15 --> S16["16 Bateria + auditoria"]
    S16 --> S17["17 Análise"]
    S17 --> S18["18 Ablações e drift"]
    S17 --> S19["19 Release"]
    S18 --> S19
    S19 --> S20["20 Artigo 👤"]
```

## 6. Divergências encontradas (para o Luis decidir)

Ao planejar, encontrei pontos onde o plano ou o código atual não se encaixam perfeitamente. Nenhum foi resolvido por conta própria além do que a seção 1 propõe para revisão.

| # | Onde | O que diverge | Proposta |
|---|---|---|---|
| 1 | [08](../08-plano-de-execucao.md) F1 × F2 | A F1 (dados) vem antes da F2 (engenharia), mas a F1 já precisa de código: splits com trava, gerador T1 e sondas de contaminação, que chamam LLMs | Manter fases e gates de [08](../08-plano-de-execucao.md); só antecipar a engenharia mínima (seções 1, 2 e 6) para dentro da F1. Atualizar [08](../08-plano-de-execucao.md) depois que o Luis aprovar |
| 2 | `domain/ports.py` atual | `DatasetSource.load(Split.BLIND_TEST)` abre o Teste Cego sem flag de auditoria, contra a regra 4 do [CLAUDE.md](../../CLAUDE.md) | Seção 1: a fonte do loop não tem método para o Teste Cego; só o `BlindTestVault`, com `AuditTicket`, o abre |
| 3 | `domain/ports.py` atual | `Executor.answer(learning, case)` recebe o `Case` inteiro, que inclui `expected`. O gabarito pode vazar para o prompt por descuido | Seção 1: a Executora recebe só `TaskInput`, que não tem campo de gabarito |
| 4 | `domain/ports.py` atual | `Learner.propose` recebe um `ValidationReport`, o que contradiz D1 já no nome | Seção 1: a Aprendiz recebe `TrainFeedback`, que recusa casos fora do Treino |
| 5 | `domain/score_gate.py` atual | Sem versão estável, a primeira candidata é promovida **sem comparação**; nada garante que ela supera o zero-shot | Seção 1: todo run começa com a versão vazia `v0` (zero-shot) como estável, e o gate sempre compara |
| 6 | `domain/models.py` atual | `global_score` de uma avaliação vazia devolve 0,0 em silêncio | Seção 1: levanta `EmptyEvaluationError` |
| 7 | Diagrama de [01](../01-concepcao.md) | No diagrama, a **candidata** roda no minibatch do Treino para gerar o feedback; no padrão ProTeGi/GEPA, o feedback é sobre a versão **estável** e a Aprendiz recebe só "a última candidata foi rejeitada" | Decidir na seção 13; as portas da seção 1 suportam os dois. Ver ponto P1 da seção 1 |
| 8 | [07 §1](../07-protocolo-experimental.md) D1 | A tabela diz que a Validação entrega "no máximo, agregados por classe", mas também que só o gate a vê | Seção 1 adota a leitura estrita: da Validação, a Aprendiz recebe só a decisão Commit/Rollback. Ver ponto P2 |
| 9 | [04](../04-extensao-drift.md) | O fluxo de drift ainda não foi integrado ao diagrama principal | Seção 18 |

## 7. Decisões pendentes que este roadmap não assume

| Decisão | Onde está | Seções afetadas | Como o roadmap lida até a aprovação |
|---|---|---|---|
| D2 — gate estatístico pareado | [07 §1](../07-protocolo-experimental.md) | 12, 14 | A porta `GatePolicy` aceita qualquer política; a implementação atual (`ThresholdGate`) fica até a aprovação |
| D3 — orçamento igual | [07 §1](../07-protocolo-experimental.md) | 2, 8, 15 | `Usage` e `Budget` por papel existem desde a seção 1; a regra de igualdade só é aplicada na seção 15 |
| D4 — juíza de família distinta, κ ≥ 0,7 | [07 §1](../07-protocolo-experimental.md) | 10, 14 | O `Scorer` funciona sem juíza; a juíza só entra onde a métrica não é computável por código |
| TextualRL como baseline de H2 | [REFERENCIAS.md](../../REFERENCIAS.md) | 15 | Listado como candidato, não implementado |
| Segundo modelo open-weight | [07 §3.2](../07-protocolo-experimental.md) | 5, 6, 15 | Critérios na seção 5; escolha do Luis |
| Teto de orçamento | [08](../08-plano-de-execucao.md) F1 | 8 | Proposta na seção 8, gate 👤 |
| Licenças pendentes (folktables, RuleArena, LegalBench, CUAD, Qwen3) | [07 §2.2](../07-protocolo-experimental.md) | 3, 5 | Nenhum desses entra em experimento antes do data card aprovado |
