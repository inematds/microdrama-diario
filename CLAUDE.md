# CLAUDE.md — microdrama-diario

Kit público: micronovela vertical diária com Claude Code (roteiro + 5 regras) → storyboard Codex → Kling pela assinatura → dublagem PT local → montagem.

- Conta/autor dos commits: `inematds <inematds@gmail.com>`. Público em `inematds/microdrama-diario`; guia em `guia/` (GitHub Pages, raiz do main).
- `serie-modelo/` é a fonte das ferramentas; os `exemplos/*/ferramentas/` são cópias — mudou uma, copie para os exemplos no mesmo commit.
- Kling gasta crédito: nunca gerar sem o OK do Nei (ou do usuário) no chat; `kling.py` exige `--aprovado`.
- Sem fonte: nada de autor, comunidade ou aula de terceiros em nenhum arquivo.
- Vozes dos exemplos (`exemplos/*/vozes/*.wav`) não vão para o git.
- README tem a seção "O processo, do início ao fim": mudou o fluxo, atualize no mesmo commit.

## Self-learning

Quando o Nei corrigir algo, ou você pegar um erro seu: antes de seguir, acrescente a lição como uma linha no TOPO da seção Lessons abaixo.

## Lessons

- A voz gerada pode repetir palavra ("hoje, hoje", 13/11/2026): confira `cena-XX-palavras.json` antes de montar; para refazer, apague `cena-XX-dub.mp4` (o `dublar` pula cena já dublada) e rode `dublar NN --so X`.
- Ajuste de tamanho de texto no `png_texto` mede só a LARGURA, nunca a posição: nomes na tela são ancorados à esquerda e encolhiam até 24 px (13/11/2026).
- Fala nativa do Kling em PT sai em inglês ou com sotaque (teste 13/11/2026: whisper detectou inglês). Por isso a dublagem é obrigatória; `dublar.py` com `--gap 1.5` (um bloco por fala) evita fatiar o texto errado.
- Vídeo local (H3/LTX) no GB10 derrubou a máquina em 12/11/2026: o kit não usa vídeo local.
