"""Luz e cor das fotos do tour: abre as sombras, segura as janelas, tira o azul e o ciano da luz do dia misturada e devolve contraste.
O ajuste é calculado uma vez por ponto, na esfera inteira, e aplicado em cada face: não aparece emenda entre os blocos."""
import cv2,numpy as np
LIN=((np.arange(256)/255.)**2.2).astype(np.float32); PY=np.float32([.0722,.7152,.2126]) # BGR
def _cx(x,r): return cv2.blur(np.hstack([x[:,-2*r:],x,x[:,:2*r]]),(2*r+1,2*r+1),borderType=cv2.BORDER_REPLICATE)[:,2*r:-2*r]
def plano(eq,fora=False):
    """eq: foto do ponto em equirretangular pequena (BGR). fora: Esplanada"""
    E=LIN[eq]; h,w=eq.shape[:2]; Y=E@PY; L=np.log2(Y+.002); r=16; e=.22; m=_cx(L,r); v=_cx(L*L,r)-m*m; a=v/(v+e); A=_cx(a,r); B0=_cx(m*(1-a),r); B=A*L+B0
    pes=np.broadcast_to(np.cos((np.arange(h)+.5)/h*np.pi-np.pi/2)[:,None],Y.shape); o=np.argsort(B.ravel()); cw=np.cumsum(pes.ravel()[o]); q=lambda p:float(B.ravel()[o[np.searchsorted(cw,p*cw[-1])]]); med=q(.5)
    M=E.max(2); mi=E.min(2); s=(M-mi)/(M+1e-4); ok=((s<.62)&(Y>.07)&(Y<.95)&(E[...,0]>E[...,2]*1.02)&(E[...,1]<E[...,0]*1.12)) if fora else ((s<.42)&(Y>.02)&(Y<.6)); rb=np.ones(3)
    if ok.sum()>2000: c=(E[ok]*pes[ok][:,None]).sum(0); c/=c[1]; al,f,(lo,hi)=((np.array([.972,1.022,1.012]),.95,(.70,1.55)) if fora else (np.array([.985,1.,1.008]),.68,(.80,1.28))); rb=np.clip((al/c)**f,lo,hi)
    if fora: rb/=(rb@PY)
    alvo=np.clip(np.log2(.15 if fora else .125)-med,-.45,2.4)*(.45 if fora else .66)
    return dict(A=A.astype(np.float32),B=B0.astype(np.float32),rb=rb.astype(np.float32),med=med,alvo=float(alvo),k=.30 if fora else .38,fora=fora)
def _amostra(P,x,y,z,esc=8):
    """coeficientes do ajuste na direção de cada pixel (calculados em baixa e ampliados)"""
    H,W=x.shape; xs,ys,zs=[c[::esc,::esc].astype(np.float32) for c in(x,y,z)]; n=np.sqrt(xs*xs+ys*ys+zs*zs); lo=np.arctan2(xs,zs); la=np.arcsin(np.clip(ys/n,-1,1)); h,w=P['A'].shape; u=((lo/np.pi+1)/2*w-.5)%w; v=(.5-la/np.pi)*h-.5; o=[]
    for G in(P['A'],P['B']): g=cv2.remap(np.hstack([G,G[:,:2]]),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); M=np.float32([[esc,0,0],[0,esc,0]]); o.append(cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    return o
def aplica(im,x,y,z,P,nit=.45):
    A,B0=_amostra(P,x,y,z); a=LIN[im]; Y=a@PY; B=A*np.log2(Y+.002)+B0; med=P['med']; d=med-B; g=P['alvo']+P['k']*d*np.where(d>0,1.,.32 if P['fora'] else .6).astype(np.float32); g=np.clip(g,-1.2,2.3); g-=np.clip(B+g-np.log2(.86 if P['fora'] else .70),0,3)*.75; a*=np.exp2(g)[...,None]; a*=P['rb']; Y=a@PY
    # azul e ciano perdem cor; verde das plantas, dourado, couro e madeira ficam
    M=a.max(2); m=a.min(2); s=(M-m)/(M+1e-5); az=np.clip((a[...,0]-np.maximum(a[...,2],a[...,1]*(.93 if P['fora'] else .86)))/(M+1e-5)/.10,0,1)*np.clip(s/.12,0,1); tq=np.clip((np.minimum(a[...,0],a[...,1])-a[...,2]*1.04)/(M+1e-5)/.14,0,1)*np.clip((a[...,0]/(a[...,1]+1e-5)-.62)/.2,0,1); az=np.maximum(az*.86,tq*.78); a+=(Y[...,None]*np.float32([1.015,1.,.99])-a)*az[...,None]
    if P['fora']: k=(np.clip((a@PY-.26)/.22,0,1)*np.clip((.42-s)/.14,0,1))[...,None]; a+=((a@PY)[...,None]-a)*k; a*=np.float32([.945,1.,1.03]) # céu nublado e parede branca sem tom, com um toque quente
    a=a*(1+a/2.6)/(1+a)*1.34; o=np.clip(a,0,1)**(1/2.2); o=o*o*(3-2*o)*.36+o*.64; Yo=o@PY; v=(1.16 if P['fora'] else 1.07)+.05*np.clip((o[...,2]-o[...,0])*2,0,1); o=Yo[...,None]+(o-Yo[...,None])*v[...,None]; o=np.clip(o*255,0,255).astype(np.uint8)
    return cv2.addWeighted(o,1+nit,cv2.GaussianBlur(o,(0,0),1.05),-nit,0) if nit else o
