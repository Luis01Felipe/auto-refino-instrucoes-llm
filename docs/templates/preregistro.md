# Pré-registro — Auto Refino de Instruções para LLMs

> **Status:** RASCUNHO. Congelar ao fim da Fase 3 (piloto), com commit e tag `prereg-v1`, **antes** de qualquer avaliação no Teste Cego. Depois da tag, este arquivo não muda; alterações viram a seção "Desvios do pré-registro" do artigo.

## 1. Hipóteses confirmatórias
Copiar de [06 §4](../06-perguntas-e-hipoteses.md), com os limiares finais:
- H1:
- H2: δ de não-inferioridade =
- H3: limiar de PGR = ; teto de custo relativo =
- H4: δ = ; teto de tokens por consulta =

## 2. Tarefas, splits e métricas
| Tarefa | Hash dos splits | Métrica primária | n do Teste Cego |
|---|---|---|---|

## 3. Modelos (IDs exatos e data)
| Papel | Modelo | ID / snapshot | Data |
|---|---|---|---|

## 4. Métodos e orçamento
- Orçamento de otimização por método (chamadas, tokens):
- Busca de hiperparâmetros dos baselines (nº de trials):
- Hiperparâmetros do loop congelados no piloto (iterações, minibatch, B, k, margem do gate, limite de edição):

## 5. Análise
- Nº de execuções por célula:
- Teste por tarefa: bootstrap pareado hierárquico (10.000 reamostras), IC95%
- Teste entre tarefas: Wilcoxon / Friedman + Nemenyi
- Correção: Holm-Bonferroni sobre H1–H4, α = 0,05
- Análise de poder (variância do piloto → n necessário):

## 6. Critérios de exclusão de runs
- (ex.: falha de API acima de X% das chamadas → rerun com mesma seed, registrado)

## 7. Assinatura
- Commit:
- Tag: `prereg-v1`
- Data:
