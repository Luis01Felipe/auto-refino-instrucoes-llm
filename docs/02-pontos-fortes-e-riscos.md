# 02 — Pontos Fortes e Riscos

## Pontos fortes

- **Tools na fase de aprendizado.** LLMs são fracas em contas de cabeça e em achar padrões estatísticos em tabelas cruas, mas são boas escrevendo código que encontra esses padrões e traduzindo os resultados em regras legíveis.
- **Interpretabilidade ("caixa branca").** O conhecimento fica em Markdown: dá para ler, auditar e editar manualmente. No Fine-Tuning, um erro em produção não tem explicação direta.
- **Custo e agilidade.** Sem GPU, sem dataset em formato especial, sem horas de treino. Atualizar um `.md` leva segundos e custa só tokens.
- **Ancoragem na realidade.** O loop é validado contra resultados reais (gabarito), não fica solto no vácuo.

## Riscos e mitigações

### A. Inchaço do `LEARNING.md`
Regras e exceções se acumulam; instruções longas causam *Lost in the Middle* e encarecem toda chamada em produção. Com milhares de lições, volta a precisar de RAG (sobre as lições).
**Mitigação:** etapa de Compactação/Poda (GC) com limite rígido de palavras ou regras; estrutura em blocos fixos; RAG de lições como fallback.

### B. Esquecimento catastrófico textual e regressão
Ao corrigir o caso B, a LLM pode apagar/alterar uma regra e quebrar os casos A e C.
**Mitigação:** tratar o `LEARNING.md` como código versionado; só promover a candidata se o **score global** no lote de validação subir (Commit/Rollback).

### C. Overfitting de prompt ("decoreba")
A LLM pode escrever regras específicas demais para passar nos casos de validação.
**Mitigação:** 3 bancos (Treino, Validação, Teste Cego). Dentro do loop, a decoreba é detectada pelo **gap treino − validação**, que aciona mais poda. O Teste Cego nunca entra no loop, nem por casos nem por decisão: se ele mostrar que não generalizou, isso é reportado como resultado, e qualquer correção exige um novo Teste Cego, tirado da reserva selada (D1, ver [07 §1](07-protocolo-experimental.md)).

### D. LLM validadora vs. métricas determinísticas
Mesmo modelo julgando o próprio estilo gera *self-preference bias*.
**Mitigação:** validar por script Python sempre que possível (categoria correta, erro numérico < limiar, JSON válido); LLM juíza só para o que não é verificável por código, e de modelo distinto.

### E. Onde o Fine-Tuning ainda vence
O método ensina **o quê** fazer (conhecimento declarativo, regras), mas não **como soar**, nem otimiza tarefas de altíssima frequência e latência mínima. Destilação de um modelo grande para um pequeno sem ler páginas de `LEARNING.md` a cada requisição ainda favorece o Fine-Tuning no custo de produção de longo prazo. Isso deve aparecer como limitação no artigo.
