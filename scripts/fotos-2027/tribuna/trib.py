import sys,os,json,cv2,numpy as np
sys.path.insert(0,'pv/scripts')
import tom,otimizar_tour as ot,telao
from geo import Rm
import arquibancada as aq
tom_ap=aq._tom; tel_ap=aq._tel
import faz; from faz import face
faz.OUT='novo2/tour'
SEL='044,045,047,060,061,077,076,078,048,050,051,058,057,055,053,054,063,065,067,069,075,073,072,070,082,085,086,088,091'.split(',')
ID={f:501+i for i,f in enumerate(SEL)}
sh,J=json.load(open('pose1.json'));X2=json.load(open('x2.json'))
def geo(f):
    x=J[f];s=1636/(X2[f]-58);return {'R':np.eye(3).tolist(),'C':[round(q,5) for q in x[1:]],'x':[round(58+647/s,2),round(58+1636/s,2)]}
def verde(im,y,nr):
    "o ciano da propaganda refletido no vidro vira verde apagado; nas mesas, cadeiras e no teto some. O rosa da transmissão refletido também some"
    f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3;q=lambda k:cv2.GaussianBlur(k,(0,0),1.6)[...,None]
    k=q(np.clip((np.minimum(B,G)-R*1.06)/M/.16,0,1)*np.clip((B/(G+1e-3)-.55)/.25,0,1));p=q(np.clip((np.minimum(B,R)-G*1.05)/M/.14,0,1)*np.clip((B/(R+1e-3)-.5)/.2,0,1))
    Y=(f@np.float32([.2,.5,.3]))[...,None];v=(np.clip((y/nr+.06)/.10,0,1)*np.clip((.42-y/nr)/.10,0,1))[...,None]*.5;c=np.float32([.93,.93,.93])*(1-v)+np.float32([.66,1.02,.70])*v
    f=f*(1-k)+k*Y*c*(.72+.1*v);f=f*(1-p)+p*Y*.9;return np.clip(f,0,255).astype(np.uint8)
def marca(n,im,x,y,z):
    "apaga a marca da emissora refletida no vidro: onde o ciano é forte, fora do telão, só sobra a luz borrada"
    nr=np.sqrt(x*x+y*y+z*z);f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3
    k=np.clip((np.minimum(B,G)-R*1.15)/M/.18,0,1)*np.clip((B/(G+1e-3)-.6)/.2,0,1)*(M>45)*np.clip((y/nr+.10)/.06,0,1)
    u,v=telao.ret_xy(n,x,y,z);k=k*(1-((u>20)&(u<1745)&(v>0)&(v<800)&(z>0)))
    a=k.shape[0]/90;q=cv2.resize(k.astype(np.float32),None,fx=.25,fy=.25,interpolation=3);r=max(3,int(a*1.0/4)*2+1);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((r,r)));q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((3,3)));q=cv2.GaussianBlur(q,(0,0),r/5)
    w=cv2.resize(q,k.shape[::-1]);w=np.clip((w-.25)/.4,0,1)
    if w.max()<.05:return im
    s=a*.9;p=cv2.resize(w*(1),None,fx=.25,fy=.25,interpolation=3);b=cv2.resize(f,None,fx=.25,fy=.25,interpolation=3);den=cv2.GaussianBlur(p,(0,0),s/4)+1e-3;b=cv2.GaussianBlur(b*p[...,None],(0,0),s/4)/den[...,None];b=cv2.resize(b,k.shape[::-1]);w=w[...,None]
    return np.clip(f*(1-w)+w*(b*.9+f*.1),0,255).astype(np.uint8)
def faz1(f,so=None):
    n=ID[f];telao.G['nos'][str(n)]=geo(f);A='pv/scripts/telao/';m=cv2.imread(f'mk2_{f}.png',0);cv2.imwrite(f'{A}m{n}.png',m);os.makedirs('novo2/tour/telao',exist_ok=True);cv2.imwrite(f'novo2/tour/telao/m{n}.webp',cv2.GaussianBlur(m,(0,0),1.),[cv2.IMWRITE_WEBP_QUALITY,80])
    e=cv2.imread(f'g/{f}.jpg')
    if f=='051': from tv51 import tv; e=tv(e)
    e=np.roll(e,int(round(-J[f][0]/360*e.shape[1])),1);P=tom.plano(cv2.resize(e,(1024,512),interpolation=3))
    def f6(c):
        im,x,y,z=face(e,c);im=marca(n,im,x,y,z);im=verde(im,y,np.sqrt(x*x+y*y+z*z));im=tom_ap(im,x,y,z,P);im=aq.limpa(n,im,x,y,z);r=tel_ap(n,im,x,y,z);return im if r is None else r
    faz.grava_tudo(n,f6)
if __name__=='__main__':
    cv2.setNumThreads(1)
    from concurrent.futures import ProcessPoolExecutor as E
    L=sys.argv[1].split(',') if len(sys.argv)>1 else SEL
    with E(4) as p:
        for f,_ in zip(L,p.map(faz1,L)):print(f,end=' ',flush=True)
