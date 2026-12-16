# Auto Refino de Instruções para LLMs

> Repositório do artigo científico sobre um sistema de **auto-aprendizagem por refino de instruções**: em vez de ajustar pesos (Fine-Tuning) ou inflar o contexto com recuperação (RAG), a LLM aprende refinando um arquivo de lições versionado, o `LEARNING.md`.

## O Problema

Fine-Tuning é caro e complexo. RAG aumenta muito a janela de contexto e o consumo de tokens. E as LLMs não têm uma forma confiável de aprender um conteúdo e aplicá-lo a todos os casos, como se tivessem feito um curso sobre ele.

## A Proposta

Um sistema que simula um aprendizado de máquina auto-supervisionado por reforço: o modelo gera respostas para os dados de treino e, quando erra, se auto-corrige até encontrar a solução, refinando suas instruções a cada iteração.

## O Objetivo

Criar um sistema de auto-aprendizagem em que a IA modifica as próprias instruções para otimizar o desempenho na tarefa, suprindo a necessidade de Fine-Tuning ou RAG quando estes seriam usados apenas para capturar padrões ou informações de um conjunto de dados. A hipótese central é recuperar a maior parte do ganho de um Fine-Tuning (critério numérico pré-registrado em [06 — H3](docs/06-perguntas-e-hipoteses.md)) a uma fração do custo, com ganho de interpretabilidade, menor complexidade técnica e um artefato potencialmente transferível entre LLMs (H6). Essas são hipóteses a testar, não resultados.

## Arquitetura em uma frase

LLM Aprendiz (com Tools de análise de dados, predição e código) → Compactação/Poda (GC) → `LEARNING.md` versionado → LLM Executora + Validador Híbrido (Python + LLM juíza de modelo distinto) → Commit/Rollback por score global → auditoria no Teste Cego → produção direta ou RAG de lições. Detalhes e diagrama em [docs/01-concepcao.md](docs/01-concepcao.md).

## Documentação

| Documento | Conteúdo |
|---|---|
| [01 — Concepção](docs/01-concepcao.md) | Problema, proposta, objetivo e diagrama de execução (Mermaid) |
| [02 — Pontos fortes e riscos](docs/02-pontos-fortes-e-riscos.md) | Análise crítica da arquitetura e mitigações |
| [03 — Posicionamento científico](docs/03-posicionamento-cientifico.md) | Related work, diferenciais, metodologia (baselines, ablação, métricas) e venues |
| [04 — Extensão: Drift](docs/04-extensao-drift.md) | Data/Concept Drift, janela deslizante, tipos de drift e monitor em produção |
| [05 — Roadmap](docs/05-roadmap.md) | Checklist das fases do projeto |
| [06 — Perguntas e hipóteses](docs/06-perguntas-e-hipoteses.md) | Perguntas de pesquisa, formalização do "RL via prompt" e hipóteses falseáveis |
| [07 — Protocolo experimental](docs/07-protocolo-experimental.md) | Dados, modelos, baselines, métricas, estatística, ameaças à validade e reprodutibilidade |
| [08 — Plano de execução](docs/08-plano-de-execucao.md) | Fases F0–F8 com entregáveis e gates de saída |
| [09 — Referências](docs/09-referencias.md) | Referências conferidas na fonte |
| [10 — Visão e escopo](docs/10-visao-e-escopo.md) | Objetivo do artigo como mapa de onde funciona, cautelas, camadas (artigo, produção, lib, skill) |
| [11 — Sistema em produção](docs/11-sistema-em-producao.md) | Teoria, diagrama e roadmap de um sistema que aprende continuamente com os usuários |
| [Templates](docs/templates/) | Data card e pré-registro |

## Estrutura do repositório

```
.
├── CLAUDE.md          # Contexto e convenções para agentes de IA
├── docs/              # Concepção, análise, posicionamento científico e drift
├── src/auto_refino/   # Esqueleto do experimento (arquitetura hexagonal)
│   ├── domain/        # Entidades e portas (sem dependências externas)
│   ├── application/   # Casos de uso (orquestram o loop de refino)
│   └── adapters/      # Implementações concretas (LLMs, tools, persistência)
└── tests/
```

## Referências originais

- [Diagrama no Mermaid Live](https://mermaid.live/edit#pako:eNqFV11uG0cSvkphjAAUQlH8F0UEDhiJYbygvFrK8UM0RlCcqRl13NPNdPcwkmwDe4i9gJGHwA9-MvYEvMmeZNE9PxwOSYdPMz3dX1VXffVV8Z0XyJC8sRdx-Udwj8rAqytf-QIA4JtvoNOCK7ZmevOnhJDgCkOpi886XcYKV_fZKtz53qHd0JgIw07_uSYVMWOYiE98702BYX8hUxQYJgXMF9X1qx9-faWICXnX8L0fUAQONFv6bqnOnjemD0bh5i9rjgkWMOR2xwpDtfkv6RPfO3lTA3yNfAftNXIWZhAZ5M8aQwlCApdyZXfgb6k2dAjrkuKaa6QNgV3OsF5oyS3a__79HxCpCBBIGIUF-g4midA-VkLfbcFkpUiE7MmCEFxKoWXp7l4WqpvvfO9vjlt_rynZfFEMa_l4JSXXjTvfcw9jd5eJ2HzkTNM2rWdwoyhkGdgZXG6-hCyWvvfmpIp1-6g7Fur2URtK4IXQRqUu2bq-dT6_7tz53nx-XTpeyTIr0woEgVSKxQQR8nvUdT7dyBDvfO9SJisMTH5dcsvQmF2eONSpdcSkCoGSMdzk2E34iVK1-awNC9BactwtLNfszAmVYCK2HJhPJ4uXL17OWkkIjdekNJMCQ5nZsu_Wh0sUIQvRIKx1C6babD6uiRcsOEh9OD19_t73pmLNEEJXfd57F6q9jOVbf9YIESmFCQmDB7fbpOS7s4SwQ7vse75rRgrhDCYmRc6eEBTFKoO2Qa3HPj90i3yNsM7vHhR3d6byyB0nf68F87wAKyVqOWyULSrco3-2LUBH_iPHqQBwPF5QrEhb7-qJnV93cyZOHyhIjVSYUdFWuGUMcOk0YedYZimU6s73ymf4afN5qViYS8JtoNjK6LPrzSejHMduHs29FPCt-25N_iPdfH5C62AiQ-ISQqYNE0bW7d0GUtEMDb3zPfcMMy6XyDN9MeQQE-L3UsnUUa5IBuXU-973PlQRL2WSMJPVTsLMGG6UTOSattlzmFbBKqmlksg77i0k50sM3t75XvE4hivSASqDNUQCZSNry_FvUK_JYH7niW0mLIWEjA2XA_o9zQJP9av9SBTm3jg2L4ijsernlHCqlHTlHpAyUme5KjUPY0UxhrYAYb2lU5GPQ5qQ18ANan2sBubX3f3mtFPvAWqpQREyfeiEfc_3L0ivpDZWsjJu2v0lBw-ZaWWFjUtUzEhrhB89syXz6enzLe3qdy8_FALAEmjcUuLkIiu0E2sjI9fXTr600Wr8K6WlZW6mNoDCsNip_fuSW4f45pws0r3Pbve5YNEhZu34MGEiRLjffIQEVUyJs34IvFjbFWyGsdh8sd1EwgoV5p2Lqbrg7itgvwWTNGRGKobwIxPIgeCKVlw-7mnfjZJhmkvfwXO226HZfIqZExa3P5si9pQvG2t8rwaSlcSOJEIgk71yrYtUPvflJTsjQcr2EJnCkhIHKmRlcKqX7cRNXzMSdoawftj2U5kl8-kkdc1OZe3nDDRLVpxFLECVsydzX1MCa3xClZdWWDVd99y2CnooPK82-ACXdgbJ3I8kjxEEwm8oiLvwBtnJvcvYsF8xRUbakWibBHCLmN0ln5Ss8q4MfAs7hmWy4mT2piwLtZjMaqhTHSB3SYHGYjI7yfAXFKQrq4B68wW4nd_sTKWI0xqFIQ0rqeD3lNRjYeUrReJK_EZJYXJ-Y8Gak5zhjk5fUcjXNf5AgMmKNn8eO57P3fnpS5dGJjafrFl91Ga-5mq_wsj67SqfKipgUUseHiRnqcKRVJu_EOKC5vmofmBQ2jd1y5JMHUvaHWFjNfZT8ZCaTFa37Pr6uUzYrlNm20VWHeX5xWR2XJGm2rDtnfL1gKPWVxRBuISIcT5-Rr2oG4VNbZR8S-NnncFwELTz19M_WGjux93VQzOQXKrxs3bYP8fOHhrnSQ4X9WgQDUq4IXaWF3gUro-d_ijYg4sYpwIvikbUKfGiwXnUOT-KR8NBp93ew4ttOHO8gPoUlHhBtzMaLI_ijUZt6kd7eCslwyJ8o2hAFyVel87DXvcoXmc5oG67miiHuf0D0cwafrOom3C5u9E2oaadJJpll2-W5cJ5UttdFK8N6O6nsoc3C41oVjjerPIwrnA7O7zlbjOnoQuJ1_RixUJvbFRKTS8hlaB99d7Zw75n7ikh3xuD7ykK04fTENXbUxca3_PFB6_prVD8ImVSQCiZxvfeOEKuyX30xu-8B2_cH41ao3a_MzzvjYbdQa_Tb3qP3rh73mkNBue9zsXwYtDuDXsfmt6Tg-u0Lvrt3vB8eDEaDi_6vd7ww_8B9a3MKA)
- [Conversa de concepção no Google AI Studio](https://aistudio.google.com/app/prompts?state=%7B%22ids%22:%5B%221F8G_rNPFe0zEsC-I52UXFc7Q1BINKli-%22%5D,%22action%22:%22open%22,%22userId%22:%22116464057599012383848%22,%22resourceKeys%22:%7B%7D%7D&usp=sharing)

## Status

Fase F0 concluída (fundamentos científicos). Próxima: F1 (dados, modelos e orçamento). O código em `src/` é apenas um esqueleto das portas do domínio; nenhum experimento foi executado ainda.
