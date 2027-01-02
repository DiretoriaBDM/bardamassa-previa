#!/usr/bin/env python3
"""Confere as referências do tour 360. Uso: python3 confere_tour.py RAIZ_DO_SITE
Sai com 1 (e lista os erros) se algo apontar para ponto, setor, canto ou arquivo que não existe."""
import json, os, re, sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else '.'
TOUR = os.path.join(RAIZ, 'tour')
E = []


def erro(m):
    if m not in E: E.append(m)


def ler(*p):
    c = os.path.join(RAIZ, *p)
    if not os.path.isfile(c): erro('arquivo não existe: ' + '/'.join(p)); return ''
    return open(c, encoding='utf-8').read()


def bloco(s, nome):
    """Texto do literal { } ou [ ] que vem depois de 'nome=', respeitando aspas."""
    m = re.search(r'(?:\bvar |\bconst |\blet |,)\s*' + nome + r'\s*=\s*(?=[\[{])', s)
    if not m: erro('não achei ' + nome + ' (mudou o formato do código?)'); return ''
    i, n, q = m.end(), 0, ''
    for j in range(i, len(s)):
        c = s[j]
        if q:
            if c == q and s[j - 1] != '\\': q = ''
        elif c in '"\'': q = c
        elif c in '[{': n += 1
        elif c in ']}':
            n -= 1
            if not n: return s[i:j + 1]
    erro(nome + ' não fecha'); return ''


def dado(t, nome):
    """Literal simples de JavaScript para Python."""
    if not t: return []
    t = re.sub(r"'((?:[^'\\]|\\.)*)'", lambda m: json.dumps(m[1]), t)
    t = re.sub(r'(?<=[\[,:\s-])\.(\d)', r'0.\1', t)
    t = re.sub(r'([{,]\s*)([A-Za-z_]\w*|\d+)\s*:', r'\1"\2":', t)
    try: return json.loads(t)
    except ValueError as x: erro('não consegui ler %s: %s' % (nome, x)); return []


h = ler('tour', 'index.html')
NOS = dado(bloco(h, 'NOS'), 'NOS') or {}
PT = dado(bloco(h, 'PT'), 'PT') or {}
SET = dado(bloco(h, 'SET'), 'SET') or {}
CASA = dado(bloco(h, 'CASA'), 'CASA')
ROT = dado(bloco(h, 'ROT'), 'ROT')
TROCOU = dado(bloco(h, 'TROCOU'), 'TROCOU') or {}
CEL = dado(bloco(h, 'CEL'), 'CEL') or {}
ORDT = bloco(h, 'ORD')
ORD = {k: json.loads(v) for k, v in re.findall(r'(\w+)\s*:\s*(\[[\d,\s]*\])', ORDT)}
ids = set(NOS)


def ponto(n, onde):
    if str(n) not in ids: erro('%s aponta para o ponto %s, que não existe' % (onde, n))


# pontos, setas e planta
for n, d in NOS.items():
    if d['s'] not in SET and d['s'] != 'acesso': erro('ponto %s: setor "%s" não existe' % (n, d['s']))
    if not d.get('n'): erro('ponto %s sem nome' % n)
    for a in d.get('e', []): ponto(a[0], 'seta do ponto %s' % n)
    if n not in PT: erro('ponto %s não está na planta (PT)' % n)
for n in PT: ponto(n, 'planta (PT)')
par = re.search(r'^(\[\[\d+,\d+\](?:,\[\d+,\d+\])*\])\.forEach', h, re.M)
setas = json.loads(par[1]) if par else []
if not par: erro('não achei a lista de ligações [[a,b],...].forEach')
for a, b in setas: ponto(a, 'ligação %s-%s' % (a, b)); ponto(b, 'ligação %s-%s' % (a, b))

# ordem dos lugares
for k, L in ORD.items():
    if k not in SET: erro('ORD: setor "%s" não existe' % k)
    if not L: erro('ORD.%s está vazio' % k)
    for n in L:
        ponto(n, 'ORD.' + k)
        if str(n) in ids and NOS[str(n)]['s'] != k: erro('ORD.%s: ponto %s é do setor %s' % (k, n, NOS[str(n)]['s']))
    if len(set(L)) != len(L): erro('ORD.%s tem ponto repetido' % k)
    for n in ids:
        if NOS[n]['s'] == k and int(n) not in L: erro('ponto %s (%s) ficou fora de ORD' % (n, k))
for k in SET:
    if k != 'casa' and not re.search(r'\b%s\s*:' % k, ORDT): erro('setor %s sem ORD' % k)
    if 'no' in SET[k]: ponto(SET[k]['no'], 'SET.' + k)
    if k != 'casa' and not any(d['s'] == k for d in NOS.values()): erro('setor %s sem nenhum ponto' % k)

# cantos da casa, rótulos, endereços antigos, pontos citados soltos no código
for i, c in enumerate(CASA):
    if c: ponto(c[1], 'CASA[%d] "%s" (#canto-%d)' % (i, c[0], i))
for r in ROT:
    a = r[5] if len(r) > 5 else None
    if isinstance(a, str) and a not in SET: erro('ROT "%s": setor "%s" não existe' % (r[0], a))
    if isinstance(a, int) and not (0 <= a < len(CASA) and CASA[a]): erro('ROT "%s": canto %s não existe' % (r[0], a))
for a, b in TROCOU.items():
    ponto(b, 'TROCOU[%s]' % a)
    if a in ids: erro('TROCOU[%s]: o ponto ainda existe e seria desviado' % a)
m = re.search(r'\(\{(esplanada:\d+,[^}]*)\}\)\[k\]', h)
for k, n in re.findall(r'(\w+):(\d+)', m[1] if m else ''): ponto(n, 'vista de abertura da planta (%s)' % k)

# todos os pontos ligados entre si
if ids:
    viz = {n: {str(a[0]) for a in NOS[n].get('e', [])} for n in ids}
    for a, b in setas:
        viz.get(str(a), set()).add(str(b)); viz.get(str(b), set()).add(str(a))
    ini = str(ORD.get('esplanada', [min(ids)])[0]); vis, fila = {ini}, [ini]
    for n in fila:
        for b in viz.get(n, ()):
            if b in ids and b not in vis: vis.add(b); fila.append(b)
    for n in sorted(ids - vis, key=int): erro('ninguém chega andando ao ponto %s' % n)

# pano.xml, pedaços das fotos, miniaturas e planta
x = ler('tour', 'pano.xml')
pan = dict(re.findall(r'<panorama id="node(\d+)">(.*?)</panorama>', x, re.S))
for n in sorted(ids - set(pan), key=int): erro('ponto %s não está no pano.xml' % n)
m = re.search(r'<tour[^>]*\bstart="node(\d+)"', x)
if m and m[1] not in pan: erro('pano.xml começa no ponto %s, que não existe' % m[1])
for n, t in pan.items():
    for b in re.findall(r'\{node(\d+)\}', t):
        if b not in pan: erro('pano.xml: ponto %s liga ao ponto %s, que não existe' % (n, b))
    u = re.search(r'leveltileurl="([^"]+)"', t); tam = re.search(r'leveltilesize="(\d+)"', t); L = re.findall(r'<level [^>]*width="(\d+)"', t)
    if not (u and tam and L): erro('pano.xml: ponto %s sem dados da foto' % n); continue
    falta = 0
    for l, w in enumerate(reversed(L)):
        q = -(-int(w) // int(tam[1]))
        for f in range(6):
            for c in range(q):
                for y in range(q):
                    p = u[1].replace('%c', str(f)).replace('%l', str(l)).replace('%x', str(c)).replace('%y', str(y))
                    p = os.path.join(TOUR, p)
                    falta += not (os.path.isfile(p) and os.path.getsize(p))
    if falta: erro('ponto %s: faltam %d pedaços da foto em tour/tiles' % (n, falta))


def arq(*p):
    c = os.path.join(TOUR, *p)
    if not (os.path.isfile(c) and os.path.getsize(c)): erro('falta o arquivo tour/' + '/'.join(p))


for n in ids: arq('img', 'vistas', n + '.webp')
for k in SET: arq('img', k + '.jpg')
for t in ('claro', 'escuro'):
    for a, c in CEL.items():
        arq('img', 'planta', '%s-%s.webp' % (t, a))
        for i, j in c['l']: arq('img', 'planta', '%s-%s-%d-%d.webp' % (t, a, i, j))
try: tl = json.loads(ler('tour', 'telao', 'pos.json'))
except ValueError: tl = {'nos': {}}; erro('tour/telao/pos.json não abre')
for n in tl.get('nos', {}): ponto(n, 'telao/pos.json'); arq('telao', 'm%s.webp' % n)

# caminhada: FOTOS abrem o tour; todo ponto precisa de LUGAR para a volta
c = ler('caminhada', 'cena.js')
for s, n in dado(bloco(c, 'FOTOS'), 'FOTOS'): ponto(n, 'caminhada FOTOS')
L = dado(bloco(c, 'LUGAR'), 'LUGAR') or {}
for n in sorted(ids - set(L), key=int): erro('ponto %s sem LUGAR na caminhada' % n)


# endereços do tour em qualquer página
def destino(d, onde):
    if d in ('', 'planta') or d in SET: return
    m = re.match(r'canto-(\d+)$', d)
    if m:
        if int(m[1]) >= len(CASA): erro('%s: #%s não existe' % (onde, d))
        return
    m = re.match(r'node(\d+)$', d)
    if m:
        if m[1] not in ids and m[1] not in TROCOU: erro('%s: #%s não existe' % (onde, d))
        return
    erro('%s: #%s não é setor, canto nem ponto do tour' % (onde, d))


for p, ds, fs in os.walk(RAIZ):
    ds[:] = [d for d in ds if d not in ('.git', 'node_modules', 'tiles')]
    for f in fs:
        if not f.endswith(('.html', '.js', '.json', '.xml')) or f in ('pano2vr_player.js', 'three.module.min.js', 'pano.xml'): continue
        r = os.path.relpath(os.path.join(p, f), RAIZ)
        t = open(os.path.join(p, f), encoding='utf-8', errors='ignore').read()
        for d in re.findall(r'\btour/(?:index\.html)?(?:\?[^"\'#\s<)]*)?#([\w-]*)', t): destino(d, r)
for q in re.findall(r"'([^']+)'\s*\]", bloco(c, 'CANTOS')): destino(q, 'caminhada CANTOS')

if E:
    print('TOUR COM ERRO: não publicar. %d problema(s):' % len(E))
    for m in E: print(' - ' + m)
    sys.exit(1)
print('Tour ok: %d pontos, %d cantos, %d setores, %d panoramas.' % (len(ids), sum(1 for c in CASA if c), len(SET), len(pan)))
