"""Troca a imagem do telão interno pela mesma partida em todos os pontos (salão e Camarote), na perspectiva certa e por trás do que está na frente.
geometria.json: posição de cada foto em relação ao telão. m<ponto>.png: onde o telão aparece. f<ponto>.png: hastes e grampos do vidro do Camarote, que perdem a cor da imagem antiga."""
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
    m=cv2.imread(f'{A}m{n}.png',0).astype(np.float32); esc=m.shape[1]/1756 # as máscaras novas (201 a 207) têm o dobro do tamanho
    passo=np.abs(np.diff(u,axis=1)); passo=passo[dentro[:,1:]&dentro[:,:-1]]; passo=float(np.median(passo)) if passo.size else 1.
    m=cv2.GaussianBlur(m,(0,0),max(.8,.55*passo*esc))
    al=cv2.remap(m,(u*esc-.5).astype(np.float32),(v*esc-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)/255.
    if al.max()<.02: return None
    x1,x2=G['nos'][str(n)]['x']; un=707+(u-x1)*(1696-707)/(x2-x1)
    tx,ty=(un-60)/200*ST,(v-60)/200*ST; e=passo*ST/200; k=int(np.clip(round(np.log2(max(e,1))),0,3)); t=PIR[k]; f=2.**k
    r=cv2.remap(t,((tx+.5)/f-.5).astype(np.float32),((ty+.5)/f-.5).astype(np.float32),cv2.INTER_LINEAR if e>.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if os.path.exists(f'{A}f{n}.png'):
        h=cv2.remap(cv2.GaussianBlur(cv2.imread(f'{A}f{n}.png',0),(0,0),.9),(u-.5).astype(np.float32),(v-.5).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)[...,None]/255.; c_=im.astype(np.float32).min(2,keepdims=True)*.8; im=im*(1-h)+c_*h
        # colunas de logos: o brilho em volta das letras fica sem azul
        w=(np.clip((un-30)/12,0,1)*np.clip((266-un)/6,0,1)+np.clip((un-1487)/6,0,1)*np.clip((1735-un)/12,0,1))*np.clip((v-40)/12,0,1)*np.clip((800-v)/20,0,1); q=im.astype(np.float32); mx=q.max(2)+1e-3; k=(w*np.clip((q[...,0]-np.maximum(q[...,2],q[...,1]*.98))/mx/.035,0,1))[...,None]; im=q*(1-k)+(q@np.float32([.30,.45,.25]))[...,None]*k
    a=al[...,None]; return np.clip(im*(1-a)+r*a,0,255).astype(np.uint8)
