from trib5 import *
from gente import *
from geral import Z,sem_cor
import shutil
def telao528(N):
    n=528;m=cv2.imread(f'{SRC}/telao/m{n}.webp',0);q=m.copy();cv2.fillPoly(q,[np.int32([(298,1055),(479,1055),(479,1309),(298,1301)])],255);os.makedirs(OUT+'/telao',exist_ok=True);cv2.imwrite(f'{OUT}/telao/m{n}.webp',q,[cv2.IMWRITE_WEBP_QUALITY,80])
    d=cv2.GaussianBlur(cv2.dilate((cv2.subtract(q,m)>60).astype(np.uint8),np.ones((7,7))).astype(np.float32)*(q>60),(0,0),1.2);e=m.shape[1]/1756
    V=(46,-4,8,960,660);im=N.v(*V);o=im.copy();P=np.zeros(im.shape[:2],np.float32);cv2.fillPoly(P,[np.int32([(735,374),(815,374),(800,400),(770,416),(745,412)]),np.int32([(880,378),(960,390),(960,420),(905,405)])],1);o[:]=(46,46,47);N.cola(V,o,cv2.GaussianBlur(P,(0,0),2))
    for c in range(6):
        x,y,z=N.d(c);u,v=telao.ret_xy(n,x,y,z);a=cv2.remap(d,(u*e-.5).astype(np.float32),(v*e-.5).astype(np.float32),1,borderValue=0)[...,None]
        if a.max()<.02: continue
        x1,x2=telao.G['nos'][str(n)]['x'];un=707+(u-x1)*989/(x2-x1);r=cv2.remap(telao.T,((un-60)/200*telao.ST).astype(np.float32),((v-60)/200*telao.ST).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE);N.F[c]=np.clip(N.F[c]*(1-a)+r*a,0,255).astype(np.uint8)
def esm(N,n):
    "19 e 20: só o esmeralda do jogo antigo, na faixa virada para o telão"
    telao.G['nos'];
    for c in(0,1,3,4):
        x,y,z=N.d(c);r=np.sqrt(x*x+y*y+z*z);pan=-np.degrees(np.arctan2(x,z));el=np.degrees(np.arcsin(y/r));t=cv2.dilate(telmask(n,x,y,z),np.ones((3,3)));f=N.F[c].astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2]
        w=((pan>-12)&(pan<115)).astype(np.float32)*(1-t)*np.clip((B/(G+1)-np.where((el>6)&(n==20)&(pan<40),.1,.38))/.1,0,1)*np.clip((.92-R/(G+1))/.1,0,1)
        fora=((pan>5)&(pan<62)&(el<-9.5)) if n==19 else ((pan>-5)&(pan<29)&(el<-7)&(el>-60));w*=~fora
        ex=np.clip((G-np.maximum(R,B))/(G+1)/.08-.15,0,1)*w;k=cv2.GaussianBlur(ex,(0,0),1)[...,None];Y=f@np.float32([.25,.35,.4]);N.F[c]=np.clip(f*(1-k)+(Y*.8)[...,None]*np.float32([.98,1,1.01])*k,0,255).astype(np.uint8)
def roda(n):
    if n in(19,20): N=No(n);esm(N,n);A=[(45,5,80),(85,0,60),(10,0,95)]
    elif n>500 and n<531:
        N=faz5(n) if n in GV else No(n)
        if n==511: N.tela(tuple(Z['511_0'][0]),Z['511_0'][1],br=.9)
        if n==528: telao528(N)
        A=[(p,t,f) for (p,t,f),*_ in GV.get(n,[])][:2]+[(20,-4,80),(-25,-6,80)]
    else: N=No(n);A=[]
    if n==532: ed532(N);A=[(70,0,16),(70,0,50)]
    if n==207: ed207(N);A=[(45,-10,30),(65,0,60)]
    for V,L in RO.get(n,[]): borra(N,V,L);A=[V]+A
    if n==511: A=[(20,8,50)]+A
    if n==528: A=[(46,-4,14)]+A
    t=N.salva();A=(A+[(0,0,95)]*4)[:4]
    cv2.imwrite(f'fixB/w/f{n}.jpg',np.vstack([np.hstack([rot(N.v(*a,660,440,o),f'{n} {a[:3]}') for a in A]) for o in(1,0)]),[1,92]);print(n,t,flush=True)
if __name__=='__main__':
    for n in [int(a) for a in sys.argv[1].split(',')]: roda(n)
