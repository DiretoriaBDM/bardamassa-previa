import struct,json,gzip,numpy as np,cv2,subprocess
subprocess.run('git -C pv2 checkout -q caminhada/cena.bin caminhada/cena.js',shell=True,check=True)
from cena import *
J,B=le();L0=len(B)
X=[35.3,37.25,39.2];Z=[2.45,4.85,7.25];D=.487
def acha(nm):return next(i for i in J['inst'] if J['nomes'][i['m']]==nm)
def poe(I,m):o,l=I['M'][1:3];B[o:o+l]=m.astype(np.float32).tobytes()
def novo(I,ms,cs=None):
    N={k:v for k,v in I.items()};b=ms.astype(np.float32).tobytes();
    while len(B)%4:B.append(0)
    N['M']=['r',len(B),len(b),len(b),1];B.extend(b);N['q']=len(ms)
    if cs is not None:N['c']=['r',len(B),len(cs),len(cs),1];B.extend(cs)
    return N
T=acha('mesaA');m=M(J,B,T);a=m.copy();b=m.copy();a[:,0,0]*=1.2;b[:,0,0]*=1.2;a[:,0,3]-=D;b[:,0,3]+=D;poe(T,a);extra=[novo(T,b)]
K=acha('banqueta');m=M(J,B,K);co,cl=K['c'][1:3];cor=bytes(B[co:co+cl]);ng=[];nc=[];k0=None
def perto(x,z):
    for i,x0 in enumerate(X):
        for j,z0 in enumerate(Z):
            if abs(x-x0)<.9 and abs(z-z0)<.9:return x0,z0,i+j
for k in range(len(m)):
    q=perto(m[k,0,3],m[k,2,3])
    if not q or abs(m[k,1,3])>.01:continue
    x0,z0,pr=q;dz=m[k,2,3]-z0
    if abs(dz)<.1: # o lugar de trás vai para o lado, de frente para a mesa
        s=-1 if pr%2==0 else 1;m[k]=[[0,0,s,x0-D],[0,1,0,0],[-s,0,0,z0+.62*s]];
        n=m[k].copy();n[0,2]=-s;n[2,0]=s;n[2,3]=z0-.62*s;ng.append(n);nc.append(cor[k*24:k*24+24]);k0=k if k0 is None else k0
    else:m[k,0,3]=x0+D
poe(K,m)
# os lugares a mais usam a luz do vizinho: grupos de um, cada um com a posição de luz do original
V=json.load(open('nv.json'))
for n,c in zip(ng,nc):
    w=min(range(len(m)),key=lambda k:np.hypot(m[k,0,3]-n[0,3]-2*D,m[k,2,3]-n[2,3])+5*(abs(m[k,1,3])>.01));N=novo(K,n[None],c);N['o']=K['o']+w*V[str(K['m'])];extra.append(N)
i=J['inst'].index(T);J['inst']+=extra
# copos e petiscos acompanham: mesa dupla, então só afasta o que ficou na emenda
for p in J['pess']:
    x,y,z=p['p'];q=perto(x,z)
    if not q or y>.5:continue
    x0,z0,pr=q
    if abs(z-z0)<.1:
        s=-1 if pr%2==0 else 1;p['ang']=90*s;p['olha']=70*s;p['p']=[x0-D,0,round(z0+.62*s,3)]
    else:p['p']=[x0+D,0,z]
for I in J['inst']:
    nm=J['nomes'][I['m']]
    if nm in('chopp','taca','petisco','guarda'):
        m=M(J,B,I);
        for k in range(len(m)):
            q=perto(m[k,0,3],m[k,2,3])
            if q and 1<m[k,1,3]<1.2:
                x0,z0,pr=q;dx=m[k,0,3]-x0;dz=m[k,2,3]-z0
                if dx<-.1:s=-1 if pr%2==0 else 1;m[k,0,3]=x0-D+dz*.5;m[k,2,3]=z0+.2*s
                elif abs(dz)>.1 or dx>.1:m[k,0,3]=x0+D+dx*.3
        poe(I,m)
j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode()
while (len(j))%4:j+=b' '
open('pv2/caminhada/cena.bin','wb').write(gzip.compress(struct.pack('<I',len(j))+j+bytes(B),9,mtime=0))
json.dump([[q.tolist()] for q in []],open('/dev/null','w'));print(len(ng),len(B)-L0,len(J['inst']))
f='pv2/caminhada/cena.js';s=open(f).read()
a="[31.6, 59], [32.8, 58], [33.8, 52], [34.9, 51], [37.2, 50], [39.4, 33], [41.4, 27], [44.8, 38], [48.2, 39], [50.6, 45], [52.8, 43]"
assert a in s;s=s.replace(a,"[31.6, 59], [33.8, 511], [35.6, 510], [37.6, 509], [39.4, 503], [41.4, 505], [44.8, 507], [47.6, 508], [50.4, 529], [52.8, 43]")
Lg={33.8:[511],35.6:[510],37.6:[509],39.4:[501,502,503],41.4:[504,505,512,513,514,515,516,517,518,519,520],44.8:[506,507,521,522,523,524],47.6:[508,525,526,527],50.4:[528,529]}
s=s.replace("const LUGAR = {1:0.9,","const LUGAR = {1:0.9,"+''.join(f'{n}:{k},' for k,v in Lg.items() for n in v),1);open(f,'w').write(s)
import re
print(re.findall(r'[^"\' ]*\?v=[^"\']*',open('pv2/caminhada/index.html').read()))
# mesa redonda da adega: 6 lugares
import math
J,B=le();I=acha('concha');m=M(J,B,I);c=(39.05,10.35);ps=[p for p in J['pess'] if p['p'][1]<1 and math.hypot(p['p'][0]-c[0],p['p'][2]-c[1])<1.4]
R=float(np.hypot(m[:,0,3]-c[0],m[:,2,3]-c[1]).mean());ang=lambda x,z:math.degrees(math.atan2(z-c[1],x-c[0]))
def poe1(k0,a):
    "gira a cadeira k0 em volta da mesa até o ângulo a"
    d=math.radians(a-ang(k0[0,3],k0[2,3]));Q=np.array([[math.cos(d),0,-math.sin(d)],[0,1,0],[math.sin(d),0,math.cos(d)]]);n=k0.copy();n[:,:3]=Q@k0[:,:3];n[0,3]=c[0]+R*math.cos(math.radians(a));n[2,3]=c[1]+R*math.sin(math.radians(a));return n
al=sorted(range(len(m)),key=lambda k:ang(m[k,0,3],m[k,2,3])%360);novos=[((i+.5)*60)%360 for i in range(6)];base=m.copy();A0=[ang(m[k,0,3],m[k,2,3])%360 for k in range(5)]
import itertools
best=min(itertools.permutations(novos,5),key=lambda q:sum(min(abs(a-b),360-abs(a-b)) for a,b in zip(q,A0)));falta=[a for a in novos if a not in best][0]
for k in range(5):m[k]=poe1(base[k],best[k])
poe(I,m);co,cl=I['c'][1:3];V=json.load(open('nv.json'));w=min(range(5),key=lambda k:min(abs(best[k]-falta),360-abs(best[k]-falta)));J['inst'].append({**novo(I,poe1(base[w],falta)[None],bytes(B[co+w*24:co+w*24+24])),'o':I['o']+w*V[str(I['m'])]})
for p in ps:
    x,y,z=p['p'];a=ang(x,z)%360;k=min(range(5),key=lambda k:min(abs(A0[k]-a),360-abs(A0[k]-a)));d=best[k]-A0[k];r=math.hypot(x-c[0],z-c[1]);p['p']=[round(c[0]+r*math.cos(math.radians(a+d)),3),0,round(c[1]+r*math.sin(math.radians(a+d)),3)];p['ang']=round(p['ang']-d,1)
for X_ in J['inst']:
    if J['nomes'][X_['m']] in('chopp','taca','petisco','guarda'):
        m=M(J,B,X_)
        for k in range(len(m)):
            x,y,z=m[k,:,3]
            if y<1 and .2<math.hypot(x-c[0],z-c[1])<.9:
                a=ang(x,z)%360;j=min(range(5),key=lambda j:min(abs(A0[j]-a),360-abs(A0[j]-a)));d=math.radians(best[j]-A0[j]);r=math.hypot(x-c[0],z-c[1]);b=math.radians(a)+d;m[k,0,3]=c[0]+r*math.cos(b);m[k,2,3]=c[1]+r*math.sin(b)
        poe(X_,m)
j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode()
while len(j)%4:j+=b' '
open('pv2/caminhada/cena.bin','wb').write(gzip.compress(struct.pack('<I',len(j))+j+bytes(B),9,mtime=0));print('redonda',A0,best,falta,len(ps))
