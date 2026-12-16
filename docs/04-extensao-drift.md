# 04 — Extensão: Data Drift e Concept Drift

ML tradicional e Fine-Tuning assumem um mundo **estacionário**. Quando a distribuição muda, o modelo perde poder preditivo. Um `LEARNING.md` esquecido em produção também sofre drift. Incorporar detecção de drift transforma o sistema de "treino único mais barato" em **aprendizado contínuo em ciclo fechado**.

## Conceitos

- **Data Drift / Covariate Shift:** muda $P(X)$, a distribuição das entradas.
- **Concept Drift:** muda $P(Y \mid X)$, a regra que liga entrada e saída.

## Melhorias na arquitetura

### A. Vigiar a entrada (Data Drift) antes de saber o resultado
Em muitos domínios o gabarito chega dias ou meses depois (crédito, diagnóstico, churn). A Tool de Análise de Dados roda periodicamente sobre a produção comparando $P(X)_{produção}$ com o Banco de Treino e alerta quando o `LEARNING.md` entra em região desconhecida.

### B. A armadilha do Rollback sob Concept Drift (crítico)
Se $P(Y \mid X)$ mudou, o Banco de Validação antigo tem **gabaritos obsoletos**. A regra nova e correta piora no banco antigo e o Rollback bloqueia a evolução.
**Solução:** **janela deslizante** (ou peso maior a casos recentes) na validação; ao detectar concept drift, aposentar dados antigos.

### C. Tratamento por tipo de drift

| Tipo | Fine-Tuning | Proposta |
|---|---|---|
| **Sudden** (nova lei, fraude nova) | Coletar milhares de casos e retreinar | A Poda arquiva a regra conflitante e escreve a nova em minutos |
| **Gradual / Incremental** (mudança lenta, desgaste de sensor) | Retreino periódico | Tools recalculam médias, percentis e limiares e atualizam só os números das heurísticas |
| **Recurring** (Black Friday, sazonalidade, safra) | Esquecimento catastrófico | Versões/perfis sazonais (ex.: `LEARNING_sazonal.md` ou seções condicionais) reativados quando o padrão volta |

### D. Proteger a Tool de Predição
A Tool de Predição (XGBoost, regressão etc.) também degrada com drift, e a LLM pode confiar cegamente nela. Quando o Validador detectar queda ligada à Tool, o `LEARNING.md` registra um aviso temporal (ex.: *"a Tool de Predição subestima risco para o perfil X desde [data]; aplicar fator de correção ou priorizar heurística Y"*) e dispara o retreino da Tool.

## Fluxo do monitor em produção

```mermaid
flowchart TD
    Prod(["Produção<br/>(System Prompt + LEARNING.md estável)"])
    DataMon{"Monitor de Data Drift<br/>P(X) produção vs. treino"}
    Alerta["Alerta: região desconhecida"]
    Resultados[("Resultados reais<br/>(chegam com atraso)")]
    ConceptMon{"Monitor de Concept Drift<br/>P(Y|X): desempenho caiu?"}
    Janela["Atualiza janela deslizante<br/>(Treino/Validação recentes)"]
    Loop["Reativa loop:<br/>LLM Aprendiz + Tools"]
    Poda["Poda regras obsoletas /<br/>arquiva perfis sazonais"]
    Nova[("Nova versão estável<br/>do LEARNING.md")]
    ToolWarn["Aviso temporal no LEARNING.md +<br/>gatilho de retreino da Tool de Predição"]

    Prod --> DataMon
    DataMon -->|"Sim"| Alerta
    Prod --> Resultados --> ConceptMon
    ConceptMon -->|"Sim"| Janela --> Loop --> Poda --> Nova --> Prod
    ConceptMon -->|"Queda ligada à Tool"| ToolWarn --> Loop
```

> Este diagrama resume a extensão proposta na fase de concepção; ainda precisa ser integrado ao diagrama principal de [01 — Concepção](01-concepcao.md).

## Experimento de drift (para o artigo)

Simular **Sudden Drift** e **Recurring Drift** é relativamente simples em código. A hipótese a provar:
1. Um modelo estático (ou com Fine-Tuning único) despenca quando o drift acontece.
2. Fine-Tuning contínuo é caro e lento.
3. A proposta detecta a mudança, poda regras velhas, se adapta com poucos exemplos novos e mantém legível *o que mudou no mundo*.
