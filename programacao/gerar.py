#!/usr/bin/env python3
"""gerar.py: transforma o doc 09 (PROGRAMAÇÃO ESPORTIVA) no arquivo programacao.json que o site lê.

Uso:  python3 programacao/gerar.py doc09.md [--saida programacao.json] [--hoje AAAA-MM-DD]
Só grava se não houver ERRO. No fim mostra o que mudou em relação ao arquivo atual.
Competição nova: acrescentar em ligas.json. Time novo: em times.json. Rodada, local e horário especial: em complementos.json.
"""
import re, sys, json, os, datetime as D, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); le = lambda f: json.load(open(os.path.join(AQUI, f), encoding='utf-8'))
A = [a for a in sys.argv[1:] if not a.startswith('--')]; op = lambda n, p: sys.argv[sys.argv.index('--'+n)+1] if '--'+n in sys.argv else p
SAIDA = op('saida', os.path.join(AQUI, '..', 'programacao.json')); A = [a for a in A if a not in (SAIDA, op('hoje', ''))]
HOJE = D.date.fromisoformat(op('hoje', str((D.datetime.now(D.timezone(D.timedelta(hours=-3)))).date())))
LIGAS, TIMES, COMP = le('ligas.json'), le('times.json'), le('complementos.json'); ERRO, AVISO = [], []
sem = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)).strip()
NOME = {sem(n): (t['n'][0], k) for k, t in TIMES.items() for n in t['n']}
MES = dict(zip('janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(), range(1, 13))); DIA = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
DUR = dict(nba=150, nfl=195, ufc=240, tenis=180, f1=120); FECHA = {0: 1440, 1: 1440, 2: 1440, 3: 1500, 4: 1500, 5: 1500, 6: 1320}
mins = lambda h: int(h.split('h')[0])*60+int(h.split('h')[1] or 0)
galo = lambda n: re.fullmatch(r'(galo|atl[eé]tico(-mg| mineiro)?)', n.strip(), re.I)
def time(n):
    if galo(n): return 'Galo'
    a = NOME.get(sem(n))
    if not a: ERRO.append(f'time sem escudo no cadastro: {n} (acrescentar em times.json)'); return n
    usados.add(a[1]); return a[0]
def liga(n):
    n = re.sub(r'\*', '', n).strip(); s = sem(n)
    for l in LIGAS:
        if s in [sem(x) for x in l.get('doc', [])] or s == sem(l['n']): return l
    for l in LIGAS:
        if re.search(l['re'], n, re.I): return l
    ERRO.append(f'competição sem cadastro: {n} (acrescentar em ligas.json)'); return None
def fechamento(d):
    h = COMP['horarios'].get(str(d)); 
    if not h: return FECHA[d.weekday()]
    m = mins(h['fecha']); return m+1440 if m < 600 else m
usados, vistas = set(), {}; telao, jogos, musica, samba, eafc = [], [], [], [], {}
doc = open(A[0], encoding='utf-8').read(); m = re.search(r'Atualizado em (\d\d)/(\d\d)/(\d{4})', doc); versao = f'{m[3]}-{m[2]}-{m[1]}' if m else ''
if not versao: ERRO.append('não achei "Atualizado em dd/mm/aaaa" no doc 09')
ano = mes = None; datas = []; n = 0
for L in doc.split('\n'):
    t = re.match(r'#+\s+(\w+) (\d{4})\b', L)
    if L.startswith('#'): ano, mes = (int(t[2]), MES[sem(t[1])] if sem(t[1]) in MES else MES.get(t[1].lower())) if t and (t[1].lower() in MES or sem(t[1]) in MES) else (None, None); continue
    if not ano or not L.startswith('|'): continue
    c = [x.strip() for x in L.strip().strip('|').split('|')]
    if len(c) != 3 or c[0] in ('Dia', '') or set(c[0]) <= set('-: '): continue
    r = re.match(r'(\w{3})\s+(\d\d)/(\d\d)$', c[0])
    if not r or int(r[3]) != mes: ERRO.append(f'data que não entendi: {c[0]} em {mes}/{ano}'); continue
    d = D.date(ano, mes, int(r[2])); dia = str(d); datas.append(d)
    if DIA[d.weekday()] != r[1].lower(): ERRO.append(f'{c[0]}: o dia da semana não bate ({DIA[d.weekday()]})')
    if d < HOJE: continue
    n += 1; tx = c[2].replace('**', '').strip(); hs = re.findall(r'\d{1,2}h(?:\d\d)?', c[1]); ap = c[1].lower().startswith('a partir')
    if re.search(r'm[uú]sica ao vivo', tx, re.I): musica.append(dia); continue
    if re.search(r'samba', tx, re.I): samba.append(dia); continue
    if re.search(r'eafc', tx, re.I): eafc[dia] = {'t': tx} if re.search(r'campeonato', tx, re.I) else {}; continue
    if re.match(r'at[eé] ', c[1], re.I) or 'a casa fecha' in tx:
        if dia not in COMP['horarios']: ERRO.append(f'{c[0]}: "{tx}" sem horário em complementos.json')
        continue
    if not hs: ERRO.append(f'{c[0]}: horário que não entendi: {c[1]} | {tx}'); continue
    if [mins(h) for h in hs] != sorted({mins(h) for h in hs}): ERRO.append(f'{c[0]}: horários fora de ordem ou repetidos: {c[1]}')
    jg = re.match(r'(?:(.+?):\s*)?(.+?) x (.+)$', tx)
    if jg:
        l = liga(jg[1] or ''); a, b = time(jg[2]), time(re.sub(r'\s*\(.*\)$', '', jg[3]))
        if not l: continue
        vistas[l['k']] = l
        if 'Galo' in (a, b) and l['k'] != 'copinha':
            x = COMP['galo'].get(dia, {}); jogos.append({k: v for k, v in dict(d=dia, h=hs[0], casa=a, fora=b, liga=l['k'], det=x.get('det'), local=x.get('local'), tv=x.get('tv')).items() if v}); 
            if not x: AVISO.append(f'{c[0]}: jogo do Galo sem rodada e local em complementos.json')
            continue
        if {'Flamengo', 'Cruzeiro'} & {a, b} and 'Galo' not in (a, b): AVISO.append(f'{c[0]}: tem Flamengo ou Cruzeiro, conferir se vai passar: {tx}')
        it = dict(d=dia, h=hs, liga=l['k'], jogo=[a, b]); 
        if l['k'] == 'copinha': it['det'] = 'Galo sub-20'
        telao.append(it); continue
    det = re.search(r'\((.+)\)$', tx); base = re.sub(r'\s*\(.+\)$', '', tx)
    nomes = [base] if any(sem(base) == sem(x) for l in LIGAS for x in [l['n'], *l.get('doc', [])]) or ' e ' not in base else re.split(r' e |, ', base)
    for nm in nomes:
        l = liga(nm)
        if not l: continue
        vistas[l['k']] = l; it = dict(d=dia, h=hs, liga=l['k']); dt = det[1] if det else COMP['detalhes'].get(f"{dia}|{l['k']}")
        if sem(nm) not in [sem(x) for x in [l['n'], *l.get('doc', [])]]: it['t'] = nm
        if dt: it['det'] = dt[0].upper()+dt[1:]
        if ap: it['ap'] = 1
        telao.append(it); fim, du, cl = mins(hs[-1]), DUR.get(l.get('e'), 115), fechamento(d)
        if min(fim+du, cl)-max(fim, 690) < .75*du and not ap: AVISO.append(f'{c[0]}: {nm} {hs[-1]} passa do fechamento (menos de 75% dentro do horário)')
if not datas: ERRO.append('nenhuma linha de programação encontrada')
ate = max(datas) if datas else HOJE
if ate < HOJE+D.timedelta(days=6): AVISO.append(f'a programação só vai até {ate:%d/%m}: falta renovar o doc 09')
# versão para o modo escuro: só entra se o arquivo existir (ou se a logo ainda não foi baixada)
def tem(f): return os.path.exists(os.path.join(AQUI, '..', 'logos', f))
def escuro(k): return tem(k+'-e.webp') or not tem(k+'.webp')
def ficha_liga(l):
    r = dict(n=l['n'], e=l.get('e', 'futebol'))
    if l.get('l'):
        r['l'] = [f"logos/liga-{l['k']}.webp"]+([f"logos/liga-{l['k']}-e.webp"] if l['l'][1] and escuro('liga-'+l['k']) else []); r['u'] = [u for u in l['l'] if u]
    if l.get('mono'): r['mono'] = 1
    return r
def ficha_time(k):
    u = TIMES[k]['u']
    if not u.startswith('http'): return dict(l=[u])
    e = re.sub(r'/(soccer|nba|nfl)/500/', r'/\1/500-dark/', u) if 'espncdn' in u else u
    return dict(l=[f'logos/{k}.webp']+([f'logos/{k}-e.webp'] if e != u and escuro(k) else []), u=[u]+([e] if e != u else []))
novo = dict(versao=versao, gerado=(D.datetime.now(D.timezone(D.timedelta(hours=-3)))).strftime('%Y-%m-%dT%H:%M-03:00'), de=str(HOJE), ate=str(ate), google=COMP['google'],
    ligas={k: ficha_liga(l) for k, l in vistas.items()}, times={TIMES[k]['n'][0]: ficha_time(k) for k in sorted(usados)}, galo=jogos, telao=telao,
    casa=dict(musica=musica, samba=samba, eafc=eafc, horarios={k: v for k, v in COMP['horarios'].items() if k >= str(HOJE)},
        feriados={k: v for k, v in COMP.get('feriados', {}).items() if str(HOJE) <= k <= str(ate+D.timedelta(days=60))}, avisos=[a for a in COMP.get('avisos', []) if a['ate'] >= str(HOJE)]))
for x in AVISO: print('AVISO:', x)
for x in ERRO: print('ERRO:', x)
if ERRO: print(f'\n{len(ERRO)} erro(s): nada foi gravado.'); sys.exit(1)
def linhas(p):
    r = set()
    for g in p.get('galo', []): r.add((g['d'], g['h'], f"{g['casa']} x {g['fora']}"))
    for t in p.get('telao', []): r.add((t['d'], ', '.join(t['h']), ' x '.join(t['jogo']) if 'jogo' in t else t.get('t') or p['ligas'][t['liga']]['n']))
    for k, nm in (('musica', 'Música ao vivo'), ('samba', 'Samba no almoço')): r |= {(d, '', nm) for d in p.get('casa', {}).get(k, [])}
    r |= {(d, '', v.get('t', 'EAFC27')) for d, v in p.get('casa', {}).get('eafc', {}).items()}; r |= {(d, 'fecha '+v['fecha'], v['txt']) for d, v in p.get('casa', {}).get('horarios', {}).items()}; r |= {(a['ate'], 'até', a['t']) for a in p.get('casa', {}).get('avisos', [])}
    return {x for x in r if x[0] >= str(HOJE)}
velho = json.load(open(SAIDA, encoding='utf-8')) if os.path.exists(SAIDA) else {}; a, b = linhas(velho), linhas(novo)
json.dump(novo, open(SAIDA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'\n{n} linhas do doc 09 (atualizado em {versao}), {len(telao)} na tela, {len(jogos)} jogos do Galo, {len(vistas)} competições, até {ate:%d/%m/%Y}. Gravado em {os.path.normpath(SAIDA)} ({os.path.getsize(SAIDA)//1024} KB).')
print('Entrou:' if b-a else 'Nada entrou.'); [print('  +', *x) for x in sorted(b-a)[:200 if velho else 0]]; print('Saiu:' if a-b else 'Nada saiu.'); [print('  -', *x) for x in sorted(a-b)]
