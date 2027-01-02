import re
p='prev/tour/index.html';s=open(p,encoding='utf8').read()
def t(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:60],s.count(a));s=s.replace(a,b)
for e in ('[19,301],','[217,218],','[509,512],','[512,517],','[517,521],','[521,525],','[529,43],','[310,304],'):t(e,'')
t('[215,220],','[213,220],')
t("Math.round(((g+180)%360+360)%360-180),null","CERTO[q[0]+'>'+q[1]]!=null?CERTO[q[0]+'>'+q[1]]:Math.round(((g+180)%360+360)%360-180),null")
i=s.index('[[20,301]');s=s[:i]+"/* direção lida na foto, onde a conta pela planta caía em mesa, pilar ou parede */\nvar CERTO={'59>511':0,'511>59':-177,'65>524':-8,'524>65':168,'131>400':-125,'400>131':150,'404>405':-16,'213>219':4,'213>220':-12,'219>213':-104,'220>213':114,'528>43':-80,'43>528':85};\n"+s[i:]
# textos
t("d.s=='acesso'?'Suba para ver o telão':d.z?'TVs por perto'","d.s=='acesso'?'Caminho do Camarote e do Arcade':d.z?'TVs ao fundo'")
t("d.w<50?'Telão à vista e TVs':d.s=='geral'","d.w<50?(d.s=='tribuna'?'Telão de frente':'Telão à vista e TVs'):d.s=='geral'")
t("$('pTexto').textContent=c?'':s.tx;","$('pTexto').textContent=c?'':d.z?'Ao lado da Geral, entre o bar e o buffet, com as chopeiras de Chopp Brahma.':s.tx;")
# vistas de abertura
def no(n,**k):
    global s
    m=re.search(r'"%d":(\{.*?"e":)'%n,s);assert m,n;b=m[1]
    for a,v in k.items():
        b2=re.sub(r'"%s":-?[\d.]+'%a,'"%s":%s'%(a,v),b)
        if '"%s":'%a not in b:b2=b.replace('"e":','"%s":%s,"e":'%(a,v))
        b=b2
    s=s[:m.start(1)]+b+s[m.end(1):]
for n,a,b in ((15,180,-10),(16,180,-8),(304,98,-6),(306,90,-4),(308,0,-8),(403,-8,-4),(406,3,-6),(412,-51,-4),(413,20,-4),(534,0,-6),(535,-2,-6),(536,-2,-6)):no(n,p=a,i=b)
for n,a in ((80,-15),(88,24),(93,178),(132,-18),(75,-12),(78,-4),(91,-10),(94,20)):no(n,o=a)
t("function abreEm(n){var d=NOS[n];return ","function abreEm(n){var d=NOS[n];if(d.o!=null&&!cel.matches&&innerWidth>innerHeight)return alvo(n,d.o,d.s=='camarote'?-9:-4,zoom()); // no computador, desvia da coluna\n  return ")
# cantos
t("['Bar e chopeiras',97,68,0]","['Bar e chopeiras',532,8,-4]");t("['Adega',43,-75,0]","['Adega',20,-140,0]");t("['Taças do Galo',14,95,0]","['Taças do Galo',11,91,-9]");t("['Buffet',540,84,-6]","['Buffet',536,-2,-6]")
open(p,'w',encoding='utf8').write(s)
