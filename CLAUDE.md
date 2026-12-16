# CLAUDE.md — Instruções para agentes

## Sobre o projeto

Repositório do artigo científico **"Auto Refino de Instruções para LLMs"** (autor: Luis). Tese: quando Fine-Tuning ou RAG são usados só para capturar padrões, regras ou normas de um conjunto de dados, um loop auto-supervisionado que refina um `LEARNING.md` versionado pode substituí-los a uma fração do custo. Isso é uma **hipótese a testar**, não um resultado. Destino: arXiv e Hugging Face, com sistema que comprove a metodologia de forma empírica.

Fluxo do projeto: Conceito → Teste → Validação → Comparação → Bateria de testes → Artigo → (futuro) Lib.

Leia antes de trabalhar, nesta ordem:
0. `docs/10-visao-e-escopo.md` — objetivo (mapa de onde funciona e onde não), cautelas e camadas do programa.
1. `docs/08-plano-de-execucao.md` — em que fase estamos e qual é o gate de saída.
2. `docs/06-perguntas-e-hipoteses.md` — perguntas de pesquisa, formalização e hipóteses.
3. `docs/07-protocolo-experimental.md` — dados, modelos, baselines, estatística, decisões D1–D4.
4. `docs/01-concepcao.md` — diagrama original; `docs/04-extensao-drift.md` — drift.
5. `docs/09-referencias.md` e `REFERENCIAS.md` — o que já foi verificado.
6. `docs/11-sistema-em-producao.md` — camada futura de aprendizado contínuo com usuários (não é escopo confirmatório).

## Invariantes do desenho (não quebrar)

- **Três bancos:** Treino, Validação, Teste Cego (+ reserva selada). O Teste Cego **nunca** entra no loop, nem por casos nem por decisão: seu resultado é reportado, nunca usado para ajustar o sistema.
- **Separação feedback / gate (D1, aprovada):** a LLM Aprendiz recebe erros por caso somente do Treino; a Validação entrega ao gate apenas o score agregado.
- **Commit/Rollback por score global** na Validação, com teste estatístico pareado (D2, a implementar na F2), nunca por caso isolado.
- **Validador híbrido:** métricas determinísticas em Python sempre que possível; LLM juíza só onde código não resolve, de **família distinta** da Executora e da Aprendiz, calibrada contra humanos (D4).
- **Orçamento igual** entre métodos comparados (D3).
- **Poda (GC)** antes de salvar a candidata; `LEARNING.md` com seções fixas: Padrões Estatísticos, Heurísticas de Decisão, Anti-padrões.
- Sob concept drift, a validação usa **janela deslizante**.

## Integridade científica (regras de comportamento)

1. **Nada de afirmação sem evidência.** Todo número em doc, README ou artigo aponta para um run (hash da configuração) e para o log. Sem run, escreva "hipótese" ou "a medir".
2. **Linguagem calibrada.** Não escreva "substitui o Fine-Tuning", "acaba com o RAG" ou "revoluciona" como fato. Use os termos das hipóteses (H1–H10) e os critérios pré-registrados.
3. **Referências só verificadas.** Antes de citar, confira na fonte oficial (arXiv, anais, página do autor) e registre em `docs/09-referencias.md` com a data. Nunca invente autor, ano, ID ou venue. Se não conseguir verificar, marque "pendente".
4. **Teste Cego é sagrado.** Nunca leia, imprima, amostre ou inspecione o Teste Cego fora da auditoria pré-registrada. O carregador exige flag de auditoria; não contorne.
5. **Pré-registro manda.** Depois da tag `prereg-v1`, não mude hipóteses, métricas, limiares ou análise. Mudanças necessárias entram como "Desvios do pré-registro", com justificativa.
6. **Resultados negativos são publicados.** Nunca descarte, re-rode seletivamente ou esconda um run porque o resultado foi ruim. Reexecução só pelos critérios de exclusão pré-registrados, e sempre logada.
7. **Diagnóstico sem chute.** Antes de mudar lógica por causa de um resultado inesperado, inspecione dados reais (payloads, logs JSONL, respostas da LLM, stack traces).
8. **Modelos são citados pelo ID exato e data.** Ex.: "Gemini 4 Hydrogen" é o modelo rápido do Google lançado em 12/11/2026; confirme IDs na documentação oficial do fornecedor antes de usar e registre-os na configuração do run.
9. **Escopo não cresce em silêncio.** Ideias novas entram como camada separada ou hipótese exploratória ([10 §4](docs/10-visao-e-escopo.md)); nada vira alegação confirmatória sem novo pré-registro.
10. **Pergunte ao Luis** antes de: aprovar um gate marcado com 👤 no plano, gastar acima do teto de orçamento, alterar uma hipótese ou o diagrama da concepção, tornar público um dado novo.

## Como fazer as tarefas recorrentes

- **Adicionar um dataset:** criar `docs/data-cards/<id>.md` a partir de `docs/templates/data-card.md`; conferir licença (só CC0, CC BY, ODbL, MIT, Apache, domínio público); rodar sondas de contaminação; gerar splits com seed e salvar os hashes. Só usar em experimento depois do card aprovado.
- **Adicionar um modelo/fornecedor:** implementar um adapter em `src/auto_refino/adapters/` que satisfaça a porta correspondente; seguir a documentação oficial mais recente do SDK; registrar preço e ID com data.
- **Rodar um experimento:** sempre a partir de um arquivo de configuração versionado; logar toda chamada de LLM em JSONL com cache; salvar todas as versões do `LEARNING.md` com o diff e a decisão do gate.
- **Adicionar um baseline:** usar a implementação oficial quando existir; se reimplementar, marcar como "reimplementação"; dar o mesmo orçamento de ajuste dos demais.

## Idioma

Documentação, comentários e mensagens de commit em **português (PT-BR)**. Identificadores de código em inglês. O texto final do artigo será em inglês.

## Convenções de código (Python)

- **PEP 8 e Zen of Python:** código legível, explícito e idiomático.
- **Sem arrow code:** cláusulas de guarda / early returns em vez de `if/else` aninhados.
- **Type hints modernos** em todas as assinaturas (`list[str]`, `str | None`, `Self`), Python ≥ 3.12.
- **SOLID:** funções pequenas, responsabilidade única.
- **Arquitetura hexagonal:**
  - `src/auto_refino/domain/` — entidades e regras de negócio. **Nunca** importa frameworks web, ORMs, SDKs de LLM ou APIs externas.
  - Portas como `typing.Protocol` (ou `ABC`) em `domain/ports.py` para toda comunicação externa (LLMs, tools, armazenamento, datasets).
  - `src/auto_refino/application/` — casos de uso que orquestram o loop via portas.
  - `src/auto_refino/adapters/` — implementações concretas das portas.
- **Bibliotecas de terceiros:** seguir a documentação oficial mais recente; não inventar parâmetros nem usar APIs depreciadas.
- **Testes:** todo comportamento do domínio tem teste unitário com adapters falsos; testes que chamam LLM real ficam marcados e fora do `pytest` padrão.
- **Limpeza pós-verde:** remover prints e variáveis de debug antes de entregar.

## Fluxo de trabalho (git)

- Trabalhar em branch; entregar por **pull request** para revisão do Luis. Não commitar direto na `main`.
- Commits pequenos, mensagem em PT-BR no imperativo, explicando o porquê.
- Nunca commitar chaves de API, `.env` ou dados com licença que proíba redistribuição.
- Ao fechar uma fase, marcar no `docs/05-roadmap.md` e atualizar a seção "Status" do README.

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
