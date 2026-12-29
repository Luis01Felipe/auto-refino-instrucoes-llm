# 13 — O que a forma de se aprimorar do Hermes ensina ao artigo

> **Status:** estudo de projeto (2026-12-29). Não contém resultado experimental nosso. As seções 2 e 3 descrevem código público e artigos publicados. As seções 4 a 6 são **proposta nossa**, a testar. Nada aqui altera as hipóteses H1–H10 nem o diagrama de [01](01-concepcao.md).

## 1. Em resumo

O Hermes Agent (Nous Research, licença MIT) melhora sem mexer em pesos: de tempos em tempos, uma cópia do agente relê a conversa e reescreve arquivos de memória e de procedimentos (*skills*). Três lições valem para nós:

1. **Ele é forte em escrever a lição e fraco em saber se ela ajudou.** As regras de redação são detalhadas e aproveitáveis. No ciclo contínuo, não encontramos medição de desempenho antes de gravar.
2. **Medir antes de gravar é uma troca, e dá para dizer quando compensa.** O Gate atrasa o ganho no começo e, no nosso modelo, eleva o teto a que o sistema chega (seção 4).
3. **O tipo de evidência deve definir a exigência para aceitar.** Uma ordem do usuário, um padrão nos dados e um palpite da própria IA não deveriam passar pela mesma porta (seção 5).

## 2. Como o Hermes se aprimora

Lido no código, no commit `aeae002` (2026-12-28). Descrevemos o que está escrito no código e nos prompts; não medimos se o modelo obedece.

| Etapa | O que o Hermes faz | No nosso sistema |
|---|---|---|
| **Quando aprender** | Por contagem: a memória é revista após um número de mensagens do usuário (padrão 10) e as skills após um número de iterações com ferramentas ([gatilhos](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/review_signals.py#L44-L62)) | A cada época, sobre o Treino |
| **Com que evidência** | A conversa que acabou de ocorrer; correção e irritação do usuário são sinal de primeira classe ([prompt](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L642-L650)) | Erros por caso do Treino, com gabarito, mais as Tools |
| **Como generalizar** | Regra geral mais uma frase de motivo, sem contar o incidente ([contrato de redação](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L511-L538)) | Aprendiz e Poda; contrato de redação ainda não definido |
| **Onde guardar** | Um fato em um só lugar: perfil, ambiente ou procedimento ([roteamento](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L480-L500)) | Um arquivo com três seções fixas |
| **Como aceitar** | Grava direto; a aprovação humana existe, mas vem desligada ([padrão](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/hermes_cli/config_defaults.py#L1391)). Remoção de memória sem supervisão fica retida para aprovação ([trava](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/tools/memory_tool.py#L184-L200)) | Gate por score na Validação, com Commit ou Rollback |
| **Como manter** | Curador arquiva o que está parado e nunca apaga ([regras](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/curator.py#L1-L10)); o histórico permite desfazer, mas se declara "telemetria, não um gate" ([registro](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/tools/skill_ledger.py#L1-L9)) | Poda antes da candidata; versões guardadas |

**O que não encontramos.** Buscamos por métrica, score, acurácia e benchmark nos arquivos que revisam e gravam skills e não achamos medição de efeito. Os contadores registram uso, não acerto. O próprio curador avisa que uso zero é "ausência de evidência" ([trecho](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/curator.py#L337-L344)).

**Existe um segundo projeto que mede.** O *Hermes Agent Self-Evolution* (commit `dd4883f`) é um conjunto de ferramentas de pesquisa, separado do ciclo contínuo. Ele exige ganho positivo e p < 0,05 em teste pareado e alerta que reusar o holdout para escolher entre execuções invalida a significância ([skills](https://github.com/NousResearch/hermes-agent-self-evolution/blob/dd4883ff7ce44082244befda8897108f16343e2f/docs/skills.md#L38-L52)). Em um experimento com reparo de código, usa dois conjuntos selados: um para selecionar e outro aberto uma única vez, no fim. Ali, um candidato que decorou o primeiro conjunto passou na seleção e foi reprovado na confirmação ([documento](https://github.com/NousResearch/hermes-agent-self-evolution/blob/dd4883ff7ce44082244befda8897108f16343e2f/docs/verified-repair.md)). É uma demonstração pequena, sem modelo de linguagem, mas ilustra o papel do nosso Teste Cego.

## 3. O que a literatura diz sobre guardar lições sem medir

| Trabalho | Achado relevante | Limite |
|---|---|---|
| Shang et al., *When Self-Evolution Backfires* (arXiv:2608.05810) | Sem filtro, o acerto sai de 46%, chega a 62% e cai para 50% com 179 skills. Com filtro antes de gravar, chega a 72% com 37 | Um benchmark principal; não relata teste estatístico formal no aceite |
| Zhang et al., *Library Drift* (arXiv:2605.19576) | Acumular sem sinal de qualidade pode ficar abaixo de não ter biblioteca; aposentar por resultado e limitar o tamanho recupera o ganho | Um benchmark e um modelo |
| Ma et al., *Skill-V* (arXiv:2610.11781) | Skills como contratos testáveis, revisadas quando o resultado contradiz o contrato; 95,3% contra 75,0% sem o gate no ALFWorld | Não relata teste de significância no aceite |
| Li et al., *SkillsBench* (arXiv:2602.12670) | Skills curadas por pessoas somam 16,6 p.p. em média; skills escritas pelo próprio modelo antes da tarefa ficaram abaixo de não ter skill em três configurações | Mede escrita prévia, não aprendizado com experiência |
| Xiong et al., *How Memory Management Impacts LLM Agents* (arXiv:2505.16067, ACL 2026) | O agente imita a experiência recuperada; se ela está errada, o erro se propaga | Memória de casos, não de regras |
| Xue et al., *PAST-Bench* (arXiv:2608.04003) | Ligar a persistência do Hermes soma 0,13 no índice do estudo, o mesmo que o nanobot; correções que não chegam à sessão seguinte são uma das falhas | Uma versão de cada agente |

**Consequência para a nossa novidade.** O trabalho de Shang et al. já testa cada skill em casos separados antes de gravar. Portanto, "validar antes de gravar" não é inédito. O que continua candidato a contribuição está atualizado em [03](03-posicionamento-cientifico.md).

## 4. Teoria proposta: quando vale a pena medir

### 4.1 Ganho por edição

Suponha que cada edição proposta seja boa com probabilidade $p$ e some $g$ ao desempenho, ou ruim e tire $h$. O Gate aceita uma edição boa com probabilidade $1-\beta$ (poder) e uma ruim com probabilidade $\alpha$. O ganho esperado por proposta é:

$$\mu_{sem} = p\,g - (1-p)\,h \qquad\qquad \mu_{gate} = p(1-\beta)\,g - (1-p)\,\alpha\,h$$

O Gate ganha **por proposta** quando $p < \dfrac{(1-\alpha)h}{(1-\alpha)h + \beta g}$. Em palavras: quanto melhor a Aprendiz, menos o Gate ajuda no curto prazo, e um Gate com pouco poder joga fora regras boas.

Exemplo com $g=1$, $h=2$ e $\alpha=0{,}05$ (valores ilustrativos):

| Poder do Gate | Sem Gate, o sistema melhora se | Com Gate, melhora se | O Gate ganha por proposta se |
|---|---|---|---|
| 0,2 | $p > 0{,}67$ | $p > 0{,}33$ | $p < 0{,}70$ |
| 0,5 | $p > 0{,}67$ | $p > 0{,}17$ | $p < 0{,}79$ |
| 0,8 | $p > 0{,}67$ | $p > 0{,}11$ | $p < 0{,}90$ |

### 4.2 O teto

Cada regra também ocupa contexto e atrapalha as outras. Se esse custo cresce com o quadrado do número de regras, $\frac{\kappa}{2}n^2$, e cada regra aceita vale em média $\bar\mu$, o desempenho sobe até $n^* = \bar\mu/\kappa$, com ganho máximo $\bar\mu^2/(2\kappa)$, e depois cai. **O teto depende da qualidade média do que foi aceito, não da quantidade.**

Mesmo com uma Aprendiz muito boa ($p = 0{,}9$, poder 0,5), o Gate perde por proposta (0,44 contra 0,70), mas a regra aceita vale mais (0,97 contra 0,70) e o teto fica cerca de 1,9 vez maior. Esse formato de subida e queda é compatível com o que Shang et al. observaram sem filtro; compatível não é prova de que a causa seja esta.

### 4.3 Limites do modelo

- Supõe efeitos independentes e que se somam. Regras interagem.
- Usa $p$, $\alpha$ e poder constantes. Na prática, as boas ideias acabam e a Validação se desgasta com o uso repetido (D1, D2).
- Compara com um sistema que nunca volta atrás. Um sistema sem Gate que guardasse a melhor versão já teria parte do benefício.
- A forma quadrática do custo é uma escolha de conveniência, a verificar no T1.

## 5. Teoria proposta: a exigência acompanha a evidência

| Origem da regra | Exemplo | O que pode dar errado | Exigência proposta |
|---|---|---|---|
| **Autoridade** | "Aqui, valor sempre em reais" | Virar regra geral o que era pedido pontual | Confirmar escopo e validade; checar conflito. Não faz sentido exigir ganho estatístico |
| **Resultado** | Padrão encontrado nos erros do Treino | Coincidência ou decoreba | Gate pareado na Validação (D2) |
| **Autojulgamento** | "Acho que isto teria ajudado" | A IA aprova a própria ideia | Só entra como candidata; nunca é aceita sem uma das outras duas |

No artigo base, tudo é do tipo **resultado**, porque há gabarito. A distinção passa a importar em normas (H4) e em um sistema em produção, onde o usuário corrige a resposta. O Hermes já separa pedido pontual de preferência permanente: só salva o que foi dito como geral e, na dúvida, deixa de fora ([trecho](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L491-L499)).

## 6. O que levar para o nosso sistema

### 6.1 Contrato de redação para a Aprendiz

Adaptado das regras do Hermes ([redação](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L511-L538), [o que não capturar](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L541-L564)):

1. Escrever a regra geral e, em uma frase, o motivo. Sem identificar o caso que a originou.
2. A mesma lição aprendida duas vezes é uma regra só: reforçar a existente.
3. Corrigir no lugar. Nunca acrescentar "atualização:" embaixo de uma regra errada.
4. Não registrar falha passageira, limitação do ambiente nem tentativa que não funcionou como se fosse método.
5. Não repetir o que o enunciado da tarefa já ensina.

As regras 1 e 4 atacam a decoreba na origem, antes do Gate. O efeito de cada uma é **a medir**.

### 6.2 Controles para os experimentos

| Controle | Pergunta que responde | Origem |
|---|---|---|
| **Edição placebo**: texto do mesmo tamanho, sem relação com a tarefa | Quantas edições inúteis o Gate aceita de fato? Deveria ser no máximo $\alpha$ | [edit-effect](https://github.com/NousResearch/hermes-agent-self-evolution/blob/dd4883ff7ce44082244befda8897108f16343e2f/docs/edit-effect.md), [content-placebo](https://github.com/NousResearch/hermes-agent-self-evolution/blob/dd4883ff7ce44082244befda8897108f16343e2f/docs/content-placebo.md) |
| **Lesão**: retirar uma regra e medir só os casos que ela cobre, repetindo a versão intacta para descontar o ruído | A regra é usada? (protocolo para H10) | [probes](https://github.com/NousResearch/hermes-agent-self-evolution/blob/dd4883ff7ce44082244befda8897108f16343e2f/docs/probes.md) |
| **Ciclo sem medição**: mesma Aprendiz e Poda, grava tudo | Quanto vale o Gate? (braço para H7, "estilo Hermes") | Seção 2 |

O braço "estilo Hermes" imita a política de aceite, não o produto. Não autoriza concluir nada sobre o Hermes em si.

### 6.3 O que não copiar

- **Cota de atividade.** O Hermes orienta que "a maioria das sessões produz ao menos uma atualização" ([trecho](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/background_review.py#L566-L569)) e, na consolidação opcional de skills (desligada por padrão), que menos de 10 arquivamentos é ter parado cedo demais ([trecho](https://github.com/NousResearch/hermes-agent/blob/aeae002b2fcbdb327d9295ce8443dbcb0f0c5109/agent/curator.py#L445-L449)). Isso empurra $p$ para baixo. Para nós, "nenhuma regra nova" é resposta válida.
- **Quem propõe também decide gravar.** Contraria a separação já adotada no projeto.
- **Uso como prova de valor.** Uma regra muito consultada pode estar errada.

### 6.4 Previsões a testar no T1 sintético (exploratórias)

- **P-a.** Sem Gate, o desempenho sobe e depois cai conforme o número de regras cresce.
- **P-b.** A vantagem do Gate por proposta diminui quando a Aprendiz melhora, mas o teto com Gate continua maior.
- **P-c.** O Gate aceita edições placebo em proporção não maior que $\alpha$.
- **P-d.** Com o contrato de redação, a diferença entre Treino e Validação é menor.

O T1 serve bem para isso porque as regras verdadeiras são conhecidas, então dá para medir $p$, $g$ e $h$ em vez de supor.

## 7. O que depende do Luis

Nada desta seção foi adotado. Pedem aprovação antes da tag `prereg-v1`: incluir o braço "ciclo sem medição" e a edição placebo no protocolo ([07](07-protocolo-experimental.md)), registrar P-a a P-d como análises exploratórias, usar o contrato de redação no prompt da Aprendiz e avaliar o método de Shang et al. como comparação adicional em H2.

Referências conferidas em [09](09-referencias.md).
