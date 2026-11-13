# Comece aqui

**O que você tem no fim:** um episódio vertical (9:16) de ~60 s com falas em português, nome na tela, legenda curta e o último quadro congelado em preto e branco — e uma série que faz o próximo quando você digita `faz o episódio dois`.

## 1. Prepare (uma vez)

```bash
claude --version        # Claude Code
codex --version         # Codex CLI logado no ChatGPT (imagens)
kling who_am_i          # Kling CLI logado na sua assinatura (vídeo)
ffmpeg -version
python3 -c "import PIL"
conda env list | grep chatterbox      # dublagem (voz)
```

Peça ao Claude: "confira se python3, ffmpeg, codex, kling e o conda chatterbox estão instalados e me diga o que falta".

## 2. Crie a série

```bash
cp -r serie-modelo minha-serie
cd minha-serie
claude
```

Cole P1, P2, P3 e P4 (pasta `prompts/` da raiz do kit, um nível acima: `../prompts/`), um de cada vez, esperando o Claude parar depois de cada um. A skill `episodio` já vem pronta (P5 é opcional).

## 3. Vozes

```bash
mkdir -p vozes && cp modelos/notas-da-serie.modelo.md notas-da-serie.md
ffmpeg -i lucia.m4a -ar 24000 -ac 1 vozes/lucia.wav   # uma por personagem (~10 s de fala limpa, pode ser do celular)
```

Preencha a tabela **Vozes** em `notas-da-serie.md`.

## 4. Todo dia

`faz o episódio um`. A skill para duas vezes:

1. **No storyboard** — confira com `checklists/storyboard.md`. Imagem errada se refaz de graça.
2. **No preço** — nada vai ao Kling antes do seu OK.

Depois ela gera os clipes, dubla, monta e anota tudo no `notas-da-serie.md`.

## Regras de ouro

- Uma ação e **uma pessoa falando** por cena.
- "e mais ninguém" e "exatamente assim" em toda cena.
- Uma imagem não custa nada; um vídeo custa crédito. Conserte no storyboard.
