from vidro import *
from geral import telmask
import faz
from faz import face as fface
X2=json.load(open('x2.json'))
def prepara(n):
    f=VO.NF[n]
    if f in VO.J: x=VO.J[f];s=1636/(X2[f]-58);telao.G['nos'][str(n)]={'R':np.eye(3).tolist(),'C':list(x[1:]),'x':[58+647/s,58+1636/s]}
def wmarca(n,im,x,y,z):
    "onde o tratamento antigo borrou (mesma conta do trib.marca)"
    nr=np.sqrt(x*x+y*y+z*z);f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3
    k=np.clip((np.minimum(B,G)-R*1.15)/M/.18,0,1)*np.clip((B/(G+1e-3)-.6)/.2,0,1)*(M>45)*np.clip((y/nr+.10)/.06,0,1)
    u,v=telao.ret_xy(n,x,y,z);k=k*(1-((u>20)&(u<1745)&(v>0)&(v<800)&(z>0)))
    a=k.shape[0]/90;q=cv2.resize(k.astype(np.float32),None,fx=.25,fy=.25,interpolation=3);r=max(3,int(a*1.0/4)*2+1);q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((r,r)));q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((3,3)));q=cv2.GaussianBlur(q,(0,0),r/5)
    w=cv2.resize(q,k.shape[::-1]);w=np.clip((w-.25)/.4,0,1);return w
def neutro(im):
    f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3;k=cv2.GaussianBlur(np.clip((np.maximum(B,G)-R*1.02)/M/.08,0,1),(0,0),1)[...,None];mg=np.clip((R-G*1.3)/M/.1,0,1)[...,None]*(R>60)[...,None];f=f*(1-mg)+mg*np.stack([np.minimum(B,G*1.05),G*.95,R],-1);k=k*(1-mg);L=(R*.8+np.minimum(G,R)*.2)*1.12+2;return np.clip(f*(1-k)+L[...,None]*k*np.float32([.97,1,1.01]),0,255).astype(np.uint8)
def cadeira(at,im,x,y,z,ref):
    "devolve o laranja da madeira e do couro onde o tratamento deixou cinza. at: foto de hoje; im: original"
    f=im.astype(np.float32);B,G,R=f[...,0]+1,f[...,1]+1,f[...,2]+1;nr=np.sqrt(x*x+y*y+z*z);el=y/nr
    c=np.clip((R/G-(.62+.55*G/B))/.06,0,1)*np.clip((R/B-.76)/.06,0,1)*np.clip((-.035-el)/.03,0,1)*(R>45)*np.clip((238-R)/18,0,1);a=at.astype(np.float32);Y=a@np.float32([.114,.587,.299]);M=a.max(2)+1;S=(M-a.min(2))/M
    c=cv2.morphologyEx(c.astype(np.float32),cv2.MORPH_OPEN,np.ones((5,5)));c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,np.ones((9,9)));c=cv2.GaussianBlur(c,(0,0),1.5)
    return c,S,Y
def faz5(n,pess=None):
    prepara(n);N=No(n);e=VO.eq(n);P=plano5(n);rel={};C={}
    for c in range(6):
        im=fface(e,c,N.S)[0];x,y,z=N.d(c);t=telmask(n,x,y,z) if c!=2 else np.zeros_like(x);t=cv2.dilate(t,np.ones((3,3)))
        w=wmarca(n,im,x,y,z)
        if w.max()>.05: a=(np.clip(w*2.2,0,1)*(1-t))[...,None];r=tom.aplica(neutro(im),x,y,z,P);N.F[c]=np.clip(N.F[c]*(1-a)+r*a,0,255).astype(np.uint8)
        # o verde apagado que o tratamento antigo pôs no que era azul volta a cinza
        f=N.F[c].astype(np.float32);o=im.astype(np.float32)+1;ex=(f[...,1]-np.maximum(f[...,0],f[...,2]))/(f.max(2)+1);ve=(o[...,1]>o[...,0]*1.12)&(o[...,1]>o[...,2]*1.0)
        k=cv2.GaussianBlur((np.clip((ex-.01)/.03,0,1)*np.clip((o[...,0]/o[...,2]-.95)/.12,0,1)*(1-cv2.GaussianBlur(ve.astype(np.float32),(0,0),2))*(1-t)).astype(np.float32),(0,0),1)[...,None];N.F[c]=np.clip(f*(1-k)+k*(f@np.float32([.25,.4,.35]))[...,None],0,255).astype(np.uint8)
        k,S,Y=cadeira(N.F[c],im,x,y,z,None);C[c]=(k*(1-t),S,Y)
    # cor de referência: as próprias cadeiras que ficaram certas
    am=[];
    for c,(k,S,Y) in C.items():
        m=(k>.9)&(S>.5)&(Y>40)&(Y<200)
        if m.sum()>50: am.append((N.F[c][m]/Y[m][:,None])[::7])
    ref=np.median(np.vstack(am),0) if am else np.float32([.38,.84,1.55])
    for c,(k,S,Y) in C.items():
        if k.max()<.05 or n not in(507,521,523,528): continue
        f=N.F[c].astype(np.float32);boa=(k*np.clip((S-.38)/.15,0,1))*(Y>25);s=N.S/90*1.2;q=lambda a:cv2.resize(cv2.GaussianBlur(cv2.resize(a.astype(np.float32),None,fx=.25,fy=.25,interpolation=3),(0,0),s/4),(N.S,N.S));den=q(boa)+.03
        cr=np.stack([(q(f[...,i]/(Y+1)*boa)+.03*ref[i])/den for i in range(3)],-1);cr=cr/(cr@np.float32([.114,.587,.299]))[...,None]
        hi=np.clip((Y-190)/60,0,1)[...,None];cr=cr*(1-hi*.5)+hi*.5;cr=cr*.86+.14;fal=(k*np.clip((.56-S)/.14,0,1)*np.clip((cv2.GaussianBlur(Y,(0,0),4)-46)/18,0,1))[...,None]
        if n==507: x,y,z=N.d(c);fal=fal*np.clip((y/np.sqrt(x*x+y*y+z*z)+.43)/.03,0,1)[...,None]
        N.F[c]=np.clip(f*(1-fal)+(Y*.93)[...,None]*cr*fal,0,255).astype(np.uint8)
    for g in GV.get(n,[]):
        V,vd,M=novo(n,g,P);x,y,z=dirv(V);M=M*(1-cv2.dilate(telmask(n,x,y,z),np.ones((3,3))));N.cola(V,vd,M)
    return N
if __name__=='__main__':
    for n in [int(a) for a in sys.argv[1].split(',')]:
        N=faz5(n);np.save(f'fixB/w/F{n}.npy',np.stack(N.F))
        A=[(p,t,f,660,449) for (p,t,f),*_ in GV.get(n,[])][:2]+[(20,-10,60,660,449),(-20,-12,70,660,449)]
        cv2.imwrite(f'fixB/w/t{n}.jpg',np.vstack([np.hstack([rot(N.v(*a,o=o),str(n)) for a in A]) for o in(1,0)]),[1,92]);print(n,flush=True)
