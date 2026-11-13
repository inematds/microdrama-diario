---
name: episodio
description: Faz um episódio da sua micronovela vertical (a série descrita em briefing.md), do roteiro ao vídeo final de ~60 s. Use quando o usuário disser "faz o episódio um", "episódio dois", "faz o próximo episódio", "episódio de hoje" ou parecido. Escreve o roteiro e confere com regras-da-historia.md, faz o storyboard com o Codex, espera a revisão, mostra o preço em créditos do Kling e espera o OK, gera os clipes no Kling, dubla as falas em português, monta e atualiza notas-da-serie.md.
---

# Fazer um episódio

Um episódio = cerca de 60 segundos, vertical 9:16. Rode todo comando na pasta da série (a que tem `briefing.md`).

Há **duas paradas**. Nunca pule nenhuma:
1. Depois do storyboard: espere a revisão do usuário.
2. Antes de qualquer vídeo: mostre o plano e o preço e espere o OK do usuário.

## 0. Qual episódio

- Se o usuário disser o número, use. `NN` = dois dígitos (`02`).
- Senão: o primeiro episódio da tabela **Situação** do `notas-da-serie.md` sem vídeo final.
- Se todos os episódios do `temporada.md` estiverem feitos, escreva o próximo continuando de "História até aqui" e "Fios abertos" do `notas-da-serie.md`, e acrescente no `temporada.md`.

## 1. Ler antes

Leia antes de escrever qualquer coisa: `briefing.md`, `temporada.md`, `regras-da-historia.md`, `notas-da-serie.md`, `prompts/fichas.md` e o roteiro do episódio anterior (continuidade). Se faltar o `notas-da-serie.md`, copie `modelos/notas-da-serie.modelo.md` e preencha o título.

## 2. Roteiro

- **Arquivo:** `episodio-NN-roteiro.md`, no formato do episódio anterior ou de `modelos/roteiro.exemplo.md`.
- **Cenas:** uma ação por cena, cada cena de **4 a 6 segundos**, o episódio todo perto de 60 s. Ação e fala longa ganham 5 s ou mais.
- **Uma pessoa fala por cena.** Duas pessoas conversando = duas cenas (plano e contraplano). A dublagem troca a voz de uma pessoa por cena.
- **Fala curta:** até ~12 palavras por cena de 5 s. Fala que não cabe vira duas cenas.
- **Conferir a história** com `regras-da-historia.md` e imprimir esta tabela, uma linha por batida:

  `tempo | o que acontece | pergunta aberta | por quem torcemos | o que o público sabe | antes → depois | mas/então`

- Corrija só o que falhou e diga qual regra falhou e o que mudou.

## 3. Prompts das cenas

- **Arquivo:** `prompts/epNN-cenas.md`, no formato de `modelos/cenas.exemplo.md`. Uma seção por cena com:
  - o mesmo tempo do roteiro (`### Cena 3 — 0:09–0:14`)
  - `**Refs:**` (nomes das fichas de `prompts/fichas.md`)
  - um bloco `Quadro inicial:`
  - um bloco `Vídeo:` de 7 linhas (VISUAL, ELENCO "e mais ninguém", ONDE, AÇÃO, FALA "dita em português do Brasil, exatamente assim", CÂMERA, SOM)
  - uma linha `Tela:` opcional (o que aparece em celular, papel, placa)
- **VISUAL:** a linha de `prompts/fichas.md`, palavra por palavra, em todo quadro e todo vídeo.
- **FALA:** só quem está na tela fala, igual ao roteiro. Sem fala: `FALA: nenhuma`.
- **Ficha nova:** pessoa, lugar ou objeto que aparece em 2 ou mais cenas ganha ficha em `prompts/fichas.md`. Personagem principal: primeiro o retrato do rosto, depois a ficha com o rosto anexado. `python3 ferramentas/figuras.py <nome>`

## 4. Storyboard (Codex, sem custo) — depois PARE

```bash
python3 ferramentas/figuras.py --cenas prompts/epNN-cenas.md
python3 ferramentas/episodio.py quadro NN
```

- Abra `storyboard/epNN/quadro.html` para o usuário e olhe você também, quadro por quadro, com `checklists/storyboard.md`.
- **PARE.** Diga quantos quadros saíram e o que você notou. Espere a revisão.
- **Refazer um quadro:** mude o prompt do quadro, apague `storyboard/epNN/cena-XX.png` e rode de novo com o número (`... --cenas prompts/epNN-cenas.md 7`). Depois refaça o quadro.html.
- Uma imagem não custa nada. Um vídeo custa crédito. Corrija aqui.

## 5. Regra do dinheiro — depois PARE

Nunca chame o Kling antes do OK do usuário no chat.

```bash
python3 ferramentas/episodio.py plano NN            # --res 1080p ou --so 1,2 se pedirem
python3 ferramentas/kling.py video/epNN/plano.json --seco
```

- Mostre: número de clipes, segundos, resolução, créditos estimados e o saldo.
- Ofereça um teste curto antes (`--so 1,2`, dois clipes).
- **PARE** e espere o OK. Se limitarem ("só 8 cenas"), refaça o plano com `--so` e mostre o novo preço. Se disserem "agora não", anote no `notas-da-serie.md`.
- **Depois do OK**, rode em segundo plano, citando as palavras do usuário:

  ```bash
  python3 ferramentas/kling.py video/epNN/plano.json --aprovado="<as palavras do usuário>"
  ```

- Clipe que falhou geralmente não cobra; rodar de novo pula os prontos. Clipe que veio errado custa para refazer: pergunte antes.

## 6. Dublagem (voz em português)

O som nativo do gerador fala português com sotaque ou troca para inglês. A boca serve de régua: cada fala é regravada com a voz do personagem e encaixada no tempo da boca.

```bash
python3 ferramentas/episodio.py dublar NN
```

- Vozes na tabela **Vozes** do `notas-da-serie.md` (um WAV de ~10 s de fala limpa por personagem).
- Se uma cena der "VERIFICAR", assista. Boca abrindo sem som é o defeito nº 1: encurte a fala ou use reticências e duble de novo (apague `cena-XX-dub.mp4`).

## 7. Montagem

```bash
python3 ferramentas/episodio.py montar NN
```

Corta cada cena no tempo do storyboard, mostra o nome de cada pessoa na primeira vez que ela aparece (tabela **Nomes na tela**), põe a legenda em grupos de até 3 palavras acima dos botões do app e congela o último quadro em preto e branco com o cartão final.

**Confira:** tire 3 quadros com ffmpeg (o primeiro nome, uma legenda, o congelado) e olhe. Ouça o episódio inteiro. Entregue `video/epNN/epNN-final.mp4`. O que aparece em tela (linhas `Tela:`), música e efeitos não entram sozinhos: liste o que falta.

## 8. Atualizar notas-da-serie.md

Atualize **Situação**, **História até aqui** (uma linha), **Fios abertos**, **Nomes na tela**, **Vozes**, **Lições** (só novas) e **Gastos** (real do `gastos.json`; se não houver, a estimativa, dita como estimativa).

Depois, em poucas linhas: o que foi feito, quanto custou, o que ainda depende do usuário. Pare.
