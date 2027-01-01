import cv2,numpy as np
from pla import junta,P
from scipy.ndimage import gaussian_filter as G
import sys
K=1.5;X0,Y0=2480,1480
c=lambda v:int(round(v/K))
def faz(t,grava=False):
    M,h,w=junta(t)
    for x in range(1,5):           # emenda de 1 px entre os pedaços
        for d in(-1,0):
            col=x*w+d;b=M[:,col,3]<M[:,col-2,3];M[b,col]=M[b,col-2]
    for y in range(1,5):
        for d in(-1,0):
            l=y*h+d;b=M[l,:,3]<M[l-2,:,3];M[l,b]=M[l-2,b]
    Z=M[Y0:2200,X0:3520,:3];O=Z.astype(np.float32).copy();H,W=O.shape[:2]
    # peças
    piso=cv2.medianBlur(cv2.resize(Z,None,fx=1,fy=1),5)
    def peca(x0,y0,x1,y1):
        s=O[c(y0):c(y1),c(x0):c(x1)];f=np.median(np.concatenate([s[:,:3].reshape(-1,3),s[:,-3:].reshape(-1,3)]),0);B,g,R=s[...,0],s[...,1],s[...,2]
        fs=(f[2]-f[0])/(f[2]+1);cor=np.clip(((R-B)/(R+1)-fs-.10)/.08,0,1)*np.clip((R-f[2]*.55)/12,0,1);Y=s.mean(2)/f.mean();m=np.clip((.60-Y)/.22,0,1);m=np.maximum(m,cor);n=(m>.3).astype(np.uint8);q,l,st,_=cv2.connectedComponentsWithStats(n,connectivity=8);ok=np.isin(l,[i for i in range(1,q) if st[i,4]>25]);ok=cv2.dilate(ok.astype(np.uint8),np.ones((3,3)));return s.copy(),(m*ok)[...,None]
    ce=peca(366,268,452,410);cd=peca(1247,268,1333,410)
    mesa=O[c(652):c(719),c(317):c(424)].copy();mesa=cv2.resize(mesa,(66,62),interpolation=3)
    copo=O[c(290):c(309),c(593):c(610)].copy();mc=np.clip((copo.mean(2)-O[c(300),c(570)].mean()*1.25)/30,0,1)[...,None]
    pe=O[c(793):c(833),c(340):c(400)].copy();fpe=O[c(840),c(330)];mp=np.clip((.6-pe.mean(2)/fpe.mean())/.2,0,1)[...,None]
    # limpa o piso
    lim=c(313);ap=np.zeros((H,W),bool)
    ap[c(47):c(482),c(313):c(1430)]=1;ap[c(47):c(482),c(1384):c(1430)]&=True;ap[c(140):c(645),c(74):c(215)]=1;ap[c(552):c(756),c(1055):c(1143)]=1
    perna=np.zeros((H,W),bool);perna[:c(58)]=1  # pernas das cadeiras do balcão ficam
    fonte=np.zeros((H,W),bool);fonte[c(484):c(560),c(320):c(1215)]=1;fonte[c(560):c(640),c(520):c(1050)]=1;fonte[c(20):c(45),c(480):c(700)]=1;fonte[c(70):c(470),c(1400):c(1440)]=1;fonte[c(560):c(700),c(1000):c(1052)]=1;fonte[c(760):c(900),c(1050):c(1200)]=1
    fe=np.zeros((H,W),bool);fe[c(60):c(640),c(222):c(306)]=1;fe[c(650):c(700),c(70):c(235)]=1;fe[c(90):c(135),c(70):c(300)]=1
    # desenho das juntas
    yj=[c(v) for v in(22,135,247.5,360.5,473,585,698)];xj=[c(v) for v in(447.5,577.3,706.8,836.3,966,1096,1225.5,1355)]
    jm=np.zeros((H,W),bool)
    for y in yj:jm[y-3:y+4]=1
    for x in xj+[c(188)]:jm[:,x-3:x+4]=1
    N=O.copy()
    for F,A in((fonte,ap&(np.arange(W)[None]>=lim)),(fe,ap&(np.arange(W)[None]<lim))):
        k=F&~jm;L=np.zeros_like(O);num=np.zeros((H,W,3));den=np.zeros((H,W))+1e-9
        for s,p in((14,1),(45,.03),(140,.0008)):num+=np.dstack([G((O[...,i]*k).astype(np.float64),s) for i in range(3)])*p;den+=G(k.astype(np.float64),s)*p
        L=num/den[...,None]
        L=np.dstack([G(L[...,i],6) for i in range(3)])
        # perfil da junta: razão medida em trecho limpo
        yr=c(585);a=O[yr-4:yr+5,c(520):c(1050)].mean(1);ph=(a/((a[0]+a[-1])/2));xr=c(836.3);a=O[c(484):c(570),xr-4:xr+5].mean(0);pv=(a/((a[0]+a[-1])/2))
        R=np.ones((H,W,3))
        for y in yj:
            if y-4>=0:R[y-4:y+5]*=ph[:,None]
        for x in (xj if F is fonte else [c(188)]):R[:,x-4:x+5]*=pv[None]
        rg=np.random.RandomState(1).normal(0,.5,(H,W,1));nv=L*R+rg
        m=G(A.astype(np.float32),1.2)[...,None]*np.maximum(A,G(A.astype(np.float32),1.2)>.02)[...,None]
        N=N*(1-m)+nv*m
    # pernas do balcão de volta
    y1=c(58);leg=np.clip((.72-O[:y1].mean(2)/np.maximum(N[:y1].mean(2),1))/.2,0,1);leg[:,:]*=(np.arange(y1)<c(47))[:,None];N[:y1]=N[:y1]*(1-leg[...,None])+O[:y1]*leg[...,None]
    lisa=slice(c(47)-1,c(47)+2)
    px=lambda u,v,z:((u+18.35)/44.3*4255-X0,((v*.8660254-z*.5)+5.35)/43.1*4140-Y0)
    FIL=[(9.65,[(12.72,2),(14.1,2),(15.5,2)]),(11.65,[(12.72,2),(14.05,2),(15.55,2)]),(13.6,[(12.72,2),(14.45,2),(15.95,2)]),(15.5,[(12.95,2),(14.5,2)])]
    sh=np.zeros((H,W),np.float32);V=[]
    for u,T in FIL:
        for v0,k in T:
            x,y=px(u,v0,1.05);y2=y+62*k;cv2.fillPoly(sh,[np.int32([(x-20,y+40),(x+36,y+40),(x+62,y+62),(x+62,y2+66),(x-10,y2+66)])],1.);V.append((x,y,k))
            for j in range(k):
                for s in(-1,1):cv2.ellipse(sh,(int(x+s*60+10),int(y+62*j+75)),(24,15),0,0,360,.9,-1)
    sh=G(sh,11)*(.34 if t=='claro' else .42);ba=np.ones((H,W));ba[:c(50)]=G(ba,1)[:c(50)];N*=1-np.clip(sh,0,.45)[...,None]
    def cola(s,m,x,y):
        x=int(round(x));y=int(round(y));a,b=s.shape[:2];N[y:y+a,x:x+b]=N[y:y+a,x:x+b]*(1-m)+s*m
    for x,y,k in V:       # de trás para a frente
        yb=y+62*k;cola(pe,mp,x-20,yb-5)
    for x,y,k in V:
        for j in range(k):
            yy=y+62*j+2;cola(ce[0],ce[1],x-33-ce[0].shape[1]+6,yy-4);cola(cd[0],cd[1],x+33-6,yy-4)
    for x,y,k in V:
        for j in range(k):cola(mesa,np.ones((62,66,1)),x-33,y+62*j)
        yb=int(round(y+62*k));x0=int(round(x-33));N[yb:yb+3,x0:x0+66]*=.45
        cola(copo,mc,x-copo.shape[1]/2,y+62*k/2-9)
    a=(slice(c(566),c(650)),slice(c(461),c(492)));N[a]=O[a]
    Z[:]=np.clip(N,0,255).astype(np.uint8)
    if grava:
        import glob
        for f in glob.glob(f'{P}{t}-t-?-?.webp'):
            xx,yy=map(int,f[:-5].split('-')[-2:])
            if yy in(1,2) and xx in(2,3,4):
                i=cv2.imread(f,-1);a,b=i.shape[:2];n=M[yy*h:yy*h+a,xx*w:xx*w+b];d=np.abs(n[...,:3].astype(int)-i[...,:3]).max()
                if d>3:cv2.imwrite(f,n if i.shape[2]==4 else n[...,:3],[cv2.IMWRITE_WEBP_QUALITY,88]);print('gravou',f)
        f=f'{P}{t}-t.webp';i=cv2.imread(f,-1);a,b=i.shape[:2];q=cv2.resize(M,(b,a),interpolation=3);y0,y1,x0,x1=int(Y0/4140*a),int(2200/4140*a),int(X0/4255*b),int(3520/4255*b);i[y0:y1,x0:x1,:3]=q[y0:y1,x0:x1,:3];cv2.imwrite(f,i,[cv2.IMWRITE_WEBP_QUALITY,90])
    return Z
if __name__=='__main__':
    R=[cv2.resize(faz(t,len(sys.argv)>1),None,fx=1.25,fy=1.25,interpolation=2) for t in('claro','escuro')];cv2.imwrite('pn.jpg',np.vstack(R))
