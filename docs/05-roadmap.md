# 05 — Roadmap

- [ ] Definir título provisório e hipótese central.
- [ ] Escolher 2–3 datasets/tarefas (preferência: tabulares com regras não triviais e com possibilidade de simular drift).
- [ ] Conferir e completar as referências do related work (ver [03](03-posicionamento-cientifico.md)).
- [ ] Implementar o núcleo do loop (domínio + casos de uso) sobre as portas em `src/auto_refino/domain/ports.py`.
- [ ] Implementar adapters: provedores de LLM (Aprendiz, Executora, Juíza de modelo distinto), Tools, repositório versionado do `LEARNING.md`.
- [ ] Implementar baselines: zero-shot, RAG simples, LoRA/QLoRA.
- [ ] Rodar ablações (sem Tools, sem Rollback/Poda, sem janela deslizante).
- [ ] Experimento de drift (sudden + recurring).
- [ ] Integrar o monitor de drift ao diagrama principal.
- [ ] Escolher venue e conferir prazo.
