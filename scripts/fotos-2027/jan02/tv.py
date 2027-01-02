import sys;sys.path[:0]=['/home/claude/jan/fixA','/home/claude/jan/fixA/w']
from lib import *
def dirs(pt):
    p,t=np.radians(pt[...,0]),np.radians(pt[...,1]);return np.stack([-np.sin(p)*np.cos(t),np.sin(t),np.cos(p)*np.cos(t)],-1)
def pantilt(d): return np.stack([np.degrees(np.arctan2(-d[...,0],d[...,2])),np.degrees(np.arctan2(d[...,1],np.hypot(d[...,0],d[...,2])))],-1)
def pv(d,V):
    "direcoes -> pixel na vista V=(pan,tilt,fov,W,H)"
    u,v,f=ot.projeta(d[...,0],d[...,1],d[...,2],*V);return np.stack([u,v],-1)
def vp(q,V):
    pan,tilt,fov,W,H=V;f=.5*W/np.tan(np.radians(fov)/2);q=np.asarray(q,float);x,y,z=q[...,0]-W/2+.5,-(q[...,1]-H/2+.5),np.full(q.shape[:-1],f)
    t,p=np.radians(tilt),np.radians(pan);y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t);d=np.stack([x*np.cos(p)-z*np.sin(p),y,x*np.sin(p)+z*np.cos(p)],-1);return d/np.linalg.norm(d,axis=-1,keepdims=True)
def vista_de(D,n,mg=1.5,mx=1100):
    c=D.reshape(-1,3).mean(0);c/=np.linalg.norm(c);pt=pantilt(c);V=(pt[0],pt[1],90.,1000,1000);q=pv(D.reshape(-1,3),V);r=np.abs(q-500).max()*mg/500
    fov=np.degrees(2*np.arctan(r));fov=min(max(fov,2),135);npx=TAM[n]/2*np.tan(np.radians(fov)/2)*2*1.3;W=int(np.clip(npx,300,mx));return (pt[0],pt[1],fov,W,W)
def refina(g,Q,faixa=.13,peso=.25,grau=None,S0=.02):
    "g: cinza da vista; Q: 4 cantos aproximados (TL,TR,BR,BL). Devolve 4 curvas (41 pontos) na fronteira tela/moldura"
    Q=np.asarray(Q,float);N=61;S=np.linspace(S0,1-S0,N);cen=Q.mean(0);L=[];esc=[]
    for i in range(4):
        a,b=Q[i],Q[(i+1)%4];d=b-a;l=np.linalg.norm(d);n=np.array([d[1],-d[0]])/l
        if ((a+b)/2-cen)@n<0:n=-n
        op=abs((Q[(i+2)%4]-a)@n)+abs((Q[(i+3)%4]-b)@n);R=max(5,faixa*op/2*1.0);K=np.arange(-R,R+.5,.5);P=a+S[:,None]*d;X=P[:,None]+K[:,None]*n
        pr=cv2.remap(g,X[...,0].astype(np.float32),X[...,1].astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE).astype(float)
        k=max(1.5,min(4,op*.02));m=int(k*2);cs=np.cumsum(np.pad(pr,((0,0),(m+1,m))  ,mode='edge'),1);I=np.arange(len(K))
        ins=(cs[:,I+m]-cs[:,I])/m;ou=(cs[:,I+2*m]-cs[:,I+m])/m
        dk=pr.min(1,keepdims=True);sc=(ins-ou)/25-np.maximum(ou-45,0)/30;sc=np.clip(sc,-2,3.)+ .6*I/len(I)
        # programacao dinamica: curva suave
        J=len(K);cst=sc[0].copy();bk=[];w=4;
        for s in range(1,N):
            C=np.stack([np.roll(cst,o)-abs(o)*.12 for o in range(-w,w+1)]);
            for o in range(-w,w+1):
                if o>0:C[o+w,:o]=-1e9
                if o<0:C[o+w,o:]=-1e9
            b_=C.argmax(0);bk.append((I-(b_-w)));cst=C.max(0)+sc[s]
        j=int(cst.argmax());pa=[j]
        for q in bk[::-1]:j=q[j];pa.append(j)
        y=K[np.array(pa[::-1])];ok=np.ones(N,bool)
        gr=grau or (3 if l>150 else 1)
        for _ in range(4):
            c=np.polyfit(S[ok],y[ok],gr);e=abs(np.polyval(c,S)-y);ok=e<max(.8,1.5*np.median(e[ok]))
        T=np.linspace(-.06,1.06,57);L.append(a+T[:,None]*d+np.polyval(c,T)[:,None]*n);esc.append(sc[np.arange(N),pa[::-1]].mean())
    return L,esc
def cruza(a,b):
    "intersecao de duas polilinhas"
    best=None
    for i in range(len(a)-1):
        p,r=a[i],a[i+1]-a[i];q=b[:-1];s=b[1:]-q;den=r[0]*s[:,1]-r[1]*s[:,0];den=np.where(abs(den)<1e-9,1e-9,den);t=((q-p)[:,0]*s[:,1]-(q-p)[:,1]*s[:,0])/den;u=((q-p)[:,0]*r[1]-(q-p)[:,1]*r[0])/den
        o=np.maximum(np.maximum(-t,t-1),np.maximum(-u,u-1));j=o.argmin()
        if best is None or o[j]<best[0]:best=(o[j],p+t[j]*r,i+t[j],j+u[j])
    return best
def contorno(L,N=33):
    "corta as 4 curvas nos cantos -> (4,N,2): topo TL>TR, dir TR>BR, baixo BL>BR, esq TL>BL"
    C=[cruza(L[i-1],L[i]) for i in range(4)];o=[]
    for i in range(4):
        t=np.linspace(C[i][3],C[(i+1)%4][2],N);x=np.arange(len(L[i]));o.append(np.stack([np.interp(t,x,L[i][:,k]) for k in(0,1)],-1))
    for i in range(4):o[i][0]=C[i][1];o[i-1][-1]=C[i][1]
    return np.stack([o[0],o[1],o[2][::-1],o[3][::-1]])
def reto(Q,N=33):
    Q=np.asarray(Q,float);s=np.linspace(0,1,N)[:,None];l=lambda a,b:a+(b-a)*s;return np.stack([l(Q[0],Q[1]),l(Q[1],Q[2]),l(Q[3],Q[2]),l(Q[0],Q[3])])
def corrige(C):
    "desvios das curvas em relacao ao quadrilatero reto, para entortar a imagem junto"
    Q=np.array([C[0][0],C[0][-1],C[2][-1],C[2][0]]);return Q,C-reto(Q,C.shape[1])
def poligono(C): return np.concatenate([C[0],C[1][1:],C[2][::-1][1:],C[3][::-1][1:-1]])
