"""Fotos novas da Arquibancada (sofás e mesas redondas), pontos 201 a 207 do tour. Vieram do Arquibancada.zip (Pano2VR, 21/11/2026), enviado em 29/12/2026.
Mesmo tratamento dos outros pontos (tom.py e telao.py), com três cuidados a mais: a foto vira 180 graus para o telão ficar na frente, o azul e o roxo que o telão jogava nas mesas e no chão saem,
e as colunas de logos voltam ao preto. As outras fotos são tratadas por otimizar_tour.py, que não mexe nestas.
Uso: python arquibancada.py <pasta do zip aberto> <pasta do tour> [201,202,...]"""
import cv2,numpy as np,os,sys,shutil,json
from concurrent.futures import ProcessPoolExecutor
import telao,tom,otimizar_tour as ot
ORIG,TOUR=sys.argv[1:3] if len(sys.argv)>2 else ('',''); TROCA={0:2,1:3,2:0,3:1,4:4,5:5}; MAIOR=4940; mem={}
def original(n,c):
    S,B=MAIOR,ot.BL; o=np.zeros((S,S,3),np.uint8); k=(S+B-1)//B
    for x in range(k):
        for y in range(k):
            t=cv2.imread(f'{ORIG}/tiles/node{n-200}/cf_{c}/l_3/c_{x}/tile_{y}.jpg'); X,Y=B*x-1,B*y-1; a,b=max(0,-X),max(0,-Y); w=min(t.shape[1]-a,S-max(X,0)); h=min(t.shape[0]-b,S-max(Y,0)); o[max(Y,0):max(Y,0)+h,max(X,0):max(X,0)+w]=t[b:b+h,a:a+w]
    return o
def face(raiz,n,c,S,l=2):
    "face já virada, feita da versão maior (4940) reduzida pela metade: menos ruído de compressão"
    if (n,c) not in mem:
        if len(mem)>7: mem.clear()
        f=cv2.resize(original(n,TROCA[c]),(MAIOR//2,)*2,interpolation=cv2.INTER_AREA); mem[(n,c)]=f[::-1,::-1].copy() if c>3 else f
    f=mem[(n,c)]; return f.copy() if S==MAIOR//2 else cv2.resize(f,(S,S),interpolation=cv2.INTER_AREA)
r_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
def limpa(n,im,x,y,z):
    "depois da luz: mesas pretas sem azul, chão sem roxo; no 201, sem o amarelo da propaganda que estava no telão"
    q=im.astype(np.float32); B,G,R=[q[...,k] for k in range(3)]; M=q.max(2)+1e-3; s=(M-q.min(2))/M; Y=q@np.float32([.0722,.7152,.2126])
    k=r_(0,.05,(B-np.maximum(R,G*.97))/M)*r_(.62,.45,s)*.95                      # azul que sobrou
    k=np.maximum(k,r_(.0,.05,(np.minimum(B,R)-G)/M)*r_(.40,.28,s)*.92)             # roxo claro do chão e das mesas
    if n==201: k=np.maximum(k,r_(.0,.08,(G-R)/M)*r_(.08,.2,(G-B)/M)*r_(240,205,Y)*r_(.1,.35,z/np.sqrt(x*x+y*y+z*z))*.95)
    alvo=Y[...,None]*np.float32([1.,1.,1.])
    if n==201: # o teto de LED refletia a moldura amarela
        u,v=telao.ret_xy(n,x,y,z); t=r_(66,60,v)*r_(-170,-90,v)*r_(120,260,u)*r_(1640,1500,u)*r_(.03,.14,(np.minimum(R,G)-B)/M); q=q*(1-t[...,None])+(Y*.62)[...,None]*np.float32([1.04,1.,.99])*t[...,None]
    return np.clip(q+(alvo-q)*k[...,None],0,255).astype(np.uint8)
def colunas(n,im,x,y,z,base=62.):
    "colunas de logos: o fundo volta ao preto e as letras ficam brancas; o que está na frente (madeira, copos, sofás) não muda"
    u,v=telao.ret_xy(n,x,y,z); a,b=telao.G['nos'][str(n)]['x']; un=707+(u-a)*989/(b-a); w=(r_(59,61,un)*r_(264,262,un)+r_(1489,1491,un)*r_(1697,1695,un))*r_(59,61,v)*r_(751,748,v)
    if w.max()<.01: return im
    q=im.astype(np.float32); M=q.max(2)+1e-3; s=(M-q.min(2))/M; Y=q@np.float32([.3,.45,.25]); L=cv2.GaussianBlur(q,(0,0),3.); ML=L.max(2)+1e-3; neutro=np.minimum(r_(.45,.28,(ML-L.min(2))/ML)*r_(.32,.22,(L[...,2]-L[...,0])/ML),r_(.62,.45,s)); k=r_(base*1.18,base*2.5,Y); k=k*k*(3-2*k); f=.17+.83*k
    return np.clip(q*(1-(w*neutro*(1-f))[...,None]),0,255).astype(np.uint8)
def um(n):
    d=f'{TOUR}/tiles/node{n}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(f'{ORIG}/tiles/node{n-200}/cf_6',d+'/cf_6'); return ot.ponto((TOUR,n,{0:617,1:1235,2:2470},None))
_tom,_tel=tom.aplica,telao.aplica; PT=[0]
def tom2(im,x,y,z,P,nit=.45): return limpa(PT[0],_tom(im,x,y,z,P,nit),x,y,z)
def tel2(n,im,x,y,z): im=colunas(n,im,x,y,z); r=_tel(n,im,x,y,z); return im if r is None else r
ot.face=face; tom.aplica=tom2; telao.aplica=tel2
def roda(n): PT[0]=n; return um(n)
if __name__=='__main__':
    N=[int(a) for a in sys.argv[3].split(',')] if len(sys.argv)>3 else range(201,208); cv2.setNumThreads(1)
    with ProcessPoolExecutor() as p:
        for r in p.map(roda,N): print('ponto',r[0],flush=True)
