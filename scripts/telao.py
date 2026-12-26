"""Troca a imagem do telão interno pela mesma imagem em todos os pontos, na perspectiva certa e por trás do que está na frente."""
import cv2,numpy as np,json,os
A=os.path.dirname(os.path.abspath(__file__))+'/telao/'
G=json.load(open(A+'geometria.json')); c0,c1,RA=G['c']; D,EX,EZ=[np.array(G[k]) for k in ('D','ex','ez')]
T=cv2.imread(A+'telao.jpg'); PIR=[T]; ST=391.
for _ in range(3): PIR.append(cv2.resize(PIR[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
def ret_xy(n,x,y,z):
    "direção no panorama -> posição no plano do telão (px do retificado)"
    g=G['nos'][str(n)]; R=np.array(g['R']); d=np.stack([x,y,z],-1)@R; C=np.array(g['C'])-np.array([c0,0,c1])
    dp=d-(d@D)[...,None]*D; cp=C-(C@D)*D; a=(dp**2).sum(-1); b=(dp@cp); q=b*b-a*((cp**2).sum()-RA*RA)
    with np.errstate(all='ignore'): t=(-b+np.sqrt(q))/a
    ok=(q>0)&(t>0); t=np.where(ok,t,0); X=C+t[...,None]*d; th=np.arctan2(X@EX,X@EZ); ok&=np.abs(th)<1.35
    return np.where(ok,(th*RA+3.90+.3)*200,-1e4),np.where(ok,(2.285+.3-X@D)*200,-1e4)
def aplica(n,im,x,y,z):
    "im: imagem (uint8) e as direções de cada pixel; devolve a imagem nova ou None se o telão não aparece"
    u,v=ret_xy(n,x,y,z); dentro=(u>40)&(u<1756)&(v>50)&(v<800)
    if not dentro.any(): return None
    m=cv2.imread(f'{A}m{n}.png',0).astype(np.float32)
    passo=np.abs(np.diff(u,axis=1)); passo=passo[dentro[:,1:]&dentro[:,:-1]]; passo=float(np.median(passo)) if passo.size else 1.
    m=cv2.GaussianBlur(m,(0,0),max(.8,.55*passo))
    al=cv2.remap(m,(u-.5).astype(np.float32),(v-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)/255.
    if al.max()<.02: return None
    x1,x2=G['nos'][str(n)]['x']; un=707+(u-x1)*(1696-707)/(x2-x1)
    tx,ty=(un-60)/200*ST,(v-60)/200*ST; e=passo*ST/200; k=int(np.clip(round(np.log2(max(e,1))),0,3)); t=PIR[k]; f=2.**k
    r=cv2.remap(t,((tx+.5)/f-.5).astype(np.float32),((ty+.5)/f-.5).astype(np.float32),cv2.INTER_LINEAR if e>.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    a=al[...,None]; return np.clip(im*(1-a)+r*a,0,255).astype(np.uint8)
