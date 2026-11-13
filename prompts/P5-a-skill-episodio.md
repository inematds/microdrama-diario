# P5 · A skill do episódio

Montagem, passo 5. **A skill já vem pronta** em `serie-modelo/.claude/skills/episodio/` — pode pular. Use este prompt só se quiser que o Claude a reescreva do seu jeito.

```text
Transforme o que fizemos numa skill em .claude/skills/episodio/SKILL.md, para eu fazer um episódio novo todo dia:
- ler briefing.md, temporada.md, regras-da-historia.md e notas-da-serie.md antes
- escrever o roteiro: uma ação por cena, 4 a 6 segundos, uma pessoa fala por cena, conferido com regras-da-historia.md
- storyboard a partir das fichas com o Codex (python3 ferramentas/figuras.py --cenas), uma página só; esperar minha revisão
- prompts das cenas como modelos/cenas.exemplo.md; vídeo com o Kling pela minha assinatura (ferramentas/kling.py)
- regra do dinheiro: me mostrar o plano e os créditos e esperar meu OK antes de qualquer vídeo
- dublar as falas em português com a voz de cada personagem (ferramentas/episodio.py dublar)
- a montagem: nome na tela na primeira vez de cada pessoa, legenda curta acima dos botões do app, último quadro congelado em preto e branco
- depois da montagem, atualizar notas-da-serie.md
Depois pare e espere minha próxima mensagem.
```
