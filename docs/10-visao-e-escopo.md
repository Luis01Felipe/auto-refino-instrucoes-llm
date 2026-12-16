# 10 — Visão, Escopo e Cautelas

> Acordado com o Luis em 2026-12-16. Este documento diz **o que o projeto quer descobrir** e **o que fica fora da alegação principal**. Ler antes de propor qualquer mudança de escopo.

## 1. Objetivo do artigo: um mapa, não uma vitória geral

O artigo não tenta provar que o refino de `LEARNING.md` funciona em tudo. O objetivo é produzir um **mapa empírico de quando aprender pelo contexto substitui Fine-Tuning, RAG ou ML clássico, quando não substitui, e por quê**. Um resultado do tipo "aqui funciona, aqui não, e este é o mecanismo" é mais útil e mais respeitado do que uma vitória geral, e continua sendo uma contribuição mesmo com resultados mistos.

Consequência prática: as hipóteses de [06](06-perguntas-e-hipoteses.md) são testadas **por tipo de tarefa e por regime de dados**, e os casos de derrota entram no artigo com a mesma ênfase que os de vitória.

## 2. Por que a ideia vale a pena

- **A direção está validada pela literatura recente.** O mecanismo central (aprender regras em texto, testar contra dados reais e só aceitar o que melhora) já funciona em ACE, GEPA e TextualRL ([09](09-referencias.md), [REFERENCIAS.md](../REFERENCIAS.md) §2). Isso diz que a comunidade está olhando para isso agora; também diz que a ideia geral **não é nova** (ver [03](03-posicionamento-cientifico.md)).
- **Os diferenciais são reais e pouco explorados:** tools analíticas para descobrir padrões; gate estatístico com separação rígida treino/gate/teste (D1); comparação direta e com orçamento igual contra ML clássico, LoRA, RAG e otimizadores de prompt; portabilidade entre modelos; adaptação a drift.
- **Conhecimento legível e auditável.** O `LEARNING.md` pode ser lido, revisado e corrigido por uma pessoa, o que tem valor prático em normas, atendimento e código.

## 3. Cautelas registradas

| Cautela | Evidência | Como o projeto responde |
|---|---|---|
| "Substituir o Fine-Tuning" provavelmente **não** vale em todo caso | Spiegelhalter, Franke e Hutter ([2612.05231](https://arxiv.org/abs/2612.05231)): com cerca de 50 exemplos rotulados, LoRA supera ICL e GEPA em Qwen3 de 0,6B a 4B | H3 é medida por regime de dados; replicar o cenário deles na F4 |
| Em dados tabulares, o ML clássico costuma ganhar | Ding ([2609.20218](https://arxiv.org/abs/2609.20218)): modelo clássico vence a melhor configuração de LLM em ~86% dos casos tabulares | H8 já espera derrota com muitos dados; o interesse está no regime de poucos dados e na interpretabilidade |
| Risco de decorar a validação | Lumer et al. ([2610.12601](https://arxiv.org/abs/2610.12601)): parte do prompt vencedor do GEPA era gabarito memorizado | D1 (aprovada), gate estatístico (D2), várias seeds, Teste Cego selado |
| Drift invalida o que foi aprendido | Ver [04](04-extensao-drift.md) | Janela deslizante e H9; o estudo de "não decorar" e o de drift andam juntos |

Fontes da tabela verificadas no arXiv e catalogadas em [REFERENCIAS.md](../REFERENCIAS.md).

## 4. Programa de trabalho em camadas

O escopo confirmatório do artigo **não cresce**. Novas ambições entram como camadas separadas, cada uma com o seu status.

| Camada | O que é | Status no artigo |
|---|---|---|
| **A. Sistema base de autoaprendizado** | O loop sobre datasets (F1–F6) | **Confirmatório** (H1–H4) + exploratório (H5–H10) |
| **B. Sistema em produção que aprende continuamente** | Teoria, diagrama e roadmap de um sistema que aprende com o comportamento dos usuários, não só com datasets ([11](11-sistema-em-producao.md)) | **Extra, não prioritário.** Seção de aplicação/discussão que demonstra o impacto ("com o sistema pronto, você pode usá-lo assim nos seus sistemas em produção"). Fora das hipóteses e sem experimento próprio. Validação com usuários reais é trabalho futuro |
| **C. Biblioteca** | Núcleo empacotado; caminho natural é um otimizador compatível com o DSPy, que já tem público | F8, depois do artigo |
| **D. Skill de aprendizagem para agentes (Claude)** | O `LEARNING.md` é exatamente o formato que um agente consegue ler, aplicar e melhorar a cada sessão | F8; é o uso mais imediato dos resultados |

**Prioridade (decisão do Luis, 2026-12-16):** a camada A é a prioridade. A camada B é um extra demonstrativo no documento e não consome esforço da bateria de testes. Regra: nada das camadas B, C e D vira alegação confirmatória sem novo pré-registro.

## 5. Insumos a incorporar

- **Curso de Machine Learning do Google (Luis):** o Luis vai enviar a transcrição das dicas. Ao receber, registrar em `docs/insumos/curso-ml-google.md`, mapear cada dica para uma decisão (D*), hipótese (H*) ou componente do sistema, e marcar o que muda o protocolo. Referência relacionada já conferida: *Rules of Machine Learning* (Zinkevich, Google for Developers), usada em [11](11-sistema-em-producao.md).
