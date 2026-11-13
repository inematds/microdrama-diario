#!/usr/bin/env python3
"""Tempo de cada palavra dita num clipe (faster-whisper, CPU) -> JSON [{"p":..., "ini":..., "fim":...}].
Usado pelo episodio.py dublar para a legenda aparecer junto com a fala.

  python3 ferramentas/palavras.py video/ep01/cena-03-dub.mp4 video/ep01/cena-03-palavras.json [pt|en|es…]
"""
import json, sys
from faster_whisper import WhisperModel

if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
lingua = sys.argv[3] if len(sys.argv) == 4 else 'pt'
modelo = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = modelo.transcribe(sys.argv[1], language=lingua, word_timestamps=True)
saida = [{'p': w.word.strip(), 'ini': round(w.start, 2), 'fim': round(w.end, 2)} for s in segs for w in (s.words or [])]
open(sys.argv[2], 'w').write(json.dumps(saida, ensure_ascii=False))
print(f'{len(saida)} palavras -> {sys.argv[2]}')
