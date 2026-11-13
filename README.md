# microdrama-diario

[![microdrama-diario — sua novela de 60 segundos, um episódio por dia](guia/assets/banner.jpg)](https://inematds.github.io/microdrama-diario/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Você quer publicar novela curta todo dia, mas não tem atores, câmera nem tempo para filmar. O **microdrama-diario** é um kit grátis para o Claude Code (o assistente de programação da Anthropic que trabalha numa pasta do seu computador): você descreve a série em uma linha e ele escreve os episódios conferidos com 5 regras de história. O Codex (o assistente do ChatGPT que também desenha) faz o storyboard, a página com um quadro de cada cena, e o Kling (um gerador de vídeo por IA) anima os quadros, só depois do seu OK no preço. As falas saem em português (ou no idioma que você escolher no briefing), com a voz de cada personagem no tempo da boca. Você precisa das assinaturas do Claude, do ChatGPT e do Kling, e de alguém que saiba abrir o terminal do computador.

## 📖 Guia de uso

Guia completo, com os dois episódios de exemplo: **https://inematds.github.io/microdrama-diario/guia/**

## O que tem aqui

| Pasta | O quê |
|---|---|
| `COMECE-AQUI.md` | O caminho em 10 minutos de leitura |
| `prompts/` | P1–P7: os prompts para colar no Claude Code, em ordem |
| `serie-modelo/` | Uma pasta de série pronta: a skill `episodio`, as ferramentas, as regras da história, os modelos |
| `checklists/` | Conferir o storyboard, as 5 regras de qualidade, antes de postar |
| `exemplos/` | Duas séries feitas com o kit: fichas, storyboard, roteiro conferido, cenas e o episódio 1 |

## O que você precisa

- **Claude Code** (plano pago do Claude).
- **Codex CLI** logado com a sua conta do ChatGPT: faz todas as imagens (fichas e storyboard) dentro do limite do seu plano.
- **Kling** com assinatura e a CLI oficial (`npm i -g @klingai/cli-global`, depois `kling login`): faz os clipes, gastando créditos da assinatura.
- **Python 3 + Pillow**, **ffmpeg**.
- Para a dublagem: **conda** com o ambiente `chatterbox` (`conda create -n chatterbox python=3.11 -y && conda run -n chatterbox pip install chatterbox-tts faster-whisper`). O kit traz o `ferramentas/dublar_cena.py`, que usa esse ambiente. Sem GPU funciona, só mais devagar.

## O processo, do início ao fim

Legenda: 🧠 você + Claude Code na pasta da série · ⚙️ ferramenta do kit · 🎬 serviço da sua assinatura

**Uma vez por série (cerca de 30 min)**

1. ⚙️ Copie `serie-modelo/` com o nome da série: `cp -r serie-modelo minha-serie && cd minha-serie && claude`
2. 🧠 **P1** — sua ideia em uma linha → o Claude faz até 5 perguntas → `briefing.md`
3. 🧠 **P2** — temporada de 5 episódios + roteiro do episódio 1 → `temporada.md`, `episodio-01-roteiro.md`
4. 🧠 **P3** — confere o roteiro com as 5 regras da história e corrige só o que falhou
5. 🧠 **P4** — visual da série + fichas de referência → `prompts/fichas.md`
6. ⚙️🎬 `python3 ferramentas/figuras.py` — o Codex desenha rosto e ficha de cada personagem, lugar e objeto → `fichas/` (custo zero)
7. ⚙️ `mkdir -p vozes && cp modelos/notas-da-serie.modelo.md notas-da-serie.md`; grave ~10 s de voz limpa por personagem e converta (`ffmpeg -i lucia.m4a -ar 24000 -ac 1 vozes/lucia.wav`); preencha a tabela **Vozes** do `notas-da-serie.md`

**Todo dia (30 a 60 min, a maior parte esperando)**

8. 🧠 **P6** — `faz o episódio um` (depois `faz o episódio dois`…) → roteiro + conferência + `prompts/epNN-cenas.md`
9. ⚙️🎬 `python3 ferramentas/figuras.py --cenas prompts/epNN-cenas.md` e `python3 ferramentas/episodio.py quadro NN` → storyboard com o Codex
10. 🧠 **PARADA 1** — você confere `storyboard/epNN/quadro.html` com `checklists/storyboard.md`; quadro errado é refeito de graça
11. ⚙️ `python3 ferramentas/episodio.py plano NN` + `python3 ferramentas/kling.py video/epNN/plano.json --seco` → clipes, segundos e créditos
12. 🧠 **PARADA 2** — nada é pago antes do seu OK no chat (pode pedir um teste de 2 cenas antes)
13. ⚙️🎬 `python3 ferramentas/kling.py video/epNN/plano.json --aprovado="<seu OK>"` → clipes no Kling, 2 por vez; cada pedido é salvo antes de baixar
14. ⚙️ `python3 ferramentas/episodio.py dublar NN` → cada fala regravada com a voz do personagem, no tempo da boca
15. ⚙️ `python3 ferramentas/episodio.py montar NN` → `video/epNN/epNN-final.mp4`: nome na tela, legenda curta acima dos botões, texto de tela, último quadro em preto e branco
16. 🧠 A skill atualiza `notas-da-serie.md` (história até aqui, fios abertos, gastos) para o episódio de amanhã lembrar do de hoje
17. 🧠 `checklists/antes-de-postar.md` → publique com o rótulo de IA ligado

## Quanto custa

- **Imagens:** zero além do seu plano do ChatGPT (Codex). Os 11 quadros de um episódio + 8 fichas cabem folgados num dia.
- **Vídeo:** Kling `kling-video-v3_0`, 720p com som: **9 créditos por segundo** (medido: 45 créditos por clipe de 5 s). Um episódio de 60 s ≈ **540 créditos**. 1080p custa mais. O `kling.py` grava o saldo antes e depois em `video/epNN/gastos.json`.
- **Voz:** zero (local).

## As 5 regras da história

1. **Pergunta primeiro** — abra num momento que faz perguntar "por quê?".
2. **Faça a gente se importar** — a protagonista faz algo bom e é maltratada por isso.
3. **O público sabe mais** — mostre um segredo que a protagonista não vê.
4. **Toda batida vira** — ligue as batidas com "mas" ou "então", nunca "e aí".
5. **Pague, depois reabra** — entregue a vitória e abra uma pergunta maior.

## Os exemplos

- `exemplos/a-herdeira-da-padaria/` — confeiteira acusada de roubo descobre que herdou a padaria. 11 cenas, 59 s.
- `exemplos/o-entregador-e-o-dono/` — entregador humilhado pela síndica é o fundador do app que ela quer banir. 9 cenas, 45 s.

Cada exemplo tem briefing, temporada, roteiro com a tabela das 5 regras, fichas, storyboard, cenas e o episódio final (no guia). As vozes dos exemplos não vão no repositório: grave as suas.

## Licença

MIT.
