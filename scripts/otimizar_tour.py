"""Tour 360 do Bar da Massa: trata as imagens.
1) Esplanada: tira o tom azulado das fotos (equilíbrio de branco).
2) Salão: a janela do telão que estava sem sinal no dia das fotos recebe a logo oficial.
Uso: python otimizar_tour.py <pasta do tour original>   (rodar uma vez só sobre as fotos originais)"""
import cv2,numpy as np,json,os,sys,glob
from concurrent.futures import ProcessPoolExecutor
AQUI=os.path.dirname(os.path.abspath(__file__)); W,H=1200,900
J=json.load(open(AQUI+'/janelas.json')); GANHO=json.load(open(AQUI+'/cores.json'))
L=cv2.imread(AQUI+'/logo.png'); L=cv2.cvtColor(L,cv2.COLOR_BGR2GRAY)
TAM={0:617,1:1235,2:2470}
def direcao(c,a,b):
    o=np.ones_like(a)
    return {0:(a,-b,o),1:(o,-b,-a),2:(-a,-b,-o),3:(-o,-b,a),4:(a,o,b),5:(a,-o,-b)}[c]
def logo_no(args):
    raiz,n=args; d=J[n]; q=np.float32(d['q']); mud=0
    lw=np.linalg.norm(q[1]-q[0]); lh=np.linalg.norm(q[3]-q[0])
    # logo com 58% da largura da janela, centralizada
    A=1000; B=A*lh/lw; k=min(.58,.62*B/505); w,h=1000*k,505*k
    x,y=(A-w)/2,(B-h)/2
    Hq=cv2.getPerspectiveTransform(np.float32([[0,0],[A,0],[A,B],[0,B]]),q)
    G=np.linalg.inv(Hq); p,t=np.radians(d['c']),np.radians(3); f=.5*W/np.tan(np.radians(d['fov'])/2)
    for arq in glob.glob(f'{raiz}/tiles/node{n}/cf_*/l_*/c_*/tile_*.jpg'):
        s=arq.split('/'); c=int(s[-4][3:]); l=int(s[-3][2:]); cx=int(s[-2][2:]); cy=int(s[-1][5:-4])
        if c==6 or l not in TAM: continue
        im=None; S=TAM[l]
        hh,ww=cv2.imread(arq).shape[:2]
        u=np.arange(ww)+max(0,cx*1022-1); v=np.arange(hh)+max(0,cy*1022-1)
        a,b=np.meshgrid((u+.5)/S*2-1,(v+.5)/S*2-1); X,Y,Z=direcao(c,a,b)
        x_,z_=X*np.cos(p)+Z*np.sin(p),-X*np.sin(p)+Z*np.cos(p)
        y_,z2=Y*np.cos(t)-z_*np.sin(t),Y*np.sin(t)+z_*np.cos(t)
        with np.errstate(all='ignore'):
            U=f*x_/z2+W/2; V=-f*y_/z2+H/2
        ok=z2>1e-3; U=np.where(ok,U,-1e6); V=np.where(ok,V,-1e6)
        den=G[2,0]*U+G[2,1]*V+G[2,2]
        gx=(G[0,0]*U+G[0,1]*V+G[0,2])/den; gy=(G[1,0]*U+G[1,1]*V+G[1,2])/den
        mx=((gx-x)/k).astype(np.float32); my=((gy-y)/k).astype(np.float32)
        dentro=(mx>-20)&(mx<1020)&(my>-20)&(my<525)&ok
        if not dentro.any(): continue
        # reduz a logo antes de aplicar, para não serrilhar
        passo=np.abs(np.diff(mx,axis=1))[dentro[:,1:]]; passo=float(np.median(passo)) if passo.size else 1
        g=cv2.GaussianBlur(L,(0,0),max(.6,passo*.55))
        al=cv2.remap(g,mx,my,cv2.INTER_LINEAR,borderValue=0).astype(np.float32)/255*dentro
        im=cv2.imread(arq).astype(np.float32); m=al[...,None]*.93
        cor=np.float32([250,244,240]); im=im*(1-m)+cor*m
        cv2.imwrite(arq,np.clip(im,0,255).astype(np.uint8),[1,88]); mud+=1
    return n,mud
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
def cor_no(args):
    raiz,n=args; q=0
    for arq in glob.glob(f'{raiz}/tiles/node{n}/cf_*/l_*/c_*/tile_*.jpg'):
        cv2.imwrite(arq,neutra(cv2.imread(arq),GANHO[n]),[1,84]); q+=1
    return n,q
def limpa(raiz):
    # apaga imagens de pontos que o tour não usa e a interface antiga
    import re,shutil
    usa=set(re.findall(r'tiles/(node\d+)/',open(raiz+'/pano.xml').read())); q=0
    if len(usa)<50: return
    for d in os.listdir(raiz+'/tiles'):
        if d not in usa: shutil.rmtree(f'{raiz}/tiles/{d}'); q+=1
    for a in ('skin.js','gginfo.json','preview.jpg'):
        if os.path.exists(f'{raiz}/{a}'): os.remove(f'{raiz}/{a}')
    if os.path.isdir(raiz+'/images'): shutil.rmtree(raiz+'/images')
    print('pontos em uso',len(usa),'pastas apagadas',q)
if __name__=='__main__':
    raiz=sys.argv[1].rstrip('/'); marca=raiz+'/tratado.txt'
    if os.path.exists(marca): print('Já tratado, nada a fazer.'); sys.exit()
    with ProcessPoolExecutor() as p:
        print('cor',list(p.map(cor_no,[(raiz,n) for n in GANHO]))); print('logo',list(p.map(logo_no,[(raiz,n) for n in J])))
    limpa(raiz)
    open(marca,'w').write('Cor da Esplanada e janela do telão tratadas em 25/12/2026.\n')
