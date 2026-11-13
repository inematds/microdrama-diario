#!/usr/bin/env python3
"""Imagens da série pelo Codex CLI (ferramenta de imagem do Codex, no seu plano do ChatGPT — sem custo extra).

  python3 ferramentas/figuras.py [nome ...]
      Fichas de referência de prompts/fichas.md -> fichas/<nome>.png
  python3 ferramentas/figuras.py --cenas prompts/ep01-cenas.md [3 7b ...]
      Quadros iniciais do storyboard -> storyboard/ep01/cena-03.png (anexa as fichas da linha **Refs:** de cada cena)

- Pula imagens que já existem (apague uma para refazer).
- No máximo 2 Codex ao mesmo tempo. Uma ficha que anexa outra espera a outra ficar pronta.
- Cenas reserva ("só se a cena N falhar") só saem quando você pede pelo número.
- CODEX_BIN=/caminho/do/codex escolhe o executável (padrão: ~/.npm-global/bin/codex, senão o `codex` do PATH).
"""
import os, re, shutil, signal, subprocess, sys, time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

SERIE = Path(__file__).resolve().parent.parent
FICHAS = SERIE / 'fichas'
MAX_JUNTOS = 2
LIMITE_S = 480
RESPOSTA = '\nQuando a imagem estiver salva, responda só com o caminho completo do arquivo salvo.'
INTRO_CENA = ('Use sua ferramenta de geração de imagem. Crie UMA imagem vertical 9:16: um único fotograma de filme, não uma ficha. '
              'As imagens anexadas são fichas de referência: mantenha cada rosto, cabelo, roupa, detalhe marcante, lugar e objeto '
              'exatamente como aparecem nelas, mas não copie o layout da ficha, os painéis nem o fundo cinza. '
              'Sem texto, sem legendas, sem logotipos. ')


def codex_bin():
    if os.environ.get('CODEX_BIN'):
        return os.environ['CODEX_BIN']
    novo = Path.home() / '.npm-global' / 'bin' / 'codex'
    return str(novo) if novo.exists() else (shutil.which('codex') or 'codex')


def chave(cena_id):
    m = re.match(r'(\d+)(\w*)', cena_id)
    return f'cena-{int(m[1]):02d}{m[2]}'


def tarefas_fichas():
    texto = (SERIE / 'prompts' / 'fichas.md').read_text()
    tarefas = {}
    for m in re.finditer(r'^### ([a-z0-9-]+)\n(.*?)```\n(.*?)```', texto, re.M | re.S):
        nome, entre, prompt = m.groups()
        tarefas[nome] = {'prompt': 'Use sua ferramenta de geração de imagem. Crie UMA imagem. ' + prompt.strip(),
                         'anexos': [SERIE / a for a in re.findall(r'anexar: (fichas/[\w.-]+)', entre)],
                         'destino': FICHAS / f'{nome}.png', 'reserva': False}
    if not tarefas:
        sys.exit('Nenhuma ficha em prompts/fichas.md (formato: "### nome" + bloco ``` com o prompt).')
    return tarefas


def tarefas_cenas(arquivo):
    caminho = Path(arquivo) if Path(arquivo).is_absolute() else SERIE / arquivo
    ep = re.search(r'ep(\d+)', caminho.name)[1]
    pasta = SERIE / 'storyboard' / f'ep{ep}'
    tarefas = {}
    for m in re.finditer(r'^### Cena (\w+) — [^\n]*?(\(só se[^\n]*)?\n(.*?)(?=^### |\Z)', caminho.read_text(), re.M | re.S):
        cena_id, reserva, corpo = m.groups()
        refs = re.search(r'\*\*Refs:\*\* (.+)', corpo)
        quadro = re.search(r'Quadro inicial:\n```\n(.*?)```', corpo, re.S)
        if not quadro:
            sys.exit(f'A cena {cena_id} não tem bloco "Quadro inicial:" em {caminho.name}')
        anexos = [FICHAS / f'{r.strip()}.png' for r in refs[1].split(',') if r.strip()] if refs else []
        faltam = [a.name for a in anexos if not a.exists()]
        if faltam:
            sys.exit(f'A cena {cena_id} precisa de fichas que ainda não existem: {faltam}. Faça as fichas primeiro.')
        tarefas[cena_id] = {'prompt': INTRO_CENA + quadro[1].strip(), 'anexos': anexos,
                            'destino': pasta / f'{chave(cena_id)}.png', 'reserva': bool(reserva)}
    if not tarefas:
        sys.exit(f'Nenhuma cena em {caminho.name} (formato: "### Cena 1 — 0:00–0:05").')
    return tarefas


def gerar(nome, t, logs):
    log, err = logs / f'{t["destino"].stem}.txt', logs / f'{t["destino"].stem}.err.txt'
    cmd = [codex_bin(), 'exec', '--skip-git-repo-check', '-o', str(log)]
    if t['anexos']:
        cmd += ['-i', ','.join(str(a) for a in t['anexos'])]
    cmd.append('-')
    inicio = time.time()
    with open(err, 'w') as e:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=e,
                                text=True, cwd=str(logs), start_new_session=True)
        try:
            proc.communicate(t['prompt'] + RESPOSTA, timeout=LIMITE_S)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            return nome, f'FALHOU: sem resposta em {LIMITE_S // 60} min'
    resposta = log.read_text() if log.exists() else ''
    achados = [p for p in re.findall(r'(/\S+?\.(?:png|jpe?g|webp))', resposta) if Path(p).exists()]
    if not achados:
        return nome, 'FALHOU: ' + (resposta.strip()[:200] or f'sem resposta (veja {err.name})')
    t['destino'].parent.mkdir(parents=True, exist_ok=True)
    if achados[-1].endswith('.png'):
        shutil.copy(achados[-1], t['destino'])
    else:
        from PIL import Image
        Image.open(achados[-1]).save(t['destino'])
    return nome, f'pronta em {time.time() - inicio:.0f} s'


def main():
    args = sys.argv[1:]
    if args[:1] in (['-h'], ['--help']):
        sys.exit(__doc__)
    if args[:1] == ['--cenas']:
        if len(args) < 2:
            sys.exit(__doc__)
        tarefas, nomes = tarefas_cenas(args[1]), args[2:]
    else:
        tarefas, nomes = tarefas_fichas(), args
    desconhecidos = [n for n in nomes if n not in tarefas]
    if desconhecidos:
        sys.exit(f'Nomes desconhecidos: {desconhecidos}. Conhecidos: {list(tarefas)}')
    pedidas = nomes or [n for n, t in tarefas.items() if not t['reserva']]
    pasta = tarefas[pedidas[0]]['destino'].parent if pedidas else FICHAS
    logs = pasta / '.codex-logs'
    logs.mkdir(parents=True, exist_ok=True)
    fila = [n for n in pedidas if not tarefas[n]['destino'].exists()]
    print(f'{len(pedidas)} imagens: {len(pedidas) - len(fila)} já prontas, {len(fila)} a fazer -> {pasta.relative_to(SERIE)}/', flush=True)
    falhas, rodando = set(), {}
    por_arquivo = {t['destino']: n for n, t in tarefas.items()}
    with ThreadPoolExecutor(MAX_JUNTOS) as pool:
        while fila or rodando:
            for n in list(fila):
                if len(rodando) >= MAX_JUNTOS:
                    break
                deps = tarefas[n]['anexos']
                if any(por_arquivo.get(d) in falhas for d in deps):
                    fila.remove(n); falhas.add(n)
                    print(n, 'PULADA: a imagem de referência falhou', flush=True)
                elif all(d.exists() for d in deps):
                    fila.remove(n); rodando[pool.submit(gerar, n, tarefas[n], logs)] = n
            if not rodando:
                for n in fila:
                    falhas.add(n); print(n, 'PULADA: falta a imagem de referência', flush=True)
                break
            prontas, _ = wait(rodando, return_when=FIRST_COMPLETED)
            for f in prontas:
                rodando.pop(f)
                nome, resultado = f.result()
                if resultado.startswith('FALHOU'):
                    falhas.add(nome)
                print(nome, resultado, flush=True)
    print(f'Fim: {len(pedidas) - len(falhas)} de {len(pedidas)} imagens. Falharam: {sorted(falhas) or "nenhuma"}', flush=True)
    sys.exit(1 if falhas else 0)


if __name__ == '__main__':
    main()
