"""Tour 360 do Bar da Massa: trata as fotos originais do tour (Release tour-2026-12-25).
1) Salão: o telão interno mostra a mesma imagem em todos os pontos (a que aparece no Camarote).
2) Esplanada: corrige PREMIUM no telão externo e tira o tom azulado.
3) Converte tudo para WebP, com cerca de 40% do peso, e apaga o que o tour não usa.
Uso: python otimizar_tour.py <pasta do tour, com as fotos originais em tiles/>"""
import cv2,numpy as np,json,os,sys,glob,re,shutil
from concurrent.futures import ProcessPoolExecutor
import telao
AQUI=os.path.dirname(os.path.abspath(__file__)); GANHO=json.load(open(AQUI+'/cores.json')); QUAL={0:62,1:68,2:68}
VERSAO='3'
def neutra(im,g):
    x=np.clip(im.astype(np.float32)*np.float32(g),0,255).astype(np.uint8)
    h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); H_=h[...,0].astype(np.float32)
    # só os tons de azul e ciano perdem cor; verde das plantas, dourado e madeira ficam como estão
    peso=np.clip((H_-88)/10,0,1)*np.clip((140-H_)/10,0,1)
    S_,V_=h[...,1].astype(np.float32),h[...,2].astype(np.float32)
    ceu=np.clip((V_-195)/25,0,1)*np.clip((75-S_)/25,0,1)*((H_>30)&(H_<150))  # céu nublado sem esverdear
    peso=np.maximum(peso,ceu*1.15)
    h[...,1]=(h[...,1]*(1-.8*peso)).astype(np.uint8)
    return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)

def direcao(c,a,b):
    o=np.ones_like(a); return {0:(a,-b,o),1:(o,-b,-a),2:(-a,-b,-o),3:(-o,-b,a),4:(a,o,b),5:(a,-o,-b)}[c]
def faces_uv(x,y,z):
    ax,ay,az=abs(x),abs(y),abs(z); F=np.full(x.shape,-1,np.int8);U=np.zeros(x.shape,np.float32);V=np.zeros(x.shape,np.float32)
    with np.errstate(all='ignore'):
        for c,(m,a,b,d) in enumerate([((az>=ax)&(az>=ay)&(z>0),x,-y,az),((ax>az)&(ax>=ay)&(x>0),-z,-y,ax),((az>=ax)&(az>=ay)&(z<=0),-x,-y,az),((ax>az)&(ax>=ay)&(x<=0),z,-y,ax),((ay>ax)&(ay>az)&(y>0),x,z,ay),((ay>ax)&(ay>az)&(y<=0),x,-z,ay)]):
            F[m]=c;U[m]=(a/d)[m];V[m]=(b/d)[m]
    return F,U,V
def face(raiz,n,c,S):
    o=np.zeros((S,S,3),np.uint8); k=(S+1021)//1022
    for x in range(k):
        for y in range(k):
            t=cv2.imread(f'{raiz}/tiles/node{n}/cf_{c}/l_2/c_{x}/tile_{y}.jpg'); X0,Y0=1022*x-1,1022*y-1; a0,b0=max(0,-X0),max(0,-Y0)
            w=min(t.shape[1]-a0,S-max(X0,0)); h=min(t.shape[0]-b0,S-max(Y0,0)); o[max(Y0,0):max(Y0,0)+h,max(X0,0):max(X0,0)+w]=t[b0:b0+h,a0:a0+w]
    return o
def vista(raiz,n,pan,tilt,fov,W,H,S):
    f=.5*W/np.tan(np.radians(fov)/2); u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5); d=np.stack([u,-v,np.full_like(u,f)],-1)
    t,p=np.radians(tilt),np.radians(pan); x,y,z=d[...,0],d[...,1],d[...,2]; y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t); x,z=x*np.cos(p)-z*np.sin(p),x*np.sin(p)+z*np.cos(p)
    F,U,V=faces_uv(x,y,z); o=np.zeros((H,W,3),np.uint8)
    for c in np.unique(F):
        r=cv2.remap(face(raiz,n,int(c),S),((U+1)*S/2-.5).astype(np.float32),((V+1)*S/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); o[F==c]=r[F==c]
    return o
def projeta(x,y,z,pan,tilt,fov,W,H):
    t,p=np.radians(tilt),np.radians(pan); f=.5*W/np.tan(np.radians(fov)/2); x,z=x*np.cos(p)+z*np.sin(p),-x*np.sin(p)+z*np.cos(p); y,z=y*np.cos(t)-z*np.sin(t),y*np.sin(t)+z*np.cos(t)
    with np.errstate(all='ignore'): u,v=f*x/z+W/2-.5,-f*y/z+H/2-.5
    return np.where(z>1e-3,u,-1e5),np.where(z>1e-3,v,-1e5),f
# --- telão externo: "PREMUIM" vira "PREMIUM" trocando de lugar as próprias letras U e I da foto
def bloco(v,q,corte):
    q=np.float32(q); w=int(round(q[1][0]-q[0][0])); h=int(round(max(q[3][1]-q[0][1],q[2][1]-q[1][1]))); k=3
    R=cv2.getPerspectiveTransform(q,np.float32([[0,0],[w*k,0],[w*k,h*k],[0,h*k]])); r=cv2.warpPerspective(v,R,(w*k,h*k),flags=cv2.INTER_CUBIC)
    c=int(round((corte-q[0][0])*k)); n=np.hstack([r[:,c:],r[:,:c]]); x=w*k-c; s=6; a=np.linspace(0,1,2*s)[None,:,None]; n[:,x-s:x+s]=(n[:,x-s-1:x-s]*(1-a)+n[:,x+s:x+s+1]*a).astype(np.uint8)
    b=cv2.warpPerspective(n,np.linalg.inv(R),(v.shape[1],v.shape[0]),flags=cv2.INTER_AREA); m=np.zeros(v.shape[:2],np.uint8); cv2.fillConvexPoly(m,q.astype(int),255)
    m=cv2.GaussianBlur(cv2.erode(m,np.ones((15,15))),(0,0),2.5); return b,m
def placas(raiz):
    V3,V5,V7=(-105.5,16.1,14,1200,900),(-114.9,7.6,9,1200,700),(-15.6,7.7,6,1200,500); o={}
    v=vista(raiz,3,*V3,2470); o[3]=(V3,)+bloco(v,[(536,188),(829,218),(830,600),(537,573)],737)
    v=vista(raiz,5,*V5,2470); o[5]=(V5,)+bloco(v,[(524,40),(772,50),(772,390),(524,385)],696)
    v=vista(raiz,7,*V7,2470); n=v.copy(); n[262:400,975:1078]=v[262:400,985:1088]; yy,xx=np.mgrid[:500,:1200]; lim=np.interp(np.arange(1200),[960,1000,1050,1100,1160],[378,358,342,334,326])
    o[7]=(V7,n,cv2.GaussianBlur(((xx>965)&(xx<1088)&(yy>262)&(yy<lim[None])).astype(np.uint8)*255,(0,0),2)); return o
def ponto(args):
    raiz,n,tam,placa=args; q=[0,0]
    for arq in glob.glob(f'{raiz}/tiles/node{n}/cf_*/l_*/c_*/tile_*.jpg'):
        s=arq.split('/'); c=int(s[-4][3:]); l=int(s[-3][2:]); cx=int(s[-2][2:]); cy=int(s[-1][5:-4]); im=cv2.imread(arq)
        if c<6 and l in QUAL:
            S=tam[l]; h,w=im.shape[:2]; a,b=np.meshgrid((np.arange(w)+1022*cx-1+.5)/S*2-1,(np.arange(h)+1022*cy-1+.5)/S*2-1); x,y,z=direcao(c,a,b)
            if str(n) in telao.G['nos']:
                r=telao.aplica(n,im,x,y,z)
                if r is not None: im=r; q[1]+=1
            if placa:
                P,nv,m=placa; u,v,f=projeta(x,y,z,*P); k=(u>0)&(u<P[3]-1)&(v>0)&(v<P[4]-1)
                if k.any():
                    e=f/(S/2); nv_=cv2.GaussianBlur(nv,(0,0),max(.01,.45*e)); g=cv2.remap(nv_,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR); al=cv2.remap(m,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)[...,None]/255.; im=(im*(1-al)+g*al).astype(np.uint8); q[1]+=1
            if str(n) in GANHO: im=neutra(im,GANHO[str(n)])
        elif str(n) in GANHO: im=neutra(im,GANHO[str(n)])
        cv2.imwrite(arq[:-4]+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,QUAL.get(l,60)]); os.remove(arq); q[0]+=1
    return n,q[0],q[1]
if __name__=='__main__':
    raiz=sys.argv[1].rstrip('/'); marca=raiz+'/tratado.txt'
    if os.path.exists(marca) and open(marca).read().strip().endswith('versão '+VERSAO): print('Já tratado, nada a fazer.'); sys.exit()
    xml=open(raiz+'/pano.xml').read(); T={}
    for p in re.findall(r'<panorama id=.*?</panorama>',xml,re.S): T[int(re.search(r'id="node(\d+)"',p)[1])]=dict(enumerate(sorted(int(a) for a in re.findall(r'<level height="(\d+)"',p))))
    assert len(T)>50
    for d in os.listdir(raiz+'/tiles'):
        if int(d[4:]) not in T: shutil.rmtree(f'{raiz}/tiles/{d}')
    for d in glob.glob(raiz+'/tiles/*/*/l_-1'): shutil.rmtree(d)
    assert glob.glob(raiz+'/tiles/node27/cf_0/l_2/c_0/tile_0.jpg'),'faltam as fotos originais'
    pl=placas(raiz)
    with ProcessPoolExecutor() as p: r=list(p.map(ponto,[(raiz,n,T[n],pl.get(n)) for n in T]))
    print('pontos',len(r),'imagens',sum(a[1] for a in r),'com telão novo',sum(1 for a in r if a[2]))
    for a in ('skin.js','gginfo.json','preview.jpg'):
        if os.path.exists(f'{raiz}/{a}'): os.remove(f'{raiz}/{a}')
    if os.path.isdir(raiz+'/images'): shutil.rmtree(raiz+'/images')
    open(marca,'w').write('Telão interno padronizado, PREMIUM corrigido, cor da Esplanada e fotos em WebP. versão '+VERSAO+'\n')
