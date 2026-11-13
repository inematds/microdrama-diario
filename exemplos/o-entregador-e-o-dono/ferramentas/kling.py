#!/usr/bin/env python3
"""Gera os clipes do plano no Kling, pela sua assinatura (CLI oficial `kling`, logado com `kling login`).
GASTA CRÉDITOS. Só roda com --aprovado="<as palavras do seu OK>", depois de ver o plano e o preço.

  python3 ferramentas/kling.py video/ep01/plano.json --seco
      Mostra clipes, segundos, créditos estimados e o seu saldo. Não chama nada pago.
  python3 ferramentas/kling.py video/ep01/plano.json --aprovado="ok, pode gerar as 11 cenas"
      Gera os clipes (2 por vez), salva a resposta bruta de cada pedido em video/ep01/.kling/ antes de ler,
      baixa video/ep01/cena-XX.mp4 e anota tudo em video/ep01/gastos.json.

- Clipe que já existe é pulado: dá para rodar de novo depois de uma falha sem pagar duas vezes.
- Para no meio se o saldo cair abaixo do teto do plano.
- KLING_BIN=/caminho/do/kling escolhe o executável (padrão: ~/.npm-global/bin/kling, senão o do PATH).
"""
import json, os, re, shutil, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

SERIE = Path(__file__).resolve().parent.parent
JUNTOS = 2


def kling_bin():
    if os.environ.get('KLING_BIN'):
        return os.environ['KLING_BIN']
    novo = Path.home() / '.npm-global' / 'bin' / 'kling'
    return str(novo) if novo.exists() else (shutil.which('kling') or 'kling')


def saldo():
    try:
        r = subprocess.run([kling_bin(), 'account'], capture_output=True, text=True, timeout=60)
        m = re.search(r'"availableRemainCredits":\s*([\d.]+)', r.stdout)
        return float(m[1]) if m else None
    except Exception:
        return None


def gerar(passo, pasta):
    destino = pasta / f'{passo["id"]}.mp4'
    if destino.exists():
        return passo['id'], 'já existe'
    bruto = pasta / '.kling' / f'{passo["id"]}.json'
    bruto.parent.mkdir(parents=True, exist_ok=True)
    cmd = [kling_bin(), 'image_to_video', '--model', passo['modelo'], '--image', str(SERIE / passo['imagem']),
           '--duration', str(passo['duracao']), '--resolution', passo['resolucao'],
           '--enable_audio', 'true' if passo.get('som', True) else 'false', '--poll', '900', passo['prompt']]
    inicio = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1000)
    bruto.write_text(r.stdout + ('\n' + r.stderr if r.stderr else ''))   # guarda antes de ler: o pedido já foi cobrado
    urls = re.findall(r'"url_without_watermark":\s*"([^"]+\.mp4[^"]*)"', r.stdout) or re.findall(r'"url":\s*"([^"]+\.mp4[^"]*)"', r.stdout)
    if not urls:
        gid = re.search(r'"generation_id":\s*"([^"]+)"', r.stdout)
        return passo['id'], 'FALHOU' + (f' (generation_id {gid[1]} — consulte com `kling query_tasks`)' if gid else f': {r.stdout[-300:]}')
    req = urllib.request.Request(urls[0], headers={'User-Agent': 'Mozilla/5.0'})
    destino.write_bytes(urllib.request.urlopen(req, timeout=300).read())
    return passo['id'], f'pronto em {time.time() - inicio:.0f} s'


def main():
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        sys.exit(__doc__)
    plano_arq = Path(a[0])
    plano = json.loads(plano_arq.read_text())
    pasta = plano_arq.parent
    aprovado = next((x.split('=', 1)[1] for x in a if x.startswith('--aprovado=')), None)
    passos = plano['passos']
    faltam = [p for p in passos if not (pasta / f'{p["id"]}.mp4').exists()]
    seg = sum(p['duracao'] for p in faltam)
    s = saldo()
    print(f'{plano["titulo"]}: {len(passos)} clipes no plano, {len(faltam)} a gerar ({seg} s). '
          f'Estimativa do plano: {plano["creditos_estimados"]} créditos. Saldo: {s if s is not None else "?"}')
    if '--seco' in a:
        for p in passos:
            print(f'  {p["id"]}: {p["duracao"]} s {p["resolucao"]} {p["modelo"]}' + ('  (pronto)' if p not in faltam else ''))
        return
    if not aprovado:
        sys.exit('Regra do dinheiro: mostre o plano e o preço e espere o OK. Depois rode com --aprovado="<as palavras do OK>".')
    if s is not None and s < plano['teto_creditos']:
        sys.exit(f'Saldo {s} abaixo do teto do plano ({plano["teto_creditos"]}). Nada foi gerado.')
    gastos_arq = pasta / 'gastos.json'
    gastos = json.loads(gastos_arq.read_text()) if gastos_arq.exists() else []
    with ThreadPoolExecutor(JUNTOS) as pool:
        resultados = list(pool.map(lambda p: gerar(p, pasta), faltam))
    for cid, res in resultados:
        print(f'  {cid}: {res}')
    depois = saldo()
    gastos.append({'quando': datetime.now().isoformat(timespec='seconds'), 'aprovado': aprovado, 'clipes': len(faltam),
                   'segundos': seg, 'saldo_antes': s, 'saldo_depois': depois,
                   'gasto_real': round(s - depois, 1) if s is not None and depois is not None else None})
    gastos_arq.write_text(json.dumps(gastos, indent=1, ensure_ascii=False))
    print(f'Saldo depois: {depois}. Gasto real anotado em {gastos_arq.relative_to(SERIE) if gastos_arq.is_relative_to(SERIE) else gastos_arq}.')
    if any(r.startswith('FALHOU') for _, r in resultados):
        sys.exit(1)


if __name__ == '__main__':
    main()
