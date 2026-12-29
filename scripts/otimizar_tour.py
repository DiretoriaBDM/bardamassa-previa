"""Tour 360 do Bar da Massa: trata as fotos originais do tour (Release tour-2026-12-25). Versão 5.
1) Luz e cor (tom.py): abre as sombras, tira o azul e o ciano, devolve contraste e nitidez. Calculado na esfera inteira, sem emenda.
2) Telão interno e telão do Camarote (telao.py): a mesma partida, feita por nós, em todos os pontos, por trás de mesas, cadeiras e pilares. A página passa o vídeo por cima, no mesmo lugar.
3) Telão externo (telao_ext.py): arte limpa.
4) WebP em três tamanhos, todos feitos a partir da foto maior, e apaga o que o tour não usa.
Uso: python otimizar_tour.py <pasta do tour, com as fotos originais em tiles/> [pontos separados por vírgula]"""
import cv2,numpy as np,os,sys,glob,re,shutil
from concurrent.futures import ProcessPoolExecutor
import telao,telao_ext,tom
QUAL={0:78,1:77,2:76}; VERSAO='5'; ESPLANADA=(1,3,5,7,9,11,12,14); BL=1022
def direcao(c,a,b):
    o=np.ones_like(a); return {0:(a,-b,o),1:(o,-b,-a),2:(-a,-b,-o),3:(-o,-b,a),4:(a,o,b),5:(a,-o,-b)}[c]
def faces_uv(x,y,z):
    ax,ay,az=abs(x),abs(y),abs(z); F=np.full(x.shape,-1,np.int8);U=np.zeros(x.shape,np.float32);V=np.zeros(x.shape,np.float32)
    with np.errstate(all='ignore'):
        for c,(m,a,b,d) in enumerate([((az>=ax)&(az>=ay)&(z>0),x,-y,az),((ax>az)&(ax>=ay)&(x>0),-z,-y,ax),((az>=ax)&(az>=ay)&(z<=0),-x,-y,az),((ax>az)&(ax>=ay)&(x<=0),z,-y,ax),((ay>ax)&(ay>az)&(y>0),x,z,ay),((ay>ax)&(ay>az)&(y<=0),x,-z,ay)]):
            F[m]=c;U[m]=(a/d)[m];V[m]=(b/d)[m]
    return F,U,V
def face(raiz,n,c,S,l=2):
    "junta os blocos de uma face"
    o=np.zeros((S,S,3),np.uint8); k=(S+BL-1)//BL
    for x in range(k):
        for y in range(k):
            t=cv2.imread(f'{raiz}/tiles/node{n}/cf_{c}/l_{l}/c_{x}/tile_{y}.jpg'); X0,Y0=BL*x-1,BL*y-1; a0,b0=max(0,-X0),max(0,-Y0)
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
def equi(raiz,n,S,W=1024):
    H=W//2; lo,la=np.meshgrid((np.arange(W)+.5)/W*2*np.pi-np.pi,np.pi/2-(np.arange(H)+.5)/H*np.pi); F,U,V=faces_uv(np.sin(lo)*np.cos(la),np.sin(la),np.cos(lo)*np.cos(la)); o=np.zeros((H,W,3),np.uint8)
    for c in np.unique(F): r=cv2.remap(face(raiz,n,int(c),S,0),((U+1)*S/2-.5).astype(np.float32),((V+1)*S/2-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); o[F==c]=r[F==c]
    return o
def trecho(f,S,passo=16):
    "menor retângulo da face em que f(x,y,z) dá verdadeiro (procura de 16 em 16 pontos)"
    g=np.arange(0,S,passo); a,b=np.meshgrid((g+.5)/S*2-1,(g+.5)/S*2-1); m=f(a,b)
    if not m.any(): return None
    ys,xs=np.where(m.any(1))[0],np.where(m.any(0))[0]; return max(0,xs[0]*passo-passo),min(S,(xs[-1]+2)*passo),max(0,ys[0]*passo-passo),min(S,(ys[-1]+2)*passo)
def grava(raiz,n,c,l,im):
    S=im.shape[0]; k=(S+BL-1)//BL
    for x in range(k):
        for y in range(k):
            d=f'{raiz}/tiles/node{n}/cf_{c}/l_{l}/c_{x}'; os.makedirs(d,exist_ok=True); cv2.imwrite(f'{d}/tile_{y}.webp',im[max(0,BL*y-1):min(S,BL*(y+1)+1),max(0,BL*x-1):min(S,BL*(x+1)+1)],[cv2.IMWRITE_WEBP_QUALITY,QUAL[l]])
def ponto(args):
    raiz,n,tam,placa=args; S=tam[2]; P=tom.plano(equi(raiz,n,tam[0]),n in ESPLANADA); q=0; mini=[]
    for c in range(6):
        im=face(raiz,n,c,S); g=(np.arange(S,dtype=np.float32)+.5)/S*2-1; a,b=np.meshgrid(g,g); x,y,z=direcao(c,a,b)
        if placa: # arte do telão externo entra antes do tratamento, no tom da foto
            V,nv,m=placa; r=trecho(lambda a,b:(lambda u,v,f:(u>0)&(u<V[3]-1)&(v>0)&(v<V[4]-1))(*projeta(*direcao(c,a,b),*V)),S)
            if r:
                s_=np.s_[r[2]:r[3],r[0]:r[1]]; u,v,f=projeta(x[s_],y[s_],z[s_],*V); e=f/(S/2); g_=cv2.remap(cv2.GaussianBlur(nv,(0,0),max(.01,.45*e)),u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR); al=cv2.remap(m,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderValue=0)[...,None]/255.; im[s_]=(im[s_]*(1-al)+g_*al).astype(np.uint8); q+=1
        im=tom.aplica(im,x,y,z,P)
        if str(n) in telao.G['nos']:
            r=trecho(lambda a,b:(lambda u,v:(u>40)&(u<1756)&(v>50)&(v<800))(*telao.ret_xy(n,*direcao(c,a,b))),S)
            if r:
                s_=np.s_[r[2]:r[3],r[0]:r[1]]; t=telao.aplica(n,im[s_],x[s_],y[s_],z[s_])
                if t is not None: im[s_]=t; q+=1
        grava(raiz,n,c,2,im); m1=cv2.resize(im,(tam[1],)*2,interpolation=cv2.INTER_AREA); grava(raiz,n,c,1,cv2.addWeighted(m1,1.18,cv2.GaussianBlur(m1,(0,0),.8),-.18,0)); m0=cv2.resize(im,(tam[0],)*2,interpolation=cv2.INTER_AREA); grava(raiz,n,c,0,m0); mini.append(m0)
    # tira de prévia (seis faces pequenas numa imagem só)
    for arq in glob.glob(f'{raiz}/tiles/node{n}/cf_6/l_*/c_*/tile_*.jpg'):
        t=cv2.imread(arq); h,w=t.shape[:2]; v=h>w; s=min(h,w); f=[cv2.resize(i,(s,s),interpolation=cv2.INTER_AREA) for i in mini]; t=(np.vstack if v else np.hstack)(f)[:h,:w]; cv2.imwrite(arq[:-4]+'.webp',t,[cv2.IMWRITE_WEBP_QUALITY,70])
    for arq in glob.glob(f'{raiz}/tiles/node{n}/cf_*/l_*/c_*/tile_*.jpg'): os.remove(arq)
    return n,q
if __name__=='__main__':
    raiz=sys.argv[1].rstrip('/'); marca=raiz+'/tratado.txt'; so=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else None
    if os.path.exists(marca) and open(marca).read().strip().endswith('versão '+VERSAO): print('Já tratado, nada a fazer.'); sys.exit()
    xml=open(raiz+'/pano.xml').read(); T={}
    for p in re.findall(r'<panorama id=.*?</panorama>',xml,re.S): T[int(re.search(r'id="node(\d+)"',p)[1])]=dict(enumerate(sorted(int(a) for a in re.findall(r'<level height="(\d+)"',p))))
    assert len(T)>50
    T={n:t for n,t in T.items() if n<201} # as fotos novas da Arquibancada (201 a 207) já vêm tratadas por arquibancada.py
    for d in os.listdir(raiz+'/tiles'):
        if int(d[4:]) not in T and int(d[4:])<201: shutil.rmtree(f'{raiz}/tiles/{d}')
    for d in glob.glob(raiz+'/tiles/*/*/l_-1'): shutil.rmtree(d)
    if so: T={n:T[n] for n in so}
    for n in T: assert glob.glob(raiz+f'/tiles/node{n}/cf_0/l_2/c_0/tile_0.jpg'),f'faltam as fotos originais do ponto {n}'
    pl={n:telao_ext.pronta(n) for n in telao_ext.VISTA if n in T}; cv2.setNumThreads(1)
    with ProcessPoolExecutor() as p:
        for i,(n,q) in enumerate(p.map(ponto,[(raiz,n,T[n],pl.get(n)) for n in T])): print(i+1,'de',len(T),'ponto',n,'com telão novo' if q else '',flush=True)
    for a in ('skin.js','gginfo.json','preview.jpg'):
        if os.path.exists(f'{raiz}/{a}'): os.remove(f'{raiz}/{a}')
    if os.path.isdir(raiz+'/images'): shutil.rmtree(raiz+'/images')
    if not so: open(marca,'w').write('Luz e cor tratadas, partida própria no telão do salão e do Camarote, arte limpa no telão externo e fotos em WebP. versão '+VERSAO+'\n')
