# microdrama-diario

[![microdrama-diario — your 60-second soap opera, one episode a day](guia/assets/banner-en.jpg)](https://inematds.github.io/microdrama-diario/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

The examples and starter kit are in Portuguese.

## What it is

You want to publish a short soap opera every day, but you don’t have actors, a camera, or time to film. **microdrama-diario** is a free kit for Claude Code (Anthropic’s coding assistant that works in a folder on your computer): describe the series in one line, and it writes episodes checked against 5 storytelling rules. Codex (ChatGPT’s assistant, which also creates images) makes the storyboard and a page with one frame for each scene, and Kling (an AI video generator) animates the frames, only after you approve the price. The dialogue is in Portuguese, with each character’s voice timed to their mouth movements. You need Claude, ChatGPT, and Kling subscriptions, and someone who knows how to open the computer’s terminal.

## 📖 User guide

Complete guide, with the two sample episodes: **https://inematds.github.io/microdrama-diario/guia/en/**

## What’s here

| Folder | What |
|---|---|
| `COMECE-AQUI.md` | The 10-minute read to get started |
| `prompts/` | P1–P7: prompts to paste into Claude Code, in order |
| `serie-modelo/` | A ready-to-use series folder: the `episodio` skill, tools, storytelling rules, and templates |
| `checklists/` | Check the storyboard, the 5 quality rules, and before posting |
| `exemplos/` | Two series made with the kit: character sheets, storyboard, checked script, scenes, and episode 1 |

## What you need

- **Claude Code** (a paid Claude plan).
- **Codex CLI** logged in with your ChatGPT account: creates all the images (character sheets and storyboard) within your plan’s limits.
- **Kling** subscription and the official CLI (`npm i -g @klingai/cli-global`, then `kling login`): creates the clips using your subscription credits.
- **Python 3 + Pillow**, **ffmpeg**.
- For dubbing: **conda** with the `chatterbox` environment (`conda create -n chatterbox python=3.11 -y && conda run -n chatterbox pip install chatterbox-tts faster-whisper`). The kit includes `ferramentas/dublar_cena.py`, which uses this environment. It works without a GPU, just more slowly.

## The process, from start to finish

Legend: 🧠 you + Claude Code in the series folder · ⚙️ kit tool · 🎬 service included with your subscription

**Once per series (about 30 min)**

1. ⚙️ Copy `serie-modelo/` using the series name: `cp -r serie-modelo minha-serie && cd minha-serie && claude`
2. 🧠 **P1** — your idea in one line → Claude asks up to 5 questions → `briefing.md`
3. 🧠 **P2** — a 5-episode season + episode 1 script → `temporada.md`, `episodio-01-roteiro.md`
4. 🧠 **P3** — checks the script against the 5 storytelling rules and fixes only what failed
5. 🧠 **P4** — series visuals + reference sheets → `prompts/fichas.md`
6. ⚙️🎬 `python3 ferramentas/figuras.py` — Codex draws each character’s face and reference sheet, plus each place and object → `fichas/` (no cost)
7. ⚙️ `mkdir -p vozes && cp modelos/notas-da-serie.modelo.md notas-da-serie.md`; record ~10 s of clean voice audio per character and convert it (`ffmpeg -i lucia.m4a -ar 24000 -ac 1 vozes/lucia.wav`); fill in the **Vozes** table in `notas-da-serie.md`

**Every day (30 to 60 min, mostly waiting)**

8. 🧠 **P6** — `faz o episódio um` (make episode one), then `faz o episódio dois` (make episode two), and so on → script + review + `prompts/epNN-cenas.md`
9. ⚙️🎬 `python3 ferramentas/figuras.py --cenas prompts/epNN-cenas.md` and `python3 ferramentas/episodio.py quadro NN` → storyboard with Codex
10. 🧠 **STOP 1** — review `storyboard/epNN/quadro.html` using `checklists/storyboard.md`; incorrect frames are redone for free
11. ⚙️ `python3 ferramentas/episodio.py plano NN` + `python3 ferramentas/kling.py video/epNN/plano.json --seco` → clips, seconds, and credits
12. 🧠 **STOP 2** — nothing is charged before you approve in chat (you can request a 2-scene test first)
13. ⚙️🎬 `python3 ferramentas/kling.py video/epNN/plano.json --aprovado="<seu OK>"` → clips in Kling, 2 at a time; each request is saved before downloading
14. ⚙️ `python3 ferramentas/episodio.py dublar NN` → each line is re-recorded with the character’s voice, timed to their mouth movements
15. ⚙️ `python3 ferramentas/episodio.py montar NN` → `video/epNN/epNN-final.mp4`: name on screen, short caption above the buttons, on-screen text, final frame in black and white
16. 🧠 The skill updates `notas-da-serie.md` (story so far, open threads, costs) so tomorrow’s episode remembers today’s
17. 🧠 `checklists/antes-de-postar.md` → publish with the AI label turned on

## How much it costs

- **Images:** no cost beyond your ChatGPT plan (Codex). The 11 frames for an episode + 8 character sheets fit comfortably within a day.
- **Video:** Kling `kling-video-v3_0`, 720p with sound: **9 credits per second** (measured: 45 credits per 5-second clip). A 60-second episode ≈ **540 credits**. 1080p costs more. `kling.py` records the balance before and after in `video/epNN/gastos.json`.
- **Voice:** no cost (local).

## The 5 storytelling rules

1. **Start with a question** — open on a moment that makes people ask “why?”
2. **Make us care** — the protagonist does something good and is mistreated for it.
3. **The audience knows more** — reveal a secret the protagonist doesn’t see.
4. **Every beat turns** — connect beats with “but” or “so,” never “and then.”
5. **Pay it off, then reopen** — deliver the victory and open a bigger question.

## The examples

- `exemplos/a-herdeira-da-padaria/` — a baker accused of theft discovers she inherited the bakery. 11 scenes, 59 s.
- `exemplos/o-entregador-e-o-dono/` — a delivery driver humiliated by the building manager is the founder of the app she wants to ban. 9 scenes, 45 s.

Each example includes a briefing, season outline, script with the 5-rules table, character sheets, storyboard, scenes, and the final episode (in the guide). The example voices aren’t included in the repository: record your own.

## License

MIT.