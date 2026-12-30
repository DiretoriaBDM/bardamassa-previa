#!/usr/bin/env python3
"""logos.py: baixa para a pasta logos/ os escudos e as logos de competição que ainda faltam (roda no GitHub, no robô "Programação do site")."""
import json, os, io, sys, time, urllib.request
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..'); le = lambda f: json.load(open(os.path.join(AQUI, f), encoding='utf-8')); P = []
for l in le('ligas.json'):
    for i, u in enumerate(l.get('l') or []):
        if u: P.append((f"logos/liga-{l['k']}{'-e' if i else ''}.webp", u))
for k, t in le('times.json').items():
    u = t['u']
    if not u.startswith('http'): continue
    P.append((f'logos/{k}.webp', u))
    if 'espncdn' in u:
        for e in ('soccer', 'nba', 'nfl'):
            if f'/{e}/500/' in u: P.append((f'logos/{k}-e.webp', u.replace(f'/{e}/500/', f'/{e}/500-dark/')))
os.makedirs(os.path.join(RAIZ, 'logos'), exist_ok=True); novos = falhas = 0
for f, u in P:
    a = os.path.join(RAIZ, f)
    if os.path.exists(a): continue
    v = 'https://a.espncdn.com/combiner/i?img='+u[len('https://a.espncdn.com'):]+'&w=240&h=240' if u.startswith('https://a.espncdn.com/i/') else u
    for t in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(v, headers={'User-Agent': 'Mozilla/5.0 (site do Bar da Massa; bardamassa.com.br)'}), timeout=30).read(); im = Image.open(io.BytesIO(b)).convert('RGBA'); bb = im.getbbox()
            if not bb: raise ValueError('imagem vazia')
            im = im.crop(bb); im.thumbnail((200, 200), Image.LANCZOS); im.save(a, 'WEBP', quality=88, method=6); novos += 1; break
        except Exception as e:
            if t == 2: falhas += 1; print('não veio:', f, u, type(e).__name__, str(e)[:80])
            time.sleep(1+t)
print(f'{len(P)} logos no cadastro, {novos} novas, {falhas} sem baixar')
