import json,re
P='pv2/tour/index.html';s=open(P).read()
assert '"531"' not in s
def r(a,b):
    global s
    assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
N={531:('Entre o buffet e o bar',85,8.5,31.45),532:('De frente para as chopeiras',0,6.9,31.45),533:('De frente para as chopeiras',-12,5.6,31.45),534:('Entre o buffet e o bar',88,4.2,31.45),535:('No fundo do buffet',88,2.77,31.6),536:('No fundo do buffet',88,2.4,32.7),537:('No fundo do buffet',2,2.55,33.65),538:('Buffet, ao lado da Esplanada',-88,4.2,33.65),539:('Buffet, ao lado da Esplanada',-86,5.35,33.65),540:('Buffet, ao lado da Esplanada',84,6.75,33.65),541:('Buffet, ao lado da Esplanada',84,8.05,33.65)}
i=s.index('var NOS=')+8;D,L=json.JSONDecoder().raw_decode(s[i:])
for n,(nm,p,u,v) in N.items():D[str(n)]={'s':'geral','n':nm,'p':p,'i':-6,'z':1,'e':[]}
s=s[:i]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+s[i+L:]
i=s.index('var PT=')+7;D2,L=json.JSONDecoder().raw_decode(s[i:])
for n,(nm,p,u,v) in N.items():D2[str(n)]=[u,v,0,0,0]
s=s[:i]+json.dumps(D2,separators=(',',':'))+s[i+L:]
ED=[(98,531),(100,531),(102,531)]+[(a,a+1) for a in range(531,541)]+[(541,102)]
r('[201,505]].forEach(function(p)','[201,505],'+','.join(json.dumps(e).replace(' ','') for e in map(list,ED))+'].forEach(function(p)')
r(' geral:[102,',' geral:[102,541,540,539,538,537,536,535,534,533,532,531,')
r("['Loja do Galo',32,85,4]];","['Loja do Galo',32,85,4],['Buffet',540,84,-6]];") if "['Loja do Galo',32,85,4]];" in s else None
r("['Buffet',5.6,32.6,1,0,null]","['Buffet',5.6,32.6,1,0,8]")
open(P,'w').write(s)
x=open('pv2/tour/pano.xml').read();t=re.search(r'\s*<panorama id="node516">.*?</panorama>',x,re.S)[0];k=x.rindex('</panorama>')+11
x=x[:k]+''.join(t.replace('node516',f'node{n}') for n in N)+x[k:];open('pv2/tour/pano.xml','w').write(x)
f='pv2/index.html';h=open(f).read();assert 'São 145 pontos' in h;open(f,'w').write(h.replace('São 145 pontos','São 156 pontos'))
f='pv2/caminhada/cena.js';c=open(f).read();assert 'const LUGAR = {1:0.9,' in c;open(f,'w').write(c.replace('const LUGAR = {1:0.9,','const LUGAR = {1:0.9,'+''.join(f'{n}:22.1,' for n in N)))
f='pv2/caminhada/index.html';c=open(f).read();open(f,'w').write(c.replace('cena.js?v=20270101k','cena.js?v=20270101m'))
