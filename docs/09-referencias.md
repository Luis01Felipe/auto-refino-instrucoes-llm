# 09 — Referências

Regra: só entra aqui o que foi conferido na fonte (arXiv, anais, página oficial). Coluna **Verificado** indica a data da conferência. Ao citar no artigo, gerar o BibTeX a partir da página oficial.

## Otimização de prompt e de contexto (vizinhos diretos)

| Referência | ID / venue | Relação com o projeto | Verificado |
|---|---|---|---|
| Yang et al. *Large Language Models as Optimizers* (OPRO) | arXiv:2309.03409; ICLR 2024 | LLM como otimizadora de instruções | 2026-12-16 |
| Pryzant et al. *Automatic Prompt Optimization with "Gradient Descent" and Beam Search* (ProTeGi) | arXiv:2305.03495; EMNLP 2023 | Gradiente textual a partir de erros + beam search (análogo à população de candidatas) | 2026-12-16 |
| Yuksekgonul et al. *TextGrad: Automatic "Differentiation" via Text* | arXiv:2406.07496; publicado na Nature (2025) | Retropropagação de feedback textual | 2026-12-16 |
| Khattab et al. *DSPy* | arXiv:2310.03714 | Framework onde GEPA/MIPROv2 rodam | 2026-12-16 (ID) |
| Opsahl-Ong et al. *Optimizing Instructions and Demonstrations for Multi-Stage LM Programs* (MIPRO) | arXiv:2406.11695; EMNLP 2024 | Baseline de APO | 2026-12-16 |
| Agrawal et al. *GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning* | arXiv:2507.19457; ICLR 2026 (oral) | Baseline principal; compara evolução de prompt com GRPO | 2026-12-16 |
| Zhang et al. *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models* (ACE) | arXiv:2510.04618; ICLR 2026 | **Trabalho mais próximo**: contexto como "playbook" que evolui com atualizações incrementais; nomeia *brevity bias* e *context collapse*. Código: github.com/ace-agent/ace | 2026-12-16 |
| Cai et al. *Training-Free Group Relative Policy Optimization* | arXiv:2510.08191 | "RL via prompt": vantagem semântica relativa por grupo; conhecimento experiencial como *token prior* | 2026-12-16 |
| Suzgun et al. *Dynamic Cheatsheet: Test-Time Learning with Adaptive Memory* | arXiv:2504.07952; EACL 2026 | Memória adaptativa em tempo de teste | 2026-12-16 |

## Aprendizado por experiência / memória agêntica

| Referência | ID / venue | Relação | Verificado |
|---|---|---|---|
| Shinn et al. *Reflexion: Language Agents with Verbal Reinforcement Learning* | arXiv:2303.11366; NeurIPS 2023 | Origem do termo "RL verbal" | 2026-12-16 |
| Zhao et al. *ExpeL: LLM Agents Are Experiential Learners* | arXiv:2308.10144; AAAI 2024 | Extrai *insights* de experiências em linguagem natural | 2026-12-16 |
| Zhou et al. *Memento: Fine-tuning LLM Agents without Fine-tuning LLMs* | arXiv:2508.16153 | Aprendizado contínuo por memória de casos | 2026-12-16 |
| Liu et al. *EVOLVEMEM: Self-Evolving Memory Architecture via AutoResearch for LLM Agents* | arXiv:2605.13941 | Memória que se auto-ajusta (foco em recuperação) | 2026-12-16 |
| Xu et al. *StructMem: Structured Memory for Long-Horizon Behavior in LLMs* | arXiv:2604.21748 | Memória hierárquica estruturada | 2026-12-16 |
| Yu et al. *Do Self-Evolving Agents Forget? Capability Degradation and Preservation in Lifelong LLM Agent Adaptation* (UIUC) | arXiv:2605.09315 | Erosão de capacidades; regularizador de retenção (CPE). Motiva H7 | 2026-12-16 |
| Xue et al. *PAST-Bench: Benchmarking the Foundations of Recursive Self-Improvement in Personal Agents* | arXiv:2608.04003 | Compara agentes com a persistência ligada e desligada; mede se o ganho veio do mecanismo de memória | 2026-12-28 |
| Shang et al. *When Self-Evolution Backfires: Pre-Commit Gating against Skill Contamination in LLM Agents* | arXiv:2608.05810 | **Vizinho direto do gate**: valida cada skill em tarefas separadas antes de gravar; mostra queda por acúmulo sem filtro. Candidato a comparação em H2 | 2026-12-29 |
| Zhang et al. *Library Drift: Diagnosing and Fixing a Silent Failure Mode in Self-Evolving LLM Skill Libraries* | arXiv:2605.19576 | Acúmulo sem sinal de qualidade; aposentadoria por resultado e teto de tamanho. Apoia H7 e a Poda | 2026-12-29 |
| Ma et al. *Skill-V: Verifiable Self-Evolving Skill Library for Interactive Agents* | arXiv:2610.11781 | Skills como contratos testáveis, revisadas quando o resultado os contradiz | 2026-12-29 |
| Li et al. *SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks* | arXiv:2602.12670 | Skills curadas ajudam em média; as escritas pelo próprio modelo antes da tarefa ficaram abaixo de não ter skill em três configurações | 2026-12-29 (v4) |
| Xiong et al. *How Memory Management Impacts LLM Agents: An Empirical Study of Experience-Following Behavior* | arXiv:2505.16067; ACL 2026 | Propagação de erro pela experiência guardada | 2026-12-29 |
| Nous Research. *Hermes Agent* (software, MIT) | github.com/NousResearch/hermes-agent, commit `aeae002` | Ciclo contínuo de autoaprimoramento estudado em [13](13-teoria-autoaprimoramento-hermes.md) | 2026-12-29 |
| Nous Research. *Hermes Agent Self-Evolution* (software, MIT) | github.com/NousResearch/hermes-agent-self-evolution, commit `dd4883f` | **Vizinho direto do gate (D2)**: GEPA/MIPROv2 sobre skills, aceite por permutação pareada, veto por categoria protegida; conjuntos selados em experimento de reparo de código | 2026-12-29 |

## LLMs em dados tabulares, contaminação e ICL

| Referência | ID / venue | Relação | Verificado |
|---|---|---|---|
| Hegselmann et al. *TabLLM* | arXiv:2210.10723; AISTATS 2023 (PMLR v206) | Serialização de tabelas para LLM | 2026-12-16 |
| Bordt et al. *Elephants Never Forget: Memorization and Learning of Tabular Data in LLMs* | arXiv:2404.06209 | Testes de memorização; pacote `tabmemcheck`. Iris, Adult, Titanic etc. memorizados; ACS Income não | 2026-12-16 |
| Agarwal et al. *Many-Shot In-Context Learning* | arXiv:2404.11018; NeurIPS 2024 | Rival direto do `LEARNING.md` | 2026-12-16 |
| Hollmann et al. *Accurate predictions on small data with a tabular foundation model* (TabPFN) | Nature 637 (2025), doi:10.1038/s41586-024-08328-6 | Baseline tabular de poucos dados | 2026-12-16 |

## Benchmarks de regras e políticas

| Referência | ID / venue | Relação | Verificado |
|---|---|---|---|
| Zhou et al. *RuleArena: A Benchmark for Rule-Guided Reasoning with LLMs in Real-World Scenarios* | arXiv:2412.08972; ACL 2025 | Tarefa T4 (H4) | 2026-12-16 |
| Guha et al. *LegalBench* | arXiv:2308.11462; NeurIPS 2023 (Datasets & Benchmarks) | Tarefa T5 | 2026-12-16 |
| Yao et al. *τ-bench* | arXiv:2406.12045; ICLR 2025 | Extensão agêntica futura | 2026-12-16 |
| Casanueva et al. Banking77 (dataset PolyAI/banking77, CC BY 4.0) | Hugging Face | Tarefa T3 | 2026-12-16 |
| Moro et al. Bank Marketing (UCI #222, CC BY 4.0) | UCI ML Repository | Tarefa T2a | 2026-12-16 |

## Avaliação e estatística

| Referência | ID / venue | Relação | Verificado |
|---|---|---|---|
| Panickssery et al. *LLM Evaluators Recognize and Favor Their Own Generations* | arXiv:2404.13076; NeurIPS 2024 | Justifica juíza de família distinta (D4) | 2026-12-16 |
| Dwork et al. *The reusable holdout: Preserving validity in adaptive data analysis* | Science 349 (2015); arXiv:1506.02629 | Overfitting adaptativo da validação (D1, D2) | 2026-12-16 |
| Dror et al. *The Hitchhiker's Guide to Testing Statistical Significance in NLP* | ACL 2018 (P18-1128) | Escolha de testes | 2026-12-16 |
| Demšar. *Statistical Comparisons of Classifiers over Multiple Data Sets* | JMLR 7 (2006) | Friedman + Nemenyi entre tarefas | 2026-12-16 |

## Modelos

| Modelo | Fonte | Verificado |
|---|---|---|
| Gemini 4 Hydrogen (Google, 12/11/2026; contexto de 1M; US$ 1,50 / 7,50 por Mtok) | blog.google, "Introducing Gemini 4 Hydrogen for Agentic Workflows" | 2026-12-16 |
| Qwen3-4B-Instruct-2507 | huggingface.co/Qwen/Qwen3-4B-Instruct-2507 (licença a conferir no model card na F1) | 2026-12-16 (existência) |
| Claude Haiku 5.5 | Documentação da Anthropic (ID e preço a registrar na F1) | pendente |

## Pendentes de conferência
- Licenças: `folktables`/ACS, RuleArena, tarefas do LegalBench, CUAD, Qwen3-4B.
- LoRA (Hu et al.), QLoRA (Dettmers et al.) e GRPO (DeepSeekMath): citar a partir das páginas oficiais na F4.
