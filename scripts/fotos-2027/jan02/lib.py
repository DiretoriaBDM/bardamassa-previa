import sys,os,re,json,functools
os.chdir('/home/claude/jan');sys.path[:0]=['/home/claude/jan','/home/claude/jan/pv/scripts']
import cv2,numpy as np,otimizar_tour as ot
cv2.setNumThreads(2)
SRC='prev/tour';OUT='fixA/tour';BL=1022
TAM={int(m[2]):int(m[1]) for m in re.finditer(r'<input height="(\d+)"[^>]*node(\d+)/',open(SRC+'/pano.xml').read())}
PT=json.loads(re.search(r'var PT=(\{.*?\})',open(SRC+'/index.html',encoding='utf8').read())[1])
def tp(r,n,c,l,x,y): return f'{r}/tiles/node{n}/cf_{c}/l_{l}/c_{x}/tile_{y}.webp'
def nivel(n,l): S=TAM[n];return S if l==2 else S//2 if l==1 else S//4
def le(r,n,c,l):
    "junta a face; se o bloco nao existe em r (fixA), pega do original"
    S=nivel(n,l);k=(S+BL-1)//BL;o=np.zeros((S,S,3),np.uint8)
    for x in range(k):
        for y in range(k):
            p=tp(r,n,c,l,x,y)
            if not os.path.exists(p):p=tp(SRC,n,c,l,x,y)
            t=cv2.imread(p);X,Y=max(0,BL*x-1),max(0,BL*y-1);h=min(t.shape[0],S-Y);w=min(t.shape[1],S-X);o[Y:Y+h,X:X+w]=t[:h,:w]
    for s in(np.s_[:,-1],np.s_[-1]):
        if not o[s].any():o[s]=o[:,-2] if s[0]==slice(None) else o[-2]
    return o
@functools.lru_cache(12)
def face(r,n,c,l=2): return le(r,n,c,l)
def raios(pan,tilt,fov,W,H):
    f=.5*W/np.tan(np.radians(fov)/2);u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5);x,y,z=u,-v,np.full_like(u,f)
    t,p=np.radians(tilt),np.radians(pan);y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t);return x*np.cos(p)-z*np.sin(p),y,x*np.sin(p)+z*np.cos(p)
def amostra(r,n,x,y,z,l=2):
    F,U,V=ot.faces_uv(x,y,z);o=np.zeros(x.shape+(3,),np.uint8);S=nivel(n,l)
    for c in np.unique(F):
        q=cv2.remap(face(r,n,int(c),l),((U+1)*S/2-.5).astype(np.float32),((V+1)*S/2-.5).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE);o[F==c]=q[F==c]
    return o
def v(n,pan,tilt,fov,W=900,H=600,r=SRC,l=None):
    if l is None:l=2 if W/fov>7 else 1
    return amostra(r,n,*raios(pan,tilt,fov,W,H),l)
def eq(n,p0,p1,t0,t1,W,r=SRC,l=1):
    "faixa em graus (pan cresce p/ a esquerda)"
    H=int(W*(t1-t0)/(p1-p0));a,b=np.meshgrid(np.radians(-(p1-(np.arange(W)+.5)/W*(p1-p0))),np.radians(t1-(np.arange(H)+.5)/H*(t1-t0)))
    return amostra(r,n,np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b),l)
def grade(im,p0,p1,t0,t1,ps=30,ts=10):
    H,W=im.shape[:2]
    for p in range(int(np.ceil(p0/ps))*ps,int(p1)+1,ps):
        X=int((p1-p)/(p1-p0)*W);cv2.line(im,(X,0),(X,8),(0,255,255),2);cv2.putText(im,str(p),(X+3,14),0,.45,(0,255,255),1)
    return im
def rot(im,s):
    cv2.putText(im,s,(6,22),0,.6,(0,0,0),4);cv2.putText(im,s,(6,22),0,.6,(0,255,255),1);return im
def folha(nome,ims,cols,q=90):
    while len(ims)%cols:ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(nome,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,q])
