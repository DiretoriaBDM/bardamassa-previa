import sys,os;os.chdir('/home/claude/jan');sys.path[:0]=['/home/claude/jan','/home/claude/jan/pv/scripts','/home/claude/jan/fixB']
import cv2,numpy as np,re,json
cv2.setNumThreads(1)
import otimizar_tour as ot,tom,telao
SRC='prev/tour';OUT='fixB/tour';BL=1022
TAM={int(m[2]):int(m[1]) for m in re.finditer(r'<input height="(\d+)"[^>]*node(\d+)/',open(SRC+'/pano.xml').read())}
G5={'nos':{}}
def lado(d):
    o=0;k=0
    while os.path.exists(f'{d}/c_{k}/tile_0.webp'): w=cv2.imread(f'{d}/c_{k}/tile_0.webp').shape[1];o=BL*k-(k>0)+w;k+=1
    return o
def face(raiz,n,c,l):
    d=f'{raiz}/tiles/node{n}/cf_{c}/l_{l}';S=lado(f'{SRC}/tiles/node{n}/cf_{c}/l_{l}');o=np.zeros((S,S,3),np.uint8);k=(S+BL-1)//BL
    for x in range(k):
        for y in range(k):
            p=f'/c_{x}/tile_{y}.webp';t=cv2.imread(d+p if os.path.exists(d+p) else f'{SRC}/tiles/node{n}/cf_{c}/l_{l}'+p)
            if t is None: continue
            X,Y=BL*x-1,BL*y-1;a,b=max(0,-X),max(0,-Y);w=min(t.shape[1]-a,S-max(X,0));h=min(t.shape[0]-b,S-max(Y,0));o[max(Y,0):max(Y,0)+h,max(X,0):max(X,0)+w]=t[b:b+h,a:a+w]
    return o
def dirs(c,S):
    g=(np.arange(S,dtype=np.float32)+.5)/S*2-1;a,b=np.meshgrid(g,g);return [q.astype(np.float32) for q in ot.direcao(c,a,b)]
def vista(F,pan,tilt,fov,W,H):
    f=.5*W/np.tan(np.radians(fov)/2);u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5);x,y,z=u,-v,np.full_like(u,f);t,p=np.radians(tilt),np.radians(pan)
    y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t);x,z=x*np.cos(p)-z*np.sin(p),x*np.sin(p)+z*np.cos(p)
    C,U,V=ot.faces_uv(x,y,z);o=np.zeros((H,W,3),np.uint8)
    for c in np.unique(C):
        S=F[c].shape[0];r=cv2.remap(F[c],((U+1)*S/2-.5).astype(np.float32),((V+1)*S/2-.5).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE);o[C==c]=r[C==c]
    return o
class No:
    def __init__(s,n,raiz=SRC):
        s.n=n;s.F=[face(raiz,n,c,2) for c in range(6)];s.O=[face(SRC,n,c,2) for c in range(6)] if raiz!=SRC else [f.copy() for f in s.F];s.S=s.F[0].shape[0];s.D={}
    def d(s,c):
        return dirs(c,s.S)
    def v(s,p,t,f,W=660,H=440,o=0): return vista(s.O if o else s.F,p,t,f,W,H)
    def rec(s,V,c,mar=0):
        "recorte da face c que cai dentro da vista"
        W,H=V[3:5];return ot.trecho(lambda a,b:(lambda u,v,f:(u>-mar)&(u<W+mar)&(v>-mar)&(v<H+mar))(*ot.projeta(*ot.direcao(c,a,b),*V)),s.S,8)
    def cada(s,V,mar=0):
        for c in range(6):
            r=s.rec(V,c,mar)
            if r:
                q=np.s_[r[2]:r[3],r[0]:r[1]];g=lambda a,b:(np.arange(a,b,dtype=np.float32)+.5)/s.S*2-1;x,y,z=[np.asarray(k,np.float32) for k in ot.direcao(c,*np.meshgrid(g(r[0],r[1]),g(r[2],r[3])))];u,v,f=ot.projeta(x,y,z,*V);yield c,q,u.astype(np.float32),v.astype(np.float32),x,y,z
    def mapa(s,V,M,soft=0):
        "máscara desenhada na vista -> por face"
        o={}
        for c,q,u,v,*_ in s.cada(V):
            a=cv2.remap(M,u,v,1,borderValue=0);A=np.zeros((s.S,s.S),np.float32);A[q]=a
            if A.max()>.004:o[c]=A
        return o
    def cola(s,V,im,M):
        "cola imagem editada na vista (com máscara 0..1) de volta nas faces"
        for c,q,u,v,*_ in s.cada(V):
            a=cv2.remap(M.astype(np.float32),u,v,1,borderValue=0)[...,None]
            if a.max()<.004: continue
            r=cv2.remap(im,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);s.F[c][q]=np.clip(s.F[c][q]*(1-a)+r*a,0,255).astype(np.uint8)
    def tela(s,V,q,fr=(),br=.94,fundo=None,rec=None,com=None):
        "nossa partida no quadrilátero q (sup esq, sup dir, inf dir, inf esq) da vista V; fr: polígonos do que está na frente"
        q=np.float32(q);SS=3;W,H=V[3:5]
        tw=max(64,int(np.linalg.norm(q[1]-q[0])*1.5))
        for c,sl,u,v,*_ in s.cada(V,60):
            esc=np.abs(np.diff(u,axis=1));esc=float(np.median(esc[(np.abs(u[:,1:]-q[:,0].mean())<W)])) if esc.size else 1
            j=JG if fundo is None else fundo;w=min(j.shape[1],max(48,int(np.linalg.norm(q[1]-q[0])/max(esc,.05)*1.15)));w2=max(w,int(np.linalg.norm(q[3]-q[0])/max(esc,.05)*j.shape[1]/j.shape[0]*1.0));w2=min(w2,j.shape[1]);j=cv2.resize(j,(w2,int(w2*j.shape[0]/j.shape[1])),interpolation=cv2.INTER_AREA);jh,jw=j.shape[:2]
            if w<w2*.7: j=cv2.GaussianBlur(j,(0,0),sigmaX=.45*w2/w,sigmaY=.3)
            M3=cv2.getPerspectiveTransform(q,np.float32([(0,0),(jw,0),(jw,jh),(0,jh)]));M3*=np.sign((M3@np.append(q.mean(0),1))[2]);P=np.stack([u,v,np.ones_like(u)],-1)@M3.T.astype(np.float32);ok=P[...,2]>1e-6;P2=np.where(ok,P[...,2],1);r=cv2.remap(j,np.where(ok,P[...,0]/P2,-9e3).astype(np.float32),np.where(ok,P[...,1]/P2,-9e3).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
            m=np.zeros(((H+200)*SS,(W+200)*SS),np.uint8);po=lambda g:np.int32([((a+100.)*SS,(b+100.)*SS) for a,b in g]);cv2.fillPoly(m,[po(q)],255,cv2.LINE_AA)
            for g in fr: cv2.fillPoly(m,[po(g)],0,cv2.LINE_AA)
            m=cv2.GaussianBlur(m,(0,0),max(.8,SS*.6*esc));a=(cv2.remap(m,(u+100)*SS,(v+100)*SS,1)/255.)[...,None]
            if a.max()<.01: continue
            s.F[c][sl]=np.clip(s.F[c][sl]*(1-a)+r.astype(np.float32)*br*a,0,255).astype(np.uint8)
    def salva(s,lim=2):
        n=s.n;tot=0;mini=[];mud=False
        for c in range(6):
            dif=np.abs(s.F[c].astype(np.int16)-s.O[c]).max(2)>lim;dif=cv2.morphologyEx(dif.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
            im=s.F[c]
            if dif.any(): mud=True
            for l in(2,1,0):
                if l==2: N=im;M=cv2.dilate(dif,np.ones((9,9)))
                else:
                    O=face(SRC,n,c,l);S=O.shape[0]
                    if not dif.any(): N=O;M=None
                    else:
                        m1=cv2.resize(im,(S,S),interpolation=3)
                        if l==1:m1=cv2.addWeighted(m1,1.18,cv2.GaussianBlur(m1,(0,0),.8),-.18,0)
                        M=cv2.resize(cv2.dilate(dif,np.ones((9,9)))*255,(S,S),interpolation=3);M=cv2.dilate(M,np.ones((3,3)));a=cv2.GaussianBlur((M>0).astype(np.float32),(0,0),.7)[...,None];N=np.clip(O*(1-a)+m1*a,0,255).astype(np.uint8);M=(a[...,0]>.01).astype(np.uint8)
                if M is not None and M.any():
                    S=N.shape[0];k=(S+BL-1)//BL
                    for x in range(k):
                        for y in range(k):
                            q=np.s_[max(0,BL*y-1):min(S,BL*(y+1)+1),max(0,BL*x-1):min(S,BL*(x+1)+1)]
                            if M[q].any():
                                d=f'{OUT}/tiles/node{n}/cf_{c}/l_{l}/c_{x}';os.makedirs(d,exist_ok=True);cv2.imwrite(f'{d}/tile_{y}.webp',N[q],[cv2.IMWRITE_WEBP_QUALITY,82]);tot+=1
                if l==0:mini.append(N)
        p=f'tiles/node{n}/cf_6/l_0/c_0/tile_0.webp'
        if mud and os.path.exists(f'{SRC}/{p}'):
            t=cv2.imread(f'{SRC}/{p}');h,w=t.shape[:2];v=h>w;q=min(h,w);f=[cv2.resize(i,(q,q),interpolation=3) for i in mini];t=(np.vstack if v else np.hstack)(f)[:h,:w];os.makedirs(os.path.dirname(f'{OUT}/{p}'),exist_ok=True);cv2.imwrite(f'{OUT}/{p}',t,[cv2.IMWRITE_WEBP_QUALITY,75]);tot+=1
        return tot
_T=cv2.imread('pv/scripts/telao/telao.jpg');_px=lambda u:int(round((u-60)/200*391.));JG=_T[:,_px(262):_px(1491)]
def rot(im,s,c=(0,255,255)):
    im=im.copy();cv2.putText(im,s,(6,22),0,.6,(0,0,0),4);cv2.putText(im,s,(6,22),0,.6,c,1);return im
def grade(im,p=100):
    im=im.copy()
    for x in range(0,im.shape[1],p): cv2.line(im,(x,0),(x,im.shape[0]),(255,255,0),1);cv2.putText(im,str(x),(x+2,10),0,.38,(0,255,255),1)
    for y in range(0,im.shape[0],p): cv2.line(im,(0,y),(im.shape[1],y),(255,255,0),1);cv2.putText(im,str(y),(2,y+12),0,.38,(0,255,255),1)
    return im
def folha(nome,I,col=3):
    while len(I)%col:I.append(np.zeros_like(I[0]))
    cv2.imwrite(nome,np.vstack([np.hstack(I[i:i+col]) for i in range(0,len(I),col)]),[1,91])
