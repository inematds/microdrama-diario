#!/usr/bin/env python3
"""Dubla UMA cena: troca a fala do clipe pela voz do personagem em português, no tempo da boca.
Roda dentro do ambiente conda `chatterbox` (chatterbox-tts + faster-whisper). Chamado pelo episodio.py dublar.

  python3 ferramentas/dublar_cena.py --video cena-03.mp4 --texto "Eu nunca peguei nada." --ref vozes/lucia.wav --out cena-03-dub.mp4

Como funciona:
1. A boca é a régua. O som nativo do gerador fala a frase (às vezes em inglês, às vezes com sotaque);
   o faster-whisper acha onde a fala começa e termina SEM forçar o idioma (forçar português num áudio
   em inglês dá tempos errados).
2. O chatterbox gera algumas tomadas da frase certa com a voz do personagem e fica com a que cabe na
   janela da boca (ajuste de velocidade só entre 0,8× e 1,3×).
3. A voz entra exatamente onde a boca começa. Fora da fala, o clipe fica em silêncio (o som nativo
   tem a fala errada, então não é misturado).
4. Confere: tem voz no começo da janela e não sobra boca mexendo sem som no fim (avisa "VERIFICAR").
Imprime a última linha "ok …" ou "VERIFICAR …".
"""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np

SR = 24000


def sh(cmd):
    subprocess.run(cmd, check=True)


def duracao(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))


def janela_da_boca(wav):
    from faster_whisper import WhisperModel
    m = WhisperModel('medium', device='cpu', compute_type='int8')
    segs, info = m.transcribe(str(wav), word_timestamps=True, vad_filter=True)   # sem language: detecta sozinho
    palavras = [w for s in segs for w in (s.words or []) if w.word.strip()]
    if not palavras:
        return None, info.language
    return (palavras[0].start, palavras[-1].end), info.language


def aparar(x, limiar=0.02):
    k = int(0.01 * SR)
    env = np.array([np.abs(x[i:i + k]).mean() for i in range(0, len(x), k)]) if len(x) else np.array([])
    idx = np.where(env > limiar)[0]
    if not len(idx):
        return x
    return x[max(0, idx[0] * k - 240):min(len(x), (idx[-1] + 1) * k + 480)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', required=True)
    ap.add_argument('--texto', required=True)
    ap.add_argument('--ref', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--tomadas', type=int, default=5)
    ap.add_argument('--workdir')
    ap.add_argument('--lingua', default='pt', help='idioma da fala: pt, en, es, fr, it, de… (padrão pt)')
    a = ap.parse_args()
    video, wk = Path(a.video), Path(a.workdir or Path(a.out).with_suffix('.trab'))
    wk.mkdir(parents=True, exist_ok=True)
    vdur = duracao(video)
    guia = wk / 'guia.wav'
    sh(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-vn', '-ar', '16000', '-ac', '1', str(guia)])
    jan, lingua = janela_da_boca(guia)
    if jan is None:
        jan = (0.3, max(1.0, vdur - 0.5))
        print(f'  sem fala no som nativo: janela padrão {jan[0]:.1f}-{jan[1]:.1f}s')
    ini, fim = jan
    wdur = max(0.6, fim - ini)
    print(f'  boca: {ini:.2f}-{fim:.2f}s ({wdur:.2f}s, som nativo em "{lingua}")')

    import soundfile as sf, torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    modelo = ChatterboxMultilingualTTS.from_pretrained(device='cuda' if torch.cuda.is_available() else 'cpu')
    melhor = None
    for t in range(a.tomadas):
        wav = modelo.generate(a.texto, language_id=a.lingua, audio_prompt_path=a.ref,
                              exaggeration=0.55, cfg_weight=0.6, temperature=0.75)
        x = aparar(wav.squeeze().cpu().numpy())
        dur = len(x) / SR
        r = dur / wdur
        pena = abs(r - 1.0) + (0 if 0.8 <= r <= 1.3 else 5)
        print(f'  tomada {t + 1}: {dur:.2f}s (razão {r:.2f})')
        if melhor is None or pena < melhor[0]:
            melhor = (pena, x, dur)
        if pena < 0.1:
            break
    _, x, dur = melhor
    tempo = max(0.8, min(1.3, dur / wdur))
    final_voz = dur / tempo
    # se a voz (já ajustada) for mais curta que a janela, centraliza um pouco para dividir a sobra
    atraso = ini + max(0.0, (wdur - final_voz) * 0.3)
    if atraso + final_voz > vdur - 0.05:
        atraso = max(0.0, vdur - 0.05 - final_voz)
    voz = wk / 'voz.wav'
    sf.write(str(voz), x, SR)
    trilha = wk / 'trilha.wav'
    ms = int(atraso * 1000)
    sh(['ffmpeg', '-y', '-v', 'error', '-i', str(voz), '-filter_complex',
        f'[0:a]atempo={tempo:.4f},adelay={ms}|{ms},apad=whole_dur={vdur},atrim=0:{vdur},loudnorm=I=-16:TP=-1.5[o]',
        '-map', '[o]', '-ar', '48000', '-ac', '2', str(trilha)])
    sh(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-i', str(trilha), '-map', '0:v', '-map', '1:a',
        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', a.out])
    sobra = (ini + wdur) - (atraso + final_voz)
    estado = 'ok' if sobra <= 0.8 and atraso - ini <= 0.6 else 'VERIFICAR'
    print(f'{estado}: voz {atraso:.2f}-{atraso + final_voz:.2f}s, boca {ini:.2f}-{fim:.2f}s, '
          f'tempo {tempo:.2f}x, boca sem som no fim {max(0, sobra):.2f}s -> {a.out}')


if __name__ == '__main__':
    main()
