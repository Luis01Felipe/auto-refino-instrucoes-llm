# Data card — <ID da tarefa> · <nome do dataset>

> Um arquivo por dataset, salvo em `docs/data-cards/<id>.md`. Nenhum dataset entra em experimento sem este card aprovado.

## Identificação
- **Fonte (URL oficial):**
- **Versão / data de download:**
- **Licença (texto exato e link):**
- **Permite redistribuir splits derivados?** sim / não
- **Citação exigida pelos autores:**

## Tarefa
- **Tipo:** tabular / texto desestruturado / normas / extração
- **Entrada:** (colunas ou formato do texto)
- **Saída (gabarito):** (classe, valor, JSON...)
- **Métrica primária:** (e como é calculada por código)
- **Requer LLM juíza?** não / sim (justificar por que código não resolve)

## Splits
- **Seed:**
- **Tamanhos:** treino / validação / teste cego / reserva selada
- **Estratificação:**
- **SHA-256 de cada arquivo de split:**

## Contaminação
- **Publicado antes do corte de treino dos modelos executores?**
- **Resultado das sondas** (por modelo): header / row completion / feature completion / completamento de texto
- **Versão perturbada criada?** (descrever)

## Riscos e vieses conhecidos
- (desbalanceamento, atributos sensíveis, ruído de rótulo, PII)

## Aprovação
- [ ] Licença conferida
- [ ] Sondas de contaminação rodadas
- [ ] Splits gerados e com hash
- [ ] Aprovado por Luis em: <data>
