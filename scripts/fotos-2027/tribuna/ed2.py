import json,re,numpy as np
from geo import mundo
import trib
P='pv2/tour/index.html';import subprocess
s=subprocess.run(['git','-C','pv2','show','HEAD:tour/index.html'],capture_output=True,text=True).stdout
def r(a,b,n=1):
    global s
    assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
J=trib.J;ID=trib.ID
POS={};NN={}
SAI=[21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,45,46,47,48,49,50,51,52,53,54,55,56,58,60,61,62,63,64]
NOM={501:('arquibancada','Cadeiras, lado esquerdo'),502:('arquibancada','Cadeiras, lado esquerdo'),503:('arquibancada','Cadeiras, lado esquerdo'),504:('arquibancada','Cadeiras, centro'),505:('arquibancada','Cadeiras, centro'),506:('arquibancada','Cadeiras, lado direito'),507:('arquibancada','Cadeiras, lado direito'),508:('arquibancada','Cadeiras, lado direito'),
509:('tribuna','Mesas da frente, lado esquerdo'),510:('tribuna','Mesas do meio, lado esquerdo'),512:('tribuna','Mesas da frente, centro'),513:('tribuna','Mesas do meio, centro'),514:('tribuna','Mesas do fundo, centro'),517:('tribuna','Mesas da frente, centro'),518:('tribuna','Mesas do meio, centro'),519:('tribuna','Mesas do fundo, centro'),521:('tribuna','Mesas da frente, lado direito'),522:('tribuna','Mesas do meio, lado direito'),523:('tribuna','Mesas do fundo, lado direito'),525:('tribuna','Mesas da frente, lado direito'),526:('tribuna','Mesas do meio, lado direito'),527:('tribuna','Mesas do fundo, lado direito'),
511:('geral','Logo atrás da Tribuna'),515:('geral','Logo atrás da Tribuna'),516:('geral','Logo atrás da Tribuna'),520:('geral','Logo atrás da Tribuna'),524:('geral','Logo atrás da Tribuna'),528:('geral','Perto da adega e do Espaço Kids'),529:('geral','Perto da adega e do Espaço Kids')}
for f,n in ID.items():
    C=np.array(J[f][1:]);d=mundo(np.array([877.,262.,1491.]),np.array([400.]*3))-C;a=-np.degrees(np.arctan2(d[:,0],d[:,2]));w=abs(a[1]-a[2]);w=min(w,360-w)
    POS[n]=[round(11.48+1.9*(C[0]-.015),2),round(9.11-1.9*(C[2]-1.614),2),0,0,0];st,nm=NOM[n];NN[n]={'s':st,'n':nm,'m':1,'t':int(round(a[0])),'w':int(round(w)),'e':[]}
    if st=='tribuna':NN[n].update(i=-7,h=96)
    if st=='arquibancada':NN[n].update(i=-4)
ED=[(501,502),(502,503),(503,504),(504,505),(505,506),(506,507),(507,508),(508,529),(503,509),(509,510),(510,511),(504,512),(512,513),(513,514),(514,515),(515,516),(505,517),(517,518),(518,519),(519,520),(507,521),(521,522),(522,523),(523,524),(508,525),(525,526),(526,527),(527,528),(509,512),(512,517),(517,521),(521,525),(511,515),(516,520),(520,524),(529,43),(528,43),(529,20),(511,59),(515,68),(524,65),(201,505)]
# tira os pontos antigos
i=s.index('var NOS=')+8;N,L=json.JSONDecoder().raw_decode(s[i:]);s0=N
V={str(a) for a in SAI};velho_pos=None
for a in V:N.pop(a)
for d in N.values():d['e']=[e for e in d['e'] if str(e[0]) not in V]
for n,d in NN.items():N[str(n)]=d
s=s[:i]+json.dumps(N,ensure_ascii=False,separators=(',',':'))+s[i+L:]
i=s.index('var PT=')+7;T,L=json.JSONDecoder().raw_decode(s[i:]);VP={a:T.pop(a) for a in V}
for n,p in POS.items():T[str(n)]=p
s=s[:i]+json.dumps(T,separators=(',',':'))+s[i+L:]
r('[215,220]].forEach(function(p)','[215,220],'+','.join(json.dumps(list(e)).replace(' ','') for e in ED)+'].forEach(function(p)')
TR={}
for a in V:
    u=VP[a];k=min(POS,key=lambda n:(POS[n][0]-u[0])**2+(POS[n][1]-u[1])**2);q=[n for n in T if T[n][4]==0 and n not in('301',)];m=min(q,key=lambda n:(T[n][0]-u[0])**2+(T[n][1]-u[1])**2);TR[int(a)]=int(m)
print(TR);json.dump(TR,open('troca.json','w'))
def dist(n):return POS[n][1]
tri=[526,522,518,513,510,527,523,519,514,525,521,517,512,509]
r("tribuna:[46,47,48,49,50,38,37,36,35,34,33]","tribuna:[514,519,523,527,526,522,518,513,510,509,512,517,521,525]")
r("arquibancada:[22,23,24,25,27,26,28,29,30,31,32,207","arquibancada:[505,506,507,508,504,503,502,501,207")
a=s.index(" geral:[102,");b=s.index("]",a);g=[int(x) for x in s[a+8:b].split(',')];g=[x for x in g if str(x) not in V]
k=g.index(59);g=g[:k+1]+[511,515,516,520,524,528]+[43,529]+[x for x in g[k+1:] if x!=43]
s=s[:a]+' geral:'+json.dumps(g).replace(' ','')[:-1]+s[b:]
r("no:62}","no:65}");r("no:36}","no:514}");r("no:27}","no:505}")
r("geral:62,tribuna:36,arquibancada:27,","geral:516,tribuna:514,arquibancada:505,");r("atual==null?36:","atual==null?514:")
r("if(m=h.match(/^node(\\d+)/)){","if(m=h.match(/^node(\\d+)/)){m[1]=TROCOU[m[1]]||m[1];")
r("function doEndereco(){","/* 01/01/2027: as mesas da Tribuna mudaram de posição e as fotos foram refeitas. Endereço de ponto antigo abre a foto nova mais próxima */\nvar TROCOU="+json.dumps(TR,separators=(',',':'))+";\nfunction doEndereco(){")
r("?v=20270101d","?v=20270101h",0)
s=s.replace("tribuna:[0,[6.6,8.2,19.6,15.4],[[8,12.4],[16.8,12.4],[16.8,16.1],[8,16.1]]]","tribuna:[0,[6.6,8.6,19.6,15.9],[[8,12.7],[17.3,12.7],[17.3,16.9],[8,16.9]]]")
open(P,'w').write(s)
# vizinhança completa?
E=json.loads(re.search(r'kids, Arcade|',s)[0] or '[]') if 0 else None
m=re.search(r'\n(\[\[19,301\].*?\])\.forEach',s);X=json.loads(m[1]);G={int(n):set(e[0] for e in d['e']) for n,d in N.items()}
for p,q in X:G[p].add(q);G[q].add(p)
U={a:set(b) for a,b in G.items()}
for a in G:
    for b in G[a]:assert b in G,(a,b);U[b].add(a)
v={1};f=[1]
while f:
    a=f.pop()
    for b in U[a]-v:v.add(b);f.append(b)
print(len(N),'fora:',sorted(set(G)-v));print('sem saída',[a for a in G if not G[a]])
O=s[s.index('var ORD='):s.index('camarote:Object.keys')];ids=[int(x) for x in re.findall(r'\b\d+\b',O)];print('fora do ORD',[n for n,d in N.items() if d['s'] not in('camarote','acesso') and int(n) not in ids],[x for x in ids if str(x) not in N])
# pano.xml
x=subprocess.run(['git','-C','pv2','show','HEAD:tour/pano.xml'],capture_output=True,text=True).stdout
tpl=re.search(r'\s*<panorama id="node208">.*?</panorama>',x,re.S)[0]
for a in V:
    x,c=re.subn(r'\s*<panorama id="node%s">.*?</panorama>'%a,'',x,flags=re.S);assert c==1,a
TI={'arquibancada':'Arquibancada','tribuna':'Tribuna','geral':'Geral'};novo=''.join(tpl.replace('node208',f'node{n}').replace('title="Arquibancada"',f'title="{TI[d["s"]]}"') for n,d in NN.items())
k=x.rindex('</panorama>')+11;x=x[:k]+novo+x[k:];open('pv2/tour/pano.xml','w').write(x)
ref=set(re.findall(r'node\d+',x))-set('node'+n for n in N);print('xml refs soltas',ref);print(tpl[:900])
# geometria e telão
GE=json.load(open('pv2/scripts/telao/geometria.json'));PJ=json.load(open('pv2/tour/telao/pos.json'))
for a in V:GE['nos'].pop(a,0);PJ['nos'].pop(a,0)
for f,n in ID.items():
    g=trib.geo(f);GE['nos'][str(n)]=g;PJ['nos'][str(n)]={'R':[1,0,0,0,1,0,0,0,1],'C':g['C'],'x':g['x']}
json.dump(GE,open('pv2/scripts/telao/geometria.json','w'),separators=(',',':'));json.dump(PJ,open('pv2/tour/telao/pos.json','w'),separators=(',',':'))
json.dump([int(a) for a in V],open('sai.json','w'));print(PJ['nos']['201'],PJ['nos']['516'])
s=open(P).read()
r("39:[[43,-95]],45:[[46,95],[39,12]],51:[[53,-112]],54:[[48,-35]],55:[[47,-9]],59:[[60,-99]],64:[[47,16]],","")
r("C={39:-72,45:-55,43:-40,19:-100,20:-60,21:-72}","C={529:-62,528:-46,508:-82,43:-40,19:-100,20:-60}")
r("  NOS[43].e.forEach(function(a){if(a[0]==39)a[1]=60});\n","")
open(P,'w').write(s)
r("M.n=novo||atual==null?36:","M.n=novo||atual==null?514:");open(P,'w').write(s)
