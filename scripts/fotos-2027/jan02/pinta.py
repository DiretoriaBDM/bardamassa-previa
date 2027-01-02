from tv import *
import hashlib
_T=cv2.imread('pv/scripts/telao/telao.jpg');_px=lambda u:int(round((u-60)/200*391.));JG=_T[:,_px(262):_px(1491)]
SS=3
def camada_poli(polis,V,borda=.7,menos=()):
    W,H=V[3],V[4];m=np.zeros((H*SS,W*SS),np.uint8)
    for p in polis:cv2.fillPoly(m,[np.int32(np.round((np.asarray(p,float)+.5)*SS*16))],255,16,4)
    for p in menos:cv2.fillPoly(m,[np.int32(np.round((np.asarray(p,float)+.5)*SS*16))],0,16,4)
    return cv2.resize(cv2.GaussianBlur(m,(0,0),SS*borda),(W,H),interpolation=3).astype(np.float32)/255
def coons(C,V,img=None,ganho=1.,folga=.8):
    "imagem da partida esticada no contorno C (4,N,2) da vista V. devolve (cor, alfa)"
    img=JG if img is None else img;W,H=V[3],V[4];N=C.shape[1];Q=np.float32([C[0][0],C[0][-1],C[2][-1],C[2][0]])
    Hi=cv2.getPerspectiveTransform(Q,np.float32([(0,0),(1,0),(1,1),(0,1)])).astype(float)
    def hom(P):
        q=np.stack([P[...,0],P[...,1],np.ones_like(P[...,0])],-1)@Hi.T;return q[...,:2]/q[...,2:]
    # desvio de cada borda em funcao do parametro (s ou t) ja em coordenadas da tela
    G=[]
    for i,(a,b,k) in enumerate([(0,1,0),(1,2,1),(3,2,0),(0,3,1)]):
        d=Q[b]-Q[a];l2=d@d;u=((C[i]-Q[a])@d)/l2;base=Q[a]+u[:,None]*d;s=hom(base)[:,k];o=np.argsort(s);G.append((s[o],(C[i]-base)[o]))
    f=lambda i,s:np.stack([np.interp(s,G[i][0],G[i][1][:,k]) for k in(0,1)],-1)
    x0,y0=np.floor(C.reshape(-1,2).min(0)-4).astype(int);x1,y1=np.ceil(C.reshape(-1,2).max(0)+5).astype(int);x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
    P=np.stack(np.meshgrid(np.arange(x0,x1,dtype=float),np.arange(y0,y1,dtype=float)),-1);st=hom(P)
    for _ in range(6):
        s=np.clip(st[...,0],0,1);t=np.clip(st[...,1],0,1);D=(1-t)[...,None]*f(0,s)+t[...,None]*f(2,s)+s[...,None]*f(1,t)+(1-s)[...,None]*f(3,t);st=hom(P-D)
    tw=max(24,int(max(np.linalg.norm(Q[1]-Q[0]),np.linalg.norm(Q[2]-Q[3]))*1.15));th=max(16,int(max(np.linalg.norm(Q[3]-Q[0]),np.linalg.norm(Q[2]-Q[1]))*1.15));tw=min(tw,img.shape[1]);th=min(th,img.shape[0]);j=cv2.resize(img,(tw,th),interpolation=3)
    r=cv2.remap(j,(st[...,0]*tw-.5).astype(np.float32),(st[...,1]*th-.5).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
    cor=np.zeros((H,W,3),np.float32);cor[y0:y1,x0:x1]=np.clip(r*ganho,0,255);p=poligono(C);c=p.mean(0);e=p-c;p=p+e/np.linalg.norm(e,axis=1,keepdims=True)*folga
    return cor,camada_poli([p],V,.6)
def aplica(n,cam,prova=False):
    "cam: lista (V,cor,alfa). Grava so os blocos que mudaram. Devolve quantos."
    S=TAM[n];tot=0;N2={};sub={}
    for c in range(6):
        im=None;M=None
        for V,cor,al in cam:
            g=(np.arange(S,dtype=np.float32)+.5)/S*2-1;gg=g[::16];a,b=np.meshgrid(gg,gg);u,v_,_=ot.projeta(*ot.direcao(c,a,b),*V);ok=(u>-80)&(u<V[3]+80)&(v_>-80)&(v_<V[4]+80)
            # margem: dilata 2 celulas
            ok=cv2.dilate(ok.astype(np.uint8),np.ones((5,5)))>0
            if not ok.any():continue
            ys,xs=np.where(ok.any(1))[0],np.where(ok.any(0))[0];sl=np.s_[ys[0]*16:min(S,ys[-1]*16+16),xs[0]*16:min(S,xs[-1]*16+16)]
            a,b=np.meshgrid(g[sl[1]],g[sl[0]]);u,v_,_=ot.projeta(*ot.direcao(c,a,b),*V);u,v_=u.astype(np.float32),v_.astype(np.float32)
            A=cv2.remap(al.astype(np.float32),u,v_,1,borderValue=0);A[A<.008]=0
            if not A.any():continue
            if im is None:im=le(SRC,n,c,2).astype(np.float32);M=np.zeros((S,S),np.float32)
            # cor pre-multiplicada evita sujeira na borda
            C=cv2.remap(cor.astype(np.float32),u,v_,1,borderMode=cv2.BORDER_REPLICATE);im[sl]=im[sl]*(1-A[...,None])+C*A[...,None];M[sl]=np.maximum(M[sl],A)
        if im is not None:N2[c]=(np.clip(im+.5,0,255).astype(np.uint8),M)
    import shutil;shutil.rmtree(f'{OUT}/tiles/node{n}',ignore_errors=True)
    def grava(c,l,im,M):
        nonlocal tot
        s=im.shape[0];k=(s+BL-1)//BL
        for x in range(k):
            for y in range(k):
                q=np.s_[max(0,BL*y-1):min(s,BL*(y+1)+1),max(0,BL*x-1):min(s,BL*(x+1)+1)]
                if not (M[q]>.008).any():continue
                o=cv2.imread(tp(SRC,n,c,l,x,y));t=im[q][:o.shape[0],:o.shape[1]];assert t.shape==o.shape,(n,c,l,x,y,t.shape,o.shape)
                p=tp(OUT,n,c,l,x,y);os.makedirs(os.path.dirname(p),exist_ok=True);cv2.imwrite(p,t,[cv2.IMWRITE_WEBP_QUALITY,{0:80,1:80,2:82}[l]]);tot+=1
    mini=None;p6=f'{SRC}/tiles/node{n}/cf_6/l_0/c_0/tile_0.webp'
    if N2 and os.path.exists(p6):mini=cv2.imread(p6).astype(np.float32)
    for c,(im,M) in N2.items():
        grava(c,2,im,M)
        for l in(1,0):
            s=nivel(n,l);old=le(SRC,n,c,l).astype(np.float32);d=cv2.resize(im,(s,s),interpolation=3);k=S/s;m=cv2.resize(cv2.GaussianBlur(cv2.dilate((M>.02).astype(np.float32),np.ones((int(k*2)|1,)*2)),(0,0),k*.5),(s,s),interpolation=3);m[m<.01]=0
            if l==1:d=cv2.addWeighted(d,1.18,cv2.GaussianBlur(d,(0,0),.8),-.18,0)
            grava(c,l,np.clip(old*(1-m[...,None])+d*m[...,None]+.5,0,255).astype(np.uint8),m)
        if mini is not None:
            h,w=mini.shape[:2];s=min(h,w);d=cv2.resize(im,(s,s),interpolation=3);m=cv2.resize(cv2.dilate((M>.02).astype(np.float32),np.ones((7,7))),(s,s),interpolation=3)[...,None];q=np.s_[c*s:c*s+s,:] if h>w else np.s_[:,c*s:c*s+s];mini[q]=mini[q]*(1-m)+d*m
    if mini is not None:
        p=f'{OUT}/tiles/node{n}/cf_6/l_0/c_0/tile_0.webp';os.makedirs(os.path.dirname(p),exist_ok=True);cv2.imwrite(p,np.clip(mini+.5,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,72]);tot+=1
    face.cache_clear();return tot
