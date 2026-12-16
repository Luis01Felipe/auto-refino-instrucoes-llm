# 01 — Concepção do Artigo

## O Problema

Fine-Tuning é muito caro e complexo. RAG aumenta muito a janela de contexto e o consumo de tokens. As LLMs não possuem uma forma confiável de aprender um conteúdo e usá-lo em todos os casos como se tivessem feito um curso sobre aquele conteúdo.

## A Proposta

Desenvolver um sistema que permita o "treinamento" de uma LLM simulando um aprendizado de máquina auto-supervisionado por reforço: o modelo gera as respostas para os dados de treinamento e, caso esteja errado, se auto-retreina até encontrar a solução, refinando-se a cada interação.

Na prática, é uma arquitetura de **Otimização Automática de Prompts baseada em feedback** (*Textual Gradient Descent* / *Reflexion*) combinada com **Extração Simbólica de Regras** (o `LEARNING.md`). Em vez de atualizar os pesos neurais, atualiza-se a memória de trabalho/instruções do modelo por um ciclo iterativo de tentativa, erro e consolidação.

## O Objetivo

Criar um sistema de auto-aprendizagem em que a IA modifica as próprias instruções visando otimizar o desempenho de sua tarefa, a fim de suprir a necessidade de Fine-Tuning ou RAG usados apenas para entender padrões ou informações de um conjunto de dados. A hipótese é chegar a cerca de 80 a 90% do desempenho de um Fine-Tuning, custando uma fração dele, com ganho de modularidade (transferível para qualquer LLM) e redução da complexidade técnica.

## Componentes

| Componente | Papel |
|---|---|
| **Banco de Treino** | Extração de padrões pela LLM Aprendiz e fonte única do feedback por caso (D1) |
| **Banco de Validação** | Usado só pelo gate de Commit/Rollback, que recebe apenas o score agregado (D1) |
| **Banco de Teste Cego** | Isolado; nunca entra no loop. Só mede generalização no final |
| **Tools** | Análise de Dados, Predição e Execução de Código, usadas pela Aprendiz para descobrir padrões estatísticos |
| **LLM Aprendiz** | Extrai padrões e corrige falhas, gerando regras candidatas |
| **Compactação e Poda (GC)** | Mescla regras, elimina redundâncias, impõe limite de tamanho e estrutura fixa |
| **`LEARNING.md` versionado** | Versão candidata vs. versão estável |
| **LLM Executora** | Responde em lote usando o `LEARNING.md` candidato |
| **Validador Híbrido** | Scripts/métricas Python + LLM juíza de **modelo distinto** (evita *self-preference bias*) |
| **Score Gate** | Commit se o score global melhorou vs. a versão estável; senão Rollback |
| **Auditoria Final** | Executora com a versão estável campeã no Teste Cego, uma única vez; o resultado é reportado, não usado para ajustar |
| **Estratégia de produção** | `LEARNING.md` completo no system prompt, ou RAG só sobre as lições se não couber |

## Estrutura sugerida do `LEARNING.md`

```markdown
## Padrões Estatísticos Descobertos   (vindos das Tools)
## Heurísticas de Decisão
## Anti-padrões (O que NÃO fazer)
```

## Diagrama de Execução

> Atualizado em 2026-12-16 com a decisão **D1** (aprovada pelo Luis): o feedback por caso vem só do Treino, a Validação entrega apenas o score agregado ao gate e o Teste Cego é auditado uma única vez, sem voltar ao loop. Ver [07 §1](07-protocolo-experimental.md).

```mermaid
flowchart TD
    %% 1. Divisão de Dados
    subgraph Dados ["1. Divisão de Dados (Anti-Overfitting)"]
        direction LR
        DB_Treino[("Banco de Treino<br/>(Padrões + feedback por caso)")]
        DB_Val[("Banco de Validação<br/>(Só o gate: score agregado)")]
        DB_Cego[("Banco de Teste Cego<br/>(Selado — uma auditoria, nunca volta ao loop)")]
    end

    %% 2. Aprendizado e Consolidação
    subgraph Aprendizado ["2. Aprendizado e Consolidação de Memória"]
        Tools(["Tools:<br/>Análise de Dados / Predição / Código"])
        Sys1(["System Instructions"])
        LLM1["LLM Aprendiz<br/>(Extrai padrões e corrige falhas)"]
        Poda["Compactação e Poda (GC)<br/>Estrutura em: Padrões, Heurísticas e Anti-padrões"]
        Learning[("LEARNING.md (Versionado)<br/>Versão Candidata vs. Estável")]

        DB_Treino -->|"Envia dados"| LLM1
        Tools -->|"Usa ferramentas"| LLM1
        Sys1 -->|"Instrui"| LLM1
        LLM1 -->|"Gera / Atualiza regras"| Poda
        Poda -->|"Salva versão candidata"| Learning
    end

    %% 3. Loop de Validação Controlada
    subgraph Validacao ["3. Loop de Feedback (Treino) e Gate (Validação)"]
        LLM2_Tr["LLM Executora<br/>(Minibatch do Treino)"]
        LLM2_Val["LLM Executora<br/>(Lote de Validação)"]
        Validador["Validador Híbrido<br/>(Scripts/Métricas Python +<br/>LLM Juíza de família distinta)"]
        Feedback["Relatório de Erros por Caso<br/>(somente casos do Treino)"]
        ScoreGate{"Score global na Validação melhorou<br/>vs. estável? (teste pareado)"}
        Commit["Commit: Promove candidata<br/>a nova versão estável"]
        Rollback["Rollback: Descarta candidata<br/>e restaura versão estável"]
        GapGate{"Gap Treino − Validação<br/>acima do limite?"}
        MetaGate{"Atingiu meta ou<br/>esgotou orçamento?"}

        Learning -->|"Passa versão candidata"| LLM2_Tr
        Learning -->|"Passa versão candidata"| LLM2_Val
        DB_Treino -->|"Minibatch"| LLM2_Tr
        DB_Val -->|"Casos de validação"| LLM2_Val
        LLM2_Tr -->|"Respostas"| Validador
        LLM2_Val -->|"Respostas"| Validador
        Validador -->|"Erros por caso (Treino)"| Feedback
        Validador -->|"Só o score agregado (Validação)"| ScoreGate

        ScoreGate -->|"Sim (Sem regressão)"| Commit
        ScoreGate -->|"Não"| Rollback
        Rollback --> Feedback
        Commit --> GapGate
        GapGate -->|"Sim (Overfitting)"| Poda
        GapGate -->|"Não"| MetaGate
        MetaGate -->|"Não (Ainda há margem)"| Feedback
        Feedback -->|"Envia diagnóstico para corrigir"| LLM1
    end

    %% 4. Auditoria Final e Deploy
    subgraph Producao ["4. Auditoria Final e Estratégia de Produção"]
        LLM_Cego["Auditoria Final única<br/>(LLM Executora com versão estável)"]
        Relatorio["Resultado reportado como está<br/>(não ajusta o sistema; correção exige<br/>Teste Cego v2 da reserva selada)"]
        ContextGate{"LEARNING.md cabe com<br/>folga na janela de contexto?"}
        ProdDireto(["Produção Direta:<br/>System Prompt + LEARNING.md completo"])
        ProdRAG(["Produção Escalável (RAG):<br/>Recupera só lições relevantes por query"])

        MetaGate -->|"Sim (Pronto para auditoria)"| LLM_Cego
        Learning -->|"Versão estável campeã"| LLM_Cego
        DB_Cego -->|"Casos inéditos"| LLM_Cego
        LLM_Cego --> Relatorio
        Relatorio --> ContextGate
        ContextGate -->|"Sim (Enxuto)"| ProdDireto
        ContextGate -->|"Não (Muitas regras)"| ProdRAG
    end

    %% Estilização
    classDef db fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    classDef llm fill:#f3e5f5,stroke:#6a1b9a,stroke-width:2px,color:#4a148c
    classDef file fill:#fff8e1,stroke:#f57f17,stroke-width:2px,color:#e65100
    classDef gate fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f
    classDef prod fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20

    class DB_Treino,DB_Val,DB_Cego db
    class LLM1,LLM2_Tr,LLM2_Val,Validador,LLM_Cego llm
    class Learning file
    class ScoreGate,GapGate,MetaGate,ContextGate gate
    class ProdDireto,ProdRAG prod
```

Versão estendida com monitor de drift em produção: [04 — Extensão: Drift](04-extensao-drift.md).
