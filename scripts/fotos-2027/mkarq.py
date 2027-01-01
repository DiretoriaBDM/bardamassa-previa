import json,numpy as np,cv2
from geo import mundo,telao
M={208:('31TC','Mesas redondas, centro'),209:('32TC','Mesas redondas, lado direito'),210:('33TC','Mesas redondas, lado direito'),211:('34TC','Mesas redondas, lado direito'),212:('35TC','Ao lado do Espaço Kids'),
213:('13TC','Sofás amarelos, centro'),214:('16TC','Sofás amarelos, lado direito'),215:('14TC','Sofás amarelos, lado direito'),216:('19TC','Sofás amarelos, lado esquerdo'),217:('22TC','Sofás amarelos, lado esquerdo'),218:('4TC','1ª fileira, lado esquerdo'),219:('6TC','1ª fileira, centro'),220:('9TC','1ª fileira, lado direito')}
REG={}
for f in('reg.log','reg2.log'):
    for l in open(f): p=l.split(' ',2); q=json.loads(p[2][:p[2].index(']')+1]); REG[p[0]]=(q,float(p[1]))
REG['31TC']=([-3.3922,0.0191,-0.7267,0.7579,-0.1478,1.5592],.92)
nos={};pos={}
for n,(f,nm) in M.items():
    if f not in REG or REG[f][1]<.85: print('sem',n,f);continue
    y,p,r,x,cy,z=REG[f][0];C=np.array([x,cy,z]); d=mundo(np.array([877.,262.,1491.]),np.array([400.,400.,400.]))-C; a=-np.degrees(np.arctan2(d[:,0],d[:,2])); w=abs(a[1]-a[2]); w=w if w<300 else 360-w; ti=np.degrees(np.arctan2(d[0,1],np.hypot(d[0,0],d[0,2])))
    fr=n>=213; nos[str(n)]=[{'s':'arquibancada','n':nm,'m':1,'t':int(round(a[0])),'w':int(round(w)),'i':-6 if not fr else int(round(ti*.55)) ,'h':104 if not fr else 108,'e':[]},[round(11.48+1.9*(x-.015),2),round(9.11-1.9*(z-1.614),2),round(-.36+1.9*(cy+.157),2) if fr else -.36,0,0]]
    g=telao.G['nos'].get(str(n)); print(n,nos[str(n)][0]['t'],nos[str(n)][0]['w'],round(ti),nos[str(n)][1])
par=[(201,208),(208,209),(209,210),(210,211),(211,212),(201,213),(213,214),(214,215),(213,216),(216,217),(213,219),(218,219),(219,220),(217,218),(215,220)]
par=[p for p in par if all(q<208 or str(q) in nos for q in p)]
o=[22,23,24,25,27,26,28,29,30,31,32,207,206,205,204,203,202,201,208,209,210,211,212,215,214,213,216,217,218,219,220]
json.dump({'nos':nos,'par':par,'ord':[a for a in o if a<208 or str(a) in nos]},open('arq.json','w'))
# geometria e posição para o telão vivo
G=json.load(open('pv/scripts/telao/geometria.json')); pj=json.load(open('pv/tour/telao/pos.json'))
from geo import Rm
for n in nos:
    y,p,r,x,cy,z=REG[M[int(n)][0]][0];R=Rm(0,p,r); G['nos'][n]={'R':[[round(float(a),7) for a in l] for l in R],'C':[x,cy,z],'x':[709.5,1691.5]}; pj['nos'][n]={'R':[round(float(a),5) for a in R.T.ravel()],'C':[x,cy,z],'x':[709.5,1691.5]}
print('201 pos',pj['nos']['201']['R'],'geo',G['nos']['201']['R'])
json.dump(G,open('novo_geometria.json','w'),separators=(',',':'));import os;os.makedirs('novo/tour/telao',exist_ok=True);json.dump(pj,open('novo/tour/telao/pos.json','w'),separators=(',',':'))
