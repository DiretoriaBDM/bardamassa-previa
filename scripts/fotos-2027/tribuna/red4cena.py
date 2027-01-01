"""Caminhada: a primeira mesa à direita de quem entra vira redonda, com 6 lugares."""
import math,json,struct,gzip,numpy as np
from cena import *
J,B=le();V=json.load(open('nv.json'));nm=lambda i:J['nomes'][i['m']];C=(20.62,2.55);X0,Z0=20.9,2.4
def grp(n,k=0):return [i for i in J['inst'] if nm(i)==n][k]
def poe(I,m):o,l=I['M'][1:3];B[o:o+l]=m.astype(np.float32).tobytes()
def novo(I,ms,cs=None):
    N=dict(I);b=ms.astype(np.float32).tobytes()
    while len(B)%4:B.append(0)
    N['M']=['r',len(B),len(b),len(b),1];B.extend(b);N['q']=len(ms)
    if cs is not None:N['c']=['r',len(B),len(cs),len(cs),1];B.extend(cs)
    return N
assert not any(abs(M(J,B,i)[:,0,3]-C[0]).min()<.01 for i in J['inst'] if nm(i)=='mesaG'),'já feito'
for n in('mesa','cadeira'):   # some com a mesa quadrada e as 3 cadeiras
    I=grp(n);m=M(J,B,I);s=(abs(m[:,0,3]-X0)<.9)&(abs(m[:,2,3]-Z0)<.9)&(abs(m[:,1,3])<.1);print(n,s.sum());m[s,:,:3]=0;m[s,1,3]=-50;poe(I,m)
g=grp('mesaG');c0=M(J,B,g)[0];a=c0.copy();a[0,3],a[2,3]=C;J['inst'].append(novo(g,a[None]))
K=grp('concha');m=M(J,B,K);co,cl=K['c'][1:3];c=(c0[0,3],c0[2,3])
def gira(k0,a):
    d=math.radians(a-math.degrees(math.atan2(k0[2,3]-c[1],k0[0,3]-c[0])));Q=np.array([[math.cos(d),0,-math.sin(d)],[0,1,0],[math.sin(d),0,math.cos(d)]]);R=math.hypot(k0[0,3]-c[0],k0[2,3]-c[1]);n=k0.copy();n[:,:3]=Q@k0[:,:3];n[0,3]=C[0]+R*math.cos(math.radians(a));n[2,3]=C[1]+R*math.sin(math.radians(a));return n
ANG=[0,60,120,180,240,300]
for i,a in enumerate(ANG):
    k=i%5;N=novo(K,gira(m[k],a)[None],bytes(B[co+k*24:co+k*24+24]));N['o']=K['o']+k*V[str(K['m'])];J['inst'].append(N)
LUG={0:180,180:0,90:60};R=.91   # ângulo antigo da pessoa > lugar novo
P_=[p for p in J['pess'] if p['p'][1]<1 and abs(p['p'][0]-X0)<.9 and abs(p['p'][2]-Z0)<.9];print('pessoas',len(P_));novo_a=[]
for p in P_:
    a=LUG[p['ang']];velho=(p['p'][0],p['p'][2]);p['p']=[round(C[0]+R*math.cos(math.radians(a)),3),0,round(C[1]+R*math.sin(math.radians(a)),3)];p['ang']=(180-a+360)%360 if a!=60 else 120;novo_a.append((velho,a))
for I in J['inst']:
    if nm(I) in('chopp','taca','petisco','guarda'):
        m=M(J,B,I)
        for k in range(len(m)):
            x,y,z=m[k,:,3]
            if y<1 and abs(x-X0)<.5 and abs(z-Z0)<.5:a=math.radians(min(novo_a,key=lambda q:math.hypot(q[0][0]-x,q[0][1]-z))[1]);m[k,0,3]=C[0]+.46*math.cos(a+.25);m[k,2,3]=C[1]+.46*math.sin(a+.25)
        poe(I,m)
j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode()
while len(j)%4:j+=b' '
open('pv2/caminhada/cena.bin','wb').write(gzip.compress(struct.pack('<I',len(j))+j+bytes(B),9,mtime=0))
