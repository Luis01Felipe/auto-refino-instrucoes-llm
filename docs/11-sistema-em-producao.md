# 11 — Sistema em Produção com Aprendizado Contínuo

> **Status:** teoria e roadmap (camada B de [10](10-visao-e-escopo.md)). Nada aqui é resultado. A parte testável no artigo é o estudo exploratório H11 com usuários simulados; a validação com usuários reais é trabalho futuro.

## 1. Objetivo

O artigo base aprende a partir de **datasets estáticos com gabarito**. O objetivo desta camada é descrever como o mesmo loop vira um sistema em produção que **aprende o tempo todo com o comportamento dos usuários** e se corrige sozinho, mantendo as garantias do artigo: nada é promovido sem passar por um gate, e tudo pode ser desfeito.

A mudança de fundo é que, em produção, não existe gabarito limpo. Existe um fluxo de interações com sinais de qualidade ruidosos, atrasados e enviesados pelo próprio sistema. O desenho abaixo existe para lidar com esses três problemas.

## 2. Fontes de sinal

| Sinal | Exemplos | Atraso | Ruído | Viés típico |
|---|---|---|---|---|
| Explícito | Joinha, nota, correção escrita pelo usuário, aprovação de um revisor humano | Baixo | Médio | Só uma minoria avalia; quem avalia tende a estar insatisfeito |
| Implícito | Reformulação da pergunta, abandono, escalonamento para humano, edição da resposta, código aceito ou teste passando | Baixo | Alto | Ambíguo: reformular pode ser insatisfação ou só continuação |
| Resultado atrasado | Ticket reaberto, churn, inadimplência, decisão revertida em auditoria | Alto (dias a meses) | Baixo | Só existe para as ações que o sistema de fato tomou |

Evidência de que o sinal implícito é útil mas ruidoso: em logs de conversas reais (WildChat e LMSYS), o feedback dos usuários revela necessidades, mas usá-lo diretamente como sinal de treino dá resultados mistos (Liu et al., arXiv:2507.23158). Ao mesmo tempo, há trabalhos que extraem aprendizado útil do feedback implícito em interações implantadas (Chen et al., *Retrospective Learning from Interactions*, arXiv:2410.13852; Kleine Buening et al., *Aligning Language Models from User Interactions*, arXiv:2603.12273). Esses dois trabalhos ajustam **pesos**; aqui o alvo é o `LEARNING.md`.

## 3. Problemas que não existem no artigo base

1. **Rótulos ruidosos.** Uma camada de rotulagem converte sinais em rótulos com **confiança**. Só rótulos acima de um limiar entram no Treino. Uma amostra é auditada por humanos para medir a precisão da própria rotulagem.
2. **Laço de realimentação e viés de seleção.** O sistema só observa o resultado da resposta que deu (*bandit feedback*). Se só aprender com isso, reforça os próprios erros. Laços de realimentação são uma fonte clássica de dívida técnica em ML (Sculley et al., NeurIPS 2015), e as *Rules of ML* do Google tratam disso (regra 36, evitar laços de realimentação com atributos posicionais). Mitigação: uma pequena fração de tráfego para uma política alternativa, **registro da probabilidade** com que cada resposta foi escolhida e **avaliação contrafactual** por ponderação por propensão inversa (Joachims, Swaminathan e Schnabel, arXiv:1608.04468; Li et al., avaliação offline de bandits contextuais, arXiv:1003.5956).
3. **Rótulos atrasados.** São tratados como em [04](04-extensao-drift.md): o monitor de Data Drift age antes, e o de Concept Drift age quando o resultado chega.
4. **Envenenamento.** Usuários podem tentar ensinar regras erradas de propósito. Uma regra nova só é proposta com **suporte mínimo de N usuários distintos**, há limite de contribuição por usuário, e regras em domínios de risco (crédito, saúde, jurídico) exigem revisão humana antes do Commit.
5. **Privacidade.** O `LEARNING.md` guarda **regras agregadas, nunca casos**. Dados pessoais são removidos antes da Aprendiz, e o mesmo suporte mínimo impede que uma regra descreva uma única pessoa. Seguir a LGPD.
6. **Esquecimento.** Além da validação em janela deslizante, existe um **conjunto dourado fixo** de casos críticos que nenhuma versão pode regredir (análogo ao Teste Cego, mas usado como trava de produção).
7. **Estabilidade.** Há limite de frequência de promoções e de quantas regras mudam por versão (a região de confiança textual de [06 §3](06-perguntas-e-hipoteses.md)).

## 4. Arquitetura proposta

```mermaid
flowchart TD
    subgraph Servico ["1. Serviço em produção"]
        Usuario(["Usuários"])
        Exec["LLM Executora<br/>+ LEARNING.md estável"]
        Log[("Log de interações<br/>(entrada, resposta, versão,<br/>probabilidade de escolha)")]
        Usuario -->|"Pergunta / tarefa"| Exec
        Exec -->|"Resposta"| Usuario
        Exec --> Log
        Usuario -->|"Sinais explícitos e implícitos"| Log
    end

    subgraph Rotulagem ["2. Rotulagem e armazenamento"]
        Sinais["Extrator de sinais<br/>(rótulo + confiança)"]
        Filtro{"Confiança alta, suporte<br/>mínimo e sem dados pessoais?"}
        Store[("Feedback Store<br/>(janela deslizante no tempo)")]
        Atrasado[("Resultados atrasados")]
        Auditoria["Auditoria humana amostral<br/>(precisão da rotulagem)"]
        Log --> Sinais --> Filtro
        Filtro -->|"Sim"| Store
        Filtro -->|"Não"| Descarte(["Descarta / quarentena"])
        Atrasado --> Store
        Sinais -.-> Auditoria
    end

    subgraph Loop ["3. Loop de refino (o do artigo)"]
        Splits["Splits por tempo:<br/>Treino (antigo) / Validação (recente)<br/>+ Conjunto dourado fixo"]
        Refino["Aprendiz + Tools + Poda<br/>(feedback só do Treino — D1)"]
        GateOff{"Gate offline:<br/>melhora na validação recente<br/>e não regride no dourado?"}
        Store --> Splits --> Refino --> GateOff
        GateOff -->|"Não"| Refino
    end

    subgraph Promocao ["4. Promoção segura"]
        Risco{"Regra em domínio de risco?"}
        Humano["Revisão humana"]
        Shadow["Shadow mode<br/>(roda em paralelo, sem responder)"]
        Canario["Canário / teste A-B<br/>(fração do tráfego)"]
        GateOn{"Gate online:<br/>métrica de negócio e guardrails<br/>(avaliação contrafactual)"}
        Promove["Commit: nova versão estável"]
        Volta["Rollback automático"]
        GateOff -->|"Sim"| Risco
        Risco -->|"Sim"| Humano --> Shadow
        Risco -->|"Não"| Shadow
        Shadow --> Canario --> GateOn
        GateOn -->|"Sim"| Promove --> Exec
        GateOn -->|"Não"| Volta --> Exec
    end

    Monitor{"Monitor de drift<br/>(dados e conceito)"}
    Log --> Monitor
    Monitor -->|"Drift detectado"| Splits
```

## 5. Roadmap de maturidade

| Nível | Capacidade | Pré-requisito |
|---|---|---|
| P0 | Refino offline sobre dataset (o artigo base) | F1–F6 |
| P1 | Refino em lote periódico com feedback **explícito**; promoção manual | P0 + Feedback Store + conjunto dourado |
| P2 | Adiciona sinais **implícitos** com rotulagem por confiança; shadow mode | P1 + auditoria da rotulagem |
| P3 | Canário automático, gate online e rollback automático | P2 + métricas de negócio definidas |
| P4 | Aprendizado contínuo com fração de exploração e avaliação contrafactual; perfis por segmento ou sazonais (ver [04](04-extensao-drift.md)) | P3 + log de propensões |

Princípios do *Rules of ML* do Google que guiam o roadmap: começar com métricas antes do modelo (regra 2), conhecer os requisitos de atualização do sistema (regra 8), detectar problemas antes de exportar um modelo (regra 9), vigiar falhas silenciosas (regra 10), medir o delta entre modelos (regra 24) e medir a diferença entre treino e serviço (regra 37). Aqui, "modelo" é a versão do `LEARNING.md`.

## 6. Como isso entra no artigo sem inflar o escopo

- **Seção de arquitetura proposta** com o diagrama acima e o roadmap, rotulada como proposta.
- **H11 (exploratória):** sobre o gerador sintético T1, usuários simulados geram feedback com ruído, atraso, viés de seleção e uma fração adversarial. Medir: (a) quanto do desempenho com gabarito limpo é recuperado; (b) robustez a envenenamento com e sem suporte mínimo; (c) viés com e sem fração de exploração. Entra na F6, com orçamento próprio e sem afetar a família confirmatória.
- **Validação com usuários reais:** trabalho futuro (candidato a um segundo artigo), com pré-registro próprio e revisão de privacidade.

## 7. Referências desta seção

Verificadas em 2026-12-16 e registradas em [09](09-referencias.md): Sculley et al. (NeurIPS 2015); Zinkevich, *Rules of Machine Learning* (Google for Developers); Joachims et al. (arXiv:1608.04468); Li et al. (arXiv:1003.5956; WSDM 2011); Liu et al. (arXiv:2507.23158); Chen et al. (arXiv:2410.13852); Kleine Buening et al. (arXiv:2603.12273).
