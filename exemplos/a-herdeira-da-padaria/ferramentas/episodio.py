#!/usr/bin/env python3
"""Ferramentas do episódio da sua micronovela vertical. Nenhum comando daqui gasta crédito.

  python3 ferramentas/episodio.py quadro NN
      storyboard/epNN/quadro.html: uma página com todos os quadros iniciais, tempo, ação e fala, para revisar.
  python3 ferramentas/episodio.py plano NN [--res 720p|1080p] [--so 1,2,7b] [--modelo kling-video-v3_0]
      video/epNN/plano.json para o ferramentas/kling.py (uma cena = um clipe image-to-video com som) e a estimativa de créditos.
  python3 ferramentas/episodio.py dublar NN [--so 1,2]
      Troca a fala de cada clipe pela voz em português do personagem (tabela "Vozes" do notas-da-serie.md),
      encaixada no tempo da boca. Gera video/epNN/cena-XX-dub.mp4 e cena-XX-palavras.json (tempo de cada palavra).
  python3 ferramentas/episodio.py montar NN [--so 1,2]
      video/epNN/epNN-final.mp4 1080x1920: cenas cortadas no tempo do storyboard, nome na tela na primeira vez que
      a pessoa aparece, legenda de até 3 palavras acima dos botões do app, último quadro congelado em preto e branco.

Entradas: prompts/epNN-cenas.md (cenas, tempos, Refs, ELENCO, FALA), notas-da-serie.md (tabelas "Nomes na tela" e "Vozes"),
storyboard/epNN/cena-XX.png, video/epNN/cena-XX.mp4.
"""
import html, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

SERIE = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 24
LEGENDA_BASE = 1400          # a legenda termina aqui (px do topo): acima da legenda/botões do app
COLUNA_DIREITA = 130         # px livres à direita (coluna de botões do app)
CREDITOS_POR_S = {'720p': 9, '1080p': 15}   # kling-video-v3_0 com som: 720p medido (45 créditos / 5 s); 1080p estimado
AMARELO, PRETO = '#FACC15', '#0c0c10'


# ---------- leitura ----------

def segundos(t):
    m, s = t.split(':')
    return int(m) * 60 + int(s)


def chave(cena_id):
    m = re.match(r'(\d+)(\w*)', cena_id)
    return f'cena-{int(m[1]):02d}{m[2]}'


def campo(bloco, nome):
    m = re.search(rf'^{nome}: (.*)$', bloco, re.M)
    return m[1].strip() if m else ''


def fala(texto):
    """'LÚCIA: "texto" — dita em …' -> ('lúcia', 'texto'); 'nenhuma' -> ('', '')."""
    m = re.match(r'([^:"]+):\s*"([^"]+)"', texto)
    return (m[1].strip().lower(), m[2].strip()) if m else ('', '')


def ler_cenas(nn):
    arq = SERIE / 'prompts' / f'ep{nn}-cenas.md'
    if not arq.exists():
        sys.exit(f'Não achei {arq.relative_to(SERIE)}')
    cenas = []
    for m in re.finditer(r'^### Cena (\w+) — (\d+:\d\d)–(\d+:\d\d)([^\n]*)\n(.*?)(?=^### |\Z)', arq.read_text(), re.M | re.S):
        cid, a, b, resto, corpo = m.groups()
        video = re.search(r'Vídeo:\n```\n(.*?)```', corpo, re.S)
        quadro = re.search(r'Quadro inicial:\n```\n(.*?)```', corpo, re.S)
        v = video[1].strip() if video else ''
        quem, linha = fala(campo(v, 'FALA'))
        cenas.append(dict(id=cid, chave=chave(cid), ini=segundos(a), fim=segundos(b), tempo=f'{a}–{b}',
                          reserva='só se' in resto, principal=re.match(r'\d+', cid)[0],
                          refs=(re.search(r'\*\*Refs:\*\* (.+)', corpo) or [None, ''])[1],
                          quadro=quadro[1].strip() if quadro else '', video=v,
                          elenco=campo(v, 'ELENCO'), acao=campo(v, 'AÇÃO'), quem=quem, linha=linha,
                          tela=(re.search(r'^Tela: (.*)$', corpo, re.M) or [None, ''])[1]))
    if not cenas:
        sys.exit(f'Nenhuma cena em {arq.name}')
    return cenas


def titulo_serie():
    m = re.search(r'\*\*Título da série:\*\*\s*(.+)', (SERIE / 'briefing.md').read_text()) if (SERIE / 'briefing.md').exists() else None
    return m[1].strip() if m else 'Minha Série'


IDIOMAS = {'portug': 'pt', 'ingl': 'en', 'english': 'en', 'espanh': 'es', 'españ': 'es', 'spanish': 'es',
           'franc': 'fr', 'french': 'fr', 'italian': 'it', 'alem': 'de', 'german': 'de'}


def lingua_falas():
    """Linha "**Idioma das falas:**" do briefing.md -> código (pt, en, es, fr, it, de). Sem a linha: pt."""
    m = re.search(r'\*\*Idioma das falas:\*\*\s*(.+)', (SERIE / 'briefing.md').read_text()) if (SERIE / 'briefing.md').exists() else None
    texto = m[1].strip().lower() if m else ''
    return next((cod for chave, cod in IDIOMAS.items() if chave in texto), 'pt')


def tabela(secao):
    notas = SERIE / 'notas-da-serie.md'
    if not notas.exists():
        return []
    s = re.search(rf'^## {secao}\n(.*?)(?=^## |\Z)', notas.read_text(), re.M | re.S)
    linhas = []
    for row in re.findall(r'^\|(.+)\|\s*$', s[1] if s else '', re.M):
        c = [x.strip() for x in row.split('|')]
        if not c[0] or set(c[0]) <= set('-: ') or c[0] in ('Nome', 'Personagem'):
            continue
        linhas.append(c)
    return linhas


def nomes_na_tela(ep):
    cartoes = {}
    for c in tabela('Nomes na tela'):
        faixa = c[2] if len(c) > 2 else ''
        m = re.match(r'(\d*)\s*-\s*(\d*)$', faixa) if faixa else None
        lo, hi = (int(m[1] or 1), int(m[2] or 999)) if m else ((int(faixa), int(faixa)) if faixa.isdigit() else (1, 999))
        if lo <= ep <= hi:
            cartoes[c[0].lower()] = c[1]
    return cartoes


def vozes():
    return {c[0].lower(): c[1].strip('` ') for c in tabela('Vozes') if len(c) > 1}


def nomes_elenco(elenco):
    nomes = []
    for item in re.split(r',\s*|\s+e\s+', elenco.split(', e mais ninguém')[0].split(' e mais ninguém')[0]):
        if re.search(r'\((só|apenas)\b', item):
            continue  # só a mão, o sapato, as costas: ainda não é o "encontro"
        n = re.sub(r'\(.*', '', item).strip().lower()
        if n:
            nomes.append(n)
    return nomes


# ---------- quadro (storyboard) ----------

def quadro(nn):
    cenas = ler_cenas(nn)
    pasta = SERIE / 'storyboard' / f'ep{nn}'
    pasta.mkdir(parents=True, exist_ok=True)
    cards = []
    for c in cenas:
        img = pasta / f'{c["chave"]}.png'
        pic = f'<img src="{img.name}" loading="lazy">' if img.exists() else '<div class="falta">sem quadro ainda</div>'
        tag = ' <span class="tag">reserva</span>' if c['reserva'] else ''
        f = f'<p class="fala"><b>{html.escape(c["quem"].upper())}:</b> “{html.escape(c["linha"])}”</p>' if c['linha'] else ''
        cards.append(f'<figure>{pic}<figcaption><b>Cena {html.escape(c["id"])}</b> · {c["tempo"]}{tag}'
                     f'<p>{html.escape(c["acao"])}</p>{f}'
                     + (f'<p class="tela">Tela: {html.escape(c["tela"])}</p>' if c['tela'] else '') + '</figcaption></figure>')
    feitos = sum((pasta / f'{c["chave"]}.png').exists() for c in cenas)
    pagina = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo_serie())} — storyboard ep {int(nn)}</title><style>
:root{{--bg:#f4f4f5;--ink:#0c0c10;--muted:#5b5b66;--card:#fff;--line:#e4e4e7}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0c0c10;--ink:#f4f4f5;--muted:#a1a1aa;--card:#18181b;--line:#27272a}}}}
body{{margin:0;padding:24px 16px;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,sans-serif}}
h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--muted);margin:0 0 20px}}
.grade{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
img,.falta{{width:100%;aspect-ratio:9/16;object-fit:cover;display:block;background:#0002}}
.falta{{display:flex;align-items:center;justify-content:center;color:var(--muted)}}
figcaption{{padding:10px 12px}} p{{margin:6px 0 0}} .fala{{font-style:italic}} .tela{{color:var(--muted);font-size:13px}}
.tag{{background:{AMARELO};color:#000;border-radius:4px;padding:0 5px;font-size:12px}}
</style></head><body><h1>{html.escape(titulo_serie())} — Episódio {int(nn)} · storyboard</h1>
<p class="sub">{feitos} de {len(cenas)} quadros prontos. Confira rosto, detalhe marcante, mãos, uma ação por cena, ninguém a mais, 9:16.</p>
<div class="grade">{"".join(cards)}</div></body></html>'''
    (pasta / 'quadro.html').write_text(pagina)
    print(f'storyboard/ep{nn}/quadro.html: {feitos} de {len(cenas)} quadros')


# ---------- plano (preço antes de gastar) ----------

def plano(nn, res='720p', so=None, modelo='kling-video-v3_0'):
    cenas = ler_cenas(nn)
    pasta_q = SERIE / 'storyboard' / f'ep{nn}'
    passos, faltam, total = [], [], 0
    for c in cenas:
        if (so and c['id'] not in so) or (not so and c['reserva']):
            continue
        img = pasta_q / f'{c["chave"]}.png'
        if not img.exists():
            faltam.append(c['id']); continue
        dur = min(15, max(3, math.ceil(c['fim'] - c['ini'])))
        total += dur
        passos.append({'id': c['chave'], 'modelo': modelo, 'imagem': str(img.relative_to(SERIE)), 'prompt': c['video'],
                       'duracao': dur, 'resolucao': res, 'som': True})
    if faltam:
        print(f'Sem quadro inicial na(s) cena(s) {", ".join(faltam)}: ficaram fora do plano.')
    if not passos:
        sys.exit('Nada para planejar.')
    creditos = total * CREDITOS_POR_S[res]
    pasta = SERIE / 'video' / f'ep{nn}'
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / 'plano.json').write_text(json.dumps({'titulo': f'Episódio {int(nn)}', 'creditos_estimados': creditos,
                                                  'teto_creditos': round(creditos * 1.2), 'passos': passos}, indent=1, ensure_ascii=False))
    print(f'video/ep{nn}/plano.json: {len(passos)} clipes, {total} s em {res}, cerca de {creditos} créditos do Kling '
          f'({CREDITOS_POR_S[res]}/s com som). Estimativa: o saldo real aparece em `kling account`.')


# ---------- dublar (voz em português, no tempo da boca) ----------

def dublar(nn, so=None):
    cenas = ler_cenas(nn)
    pasta = SERIE / 'video' / f'ep{nn}'
    mapa = vozes()
    dub = Path(__file__).parent / 'dublar_cena.py'
    env = os.environ.get('CHATTERBOX_ENV', 'chatterbox')
    lingua = lingua_falas()
    print(f'  idioma das falas: {lingua} (briefing.md)')
    falhas = []
    for c in cenas:
        if c['reserva'] or (so and c['id'] not in so):
            continue
        clipe, saida = pasta / f'{c["chave"]}.mp4', pasta / f'{c["chave"]}-dub.mp4'
        if not clipe.exists():
            print(f'  {c["chave"]}: sem clipe ainda'); continue
        if saida.exists():
            print(f'  {c["chave"]}: já dublada'); continue
        if not c['linha']:
            shutil.copy(clipe, saida)   # sem fala: fica o som do próprio clipe
            print(f'  {c["chave"]}: sem fala (som do clipe)'); continue
        ref = next((v for k, v in mapa.items() if c['quem'].startswith(k)), None)
        if not ref:
            sys.exit(f'Sem voz para "{c["quem"]}" na tabela "Vozes" do notas-da-serie.md')
        ref = Path(ref).expanduser()
        if not ref.is_absolute():
            ref = SERIE / ref
        cmd = ['conda', 'run', '--no-capture-output', '-n', env, 'python3', str(dub), '--video', str(clipe),
               '--texto', c['linha'], '--ref', str(ref), '--out', str(saida), '--workdir', str(pasta / '.dub' / c['chave']), '--lingua', lingua]
        r = subprocess.run(cmd, capture_output=True, text=True)
        (pasta / f'{c["chave"]}-dub.log').write_text(r.stdout + r.stderr)
        ultima = ([l for l in r.stdout.splitlines() if l.startswith(('ok', 'VERIFICAR'))] or ['FALHOU'])[-1]
        print(f'  {c["chave"]}: {c["quem"]} — {ultima.split(" -> ")[0]}', flush=True)
        if not saida.exists():
            falhas.append(c['chave'])
            continue
        palavras = pasta / f'{c["chave"]}-palavras.json'
        subprocess.run(['conda', 'run', '-n', env, 'python3', str(Path(__file__).parent / 'palavras.py'), str(saida), str(palavras), lingua],
                       capture_output=True, text=True)
    print('Falharam: ' + (', '.join(falhas) if falhas else 'nenhuma'))


# ---------- montar ----------

def fonte(tam):
    from PIL import ImageFont
    for f in (os.environ.get('FONTE_TITULO', ''), str(Path.home() / '.local/share/fonts/Montserrat-Black.ttf'),
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if f and Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def png_texto(destino, pecas):
    """pecas: [(texto, tamanho, cor, x, y, ancora)] com contorno preto -> PNG 1080x1920 transparente."""
    from PIL import Image, ImageDraw
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for texto, tam, cor, x, y, ancora in pecas:
        while tam > 24:  # texto mais largo que a tela (menos 80 px de cada lado) encolhe até caber
            l, _, r, _ = d.textbbox((x, y), texto, font=fonte(tam), anchor=ancora, stroke_width=max(4, tam // 9))
            if r - l <= W - 160:
                break
            tam -= 4
        d.text((x, y), texto, font=fonte(tam), fill=cor, anchor=ancora, stroke_width=max(4, tam // 9), stroke_fill=PRETO)
    img.save(destino)
    return destino


def png_tela(destino, texto):
    """O que aparece num celular, papel ou placa (linha `Tela:` da cena): cartão branco no alto do quadro."""
    from PIL import Image, ImageDraw
    import textwrap
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = fonte(44)
    linhas = textwrap.wrap(texto, 30)
    alto = 60 + 58 * len(linhas)
    x0, y0 = 90, 330
    d.rounded_rectangle((x0, y0, W - x0 - COLUNA_DIREITA // 2, y0 + alto), 28, fill=(255, 255, 255, 236), outline=AMARELO, width=6)
    for i, l in enumerate(linhas):
        d.text((x0 + 40, y0 + 34 + 58 * i), l, font=f, fill=PRETO)
    img.save(destino)
    return destino


def grupos(linha, tempos, dur):
    """Legenda em grupos de até 3 palavras (≤ 22 caracteres), no tempo das palavras ditas; sem tempos, divide igual."""
    palavras = linha.split()
    blocos, atual = [], []
    for p in palavras:
        if atual and (len(atual) == 3 or len(' '.join(atual + [p])) > 22):
            blocos.append(atual); atual = []
        atual.append(p)
        if re.search(r'[.!?…]$', p):
            blocos.append(atual); atual = []
    if atual:
        blocos.append(atual)
    saida, i = [], 0
    if tempos and len(tempos) >= len(palavras) * 0.6:
        n = len(tempos)
        for b in blocos:
            a = tempos[min(n - 1, round(i * n / len(palavras)))]['ini']
            z = tempos[min(n - 1, round((i + len(b)) * n / len(palavras)) - 1)]['fim']
            saida.append((' '.join(b), max(0.05, a - 0.05), min(dur - 0.05, z + 0.15)))
            i += len(b)
    else:
        passo = (dur - 0.3) / max(1, len(blocos))
        saida = [(' '.join(b), 0.15 + k * passo, 0.15 + (k + 1) * passo) for k, b in enumerate(blocos)]
    for k in range(len(saida) - 1):   # sem sobreposição
        t, a, z = saida[k]
        saida[k] = (t, a, min(z, saida[k + 1][1]))
    return saida


def sonda(f):
    p = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type',
                                            '-of', 'json', str(f)]))
    return float(p['format']['duration']), any(s['codec_type'] == 'audio' for s in p['streams'])


def segmento(clipe, dur, camadas, saida):
    tam, tem_audio = sonda(clipe)
    args = ['ffmpeg', '-v', 'error', '-y', '-i', str(clipe)]
    for png, _, _ in camadas:
        args += ['-i', str(png)]
    if not tem_audio:
        args += ['-f', 'lavfi', '-t', f'{dur:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
    f = (f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},'
         f'tpad=stop_mode=clone:stop_duration={max(0, dur - tam) + 1:.3f},trim=duration={dur:.3f},setpts=PTS-STARTPTS[v0];')
    for i, (_, a, z) in enumerate(camadas, 1):
        f += f"[v{i - 1}][{i}:v]overlay=0:0:enable='between(t,{a:.2f},{z:.2f})'[v{i}];"
    au = '0:a' if tem_audio else f'{len(camadas) + 1}:a'
    f += (f'[{au}]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={dur:.3f},'
          f'afade=t=out:st={max(0, dur - 0.12):.3f}:d=0.12,asetpts=PTS-STARTPTS[a]')
    args += ['-filter_complex', f, '-map', f'[v{len(camadas)}]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18',
             '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', str(saida)]
    subprocess.run(args, check=True)


def montar(nn, so=None):
    cenas = [c for c in ler_cenas(nn) if not c['reserva']]
    ep = int(nn)
    cartoes = nomes_na_tela(ep)
    pasta = SERIE / 'video' / f'ep{nn}'
    trab = pasta / 'montagem'
    trab.mkdir(parents=True, exist_ok=True)
    ordem = []
    for c in cenas:
        if so and c['id'] not in so:
            continue
        clipe = next((p for p in (pasta / f'{c["chave"]}-dub.mp4', pasta / f'{c["chave"]}.mp4') if p.exists()), None)
        if clipe:
            ordem.append((c, clipe))
        else:
            print(f'  cena {c["id"]}: sem clipe, ficou de fora')
    if not ordem:
        sys.exit(f'Nenhum clipe em video/ep{nn}/ ainda.')
    vistos, segs = set(), []
    for n, (c, clipe) in enumerate(ordem):
        dur = c['fim'] - c['ini']
        camadas = []
        for nome in nomes_elenco(c['elenco']):
            cartao = next((v for k, v in cartoes.items() if nome.startswith(k)), None)
            if cartao and nome not in vistos:
                vistos.add(nome)
                quem, _, papel = cartao.partition(' — ')
                y = 300 + 200 * len(camadas)
                png = png_texto(trab / f'{c["chave"]}-nome-{len(camadas)}.png',
                                [(quem.upper(), 92, AMARELO, 70, y, 'la'), (papel, 44, '#ffffff', 74, y + 108, 'la')])
                camadas.append((png, 0.3, min(dur - 0.2, 3.0)))
        if c['tela']:
            png = png_tela(trab / f'{c["chave"]}-tela.png', c['tela'].strip('"“” '))
            camadas.append((png, 0.4, dur - 0.1))
        if c['linha']:
            pj = pasta / f'{c["chave"]}-palavras.json'
            tempos = json.loads(pj.read_text()) if pj.exists() else []
            for k, (texto, a, z) in enumerate(grupos(c['linha'], tempos, dur)):
                png = png_texto(trab / f'{c["chave"]}-leg-{k}.png',
                                [(texto, 76, '#ffffff', (W - COLUNA_DIREITA) // 2 + 20, LEGENDA_BASE, 'ms')])
                camadas.append((png, a, z))
        saida = trab / f'{n:02d}-{c["chave"]}.mp4'
        segmento(clipe, dur, camadas, saida)
        segs.append(saida)
        print(f'  cena {c["id"]:>4}  {dur:4.1f} s' + ('  + nome' if any('-nome-' in str(x[0]) for x in camadas) else ''), flush=True)
    if not so:   # congelado em preto e branco + cartão final
        clipe = ordem[-1][1]
        dur = ordem[-1][0]['fim'] - ordem[-1][0]['ini']
        ultimo = trab / 'ultimo.png'
        em = max(0.0, min(dur, sonda(clipe)[0]) - 0.08)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{em:.3f}', '-i', str(clipe), '-frames:v', '1', '-update', '1',
                        '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', str(ultimo)], check=True)
        fim = png_texto(trab / 'cartao-final.png', [(titulo_serie().upper(), 84, '#ffffff', W // 2, 860, 'ms'),
                                                     (f'EPISÓDIO {ep}', 54, AMARELO, W // 2, 950, 'ms'),
                                                     ('continua…', 46, '#ffffff', W // 2, 1030, 'ms')])
        congel = trab / f'{len(segs):02d}-congelado.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '2.5', '-i', str(ultimo), '-i', str(fim),
                        '-f', 'lavfi', '-t', '2.5', '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
                        f'[0:v]hue=s=0,setsar=1,fps={FPS}[g];[g][1:v]overlay=0:0[v]', '-map', '[v]', '-map', '2:a',
                        '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k',
                        '-ar', '48000', str(congel)], check=True)
        segs.append(congel)
    lista = trab / 'lista.txt'
    lista.write_text(''.join(f"file '{p}'\n" for p in segs))
    final = pasta / (f'ep{nn}-cenas-{"-".join(so)}.mp4' if so else f'ep{nn}-final.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista), '-c:v', 'copy',
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(final)], check=True)
    print(f'video/ep{nn}/{final.name}: {sonda(final)[0]:.1f} s, {len(ordem)} cenas' + ('' if so else ' + 2,5 s congelado'))


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ('quadro', 'plano', 'dublar', 'montar'):
        sys.exit(__doc__)
    nn = f'{int(a[1]):02d}'
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    so = [x.strip() for x in opt('--so').split(',')] if opt('--so') else None
    if a[0] == 'quadro':
        quadro(nn)
    elif a[0] == 'plano':
        plano(nn, opt('--res', '720p'), so, opt('--modelo', 'kling-video-v3_0'))
    elif a[0] == 'dublar':
        dublar(nn, so)
    else:
        montar(nn, so)


if __name__ == '__main__':
    main()
