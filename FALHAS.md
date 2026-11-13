# FALHAS — microdrama-diario

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 13/11/2026 | voz gerada repetiu palavra ("hoje, hoje") na cena 6 do entregador | conferir `cena-XX-palavras.json` antes de montar (linha no checklist antes-de-postar) | infra |
| 13/11/2026 | ajuste de tamanho do texto media a posição: nomes na tela (ancorados à esquerda) encolheram a 24 px | medir só a largura do texto | prompt |
| 13/11/2026 | título longo da série cortado nas bordas do quadro final | `png_texto` encolhe o texto até caber na largura | prompt |
| 13/11/2026 | dublagem-compasso forçava `--lang pt` no áudio em inglês do Kling → voz em 0 s | trocar por `dublar_cena.py` (janela da boca sem forçar idioma) | prompt |
| 12/11/2026 | vídeo local (H3/LTX) derrubou a máquina | kit não usa vídeo local; Kling pela assinatura | infra |
