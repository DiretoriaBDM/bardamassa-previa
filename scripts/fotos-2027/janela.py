import cv2,numpy as np
from vw import vista
T=cv2.imread('pv/scripts/telao/telao.jpg'); T=T[:,round((264-60)/200*391.):round((1491-60)/200*391.)]; TH,TW=T.shape[:2]
# foto: [lon,lat,fov, recorte da nossa partida (fração), quadro TL TR BR BL, contornos, tampas, modo]
J={'401':[145,-2,70,(.3,1),[(138,225),(537,203),(537,655),(138,552)],[[(137,222),(200,234),(300,241),(400,233),(475,217),(508,209),(537,200),(537,645),(400,640),(330,604),(250,574),(190,558),(137,552)]],[[(476,0),(506,0),(506,640),(474,640)]],''],
'402':[130,-2,75,(.42,1),[(266,232),(541,165),(541,765),(266,562)],[[(266,228),(350,236),(420,226),(480,203),(520,172),(541,150),(541,645),(385,645),(330,598),(266,564)]],[],''],
'413':[140,2,50,(.2,1),[(-2,238),(507,105),(507,520),(-2,442)],[[(-2,236),(68,232),(137,224),(250,207),(330,191),(425,158),(470,130),(507,100),(507,388),(425,397),(137,419),(68,427),(-2,433)]],[[(68,0),(137,0),(137,640),(66,640)],[(422,0),(456,0),(456,640),(420,640)]],''],
'1IB':[38,8,50,(0,.5),[(198,188),(567,70),(567,700),(198,560)],[[(198,188),(300,163),(430,128),(567,72),(567,466),(198,466)]],[[(430,0),(467,0),(467,640),(428,640)]],'faixa'],
'1IB:2':[58,0,40,(.4,.78),[(100,-80),(560,-150),(560,612),(100,488)],[[(276,262),(305,243),(333,233),(333,568),(276,532)],[(360,222),(400,208),(440,205),(497,211),(497,592),(360,572)]],[],'faixa3'],
'404':[128,0,40,(0,.5),[(300,240),(800,165),(800,800),(300,640)],[[(325,237),(561,216),(562,612),(325,645)],[(598,212),(768,178),(768,562),(598,596)]],[],''],
'6IB':[18,-3,40,(.15,.5),[(270,-40),(592,-120),(592,455),(270,385)],[[(272,216),(350,268),(350,402),(272,397)],[(386,0),(592,0),(592,452),(386,407)]],[],'rede'],
'7IB':[55,-3,40,(.1,.6),[(-10,-10),(480,-150),(480,425),(-10,330)],[[(14,0),(118,0),(118,232),(14,232)],[(143,0),(203,0),(207,250),(143,232)],[(230,232),(322,205),(322,387),(230,377)],[(341,200),(430,205),(474,235),(474,422),(341,393)]],[],'rede'],
'7IB:2':[48,12,40,(0,.35),[(165,262),(430,170),(430,830),(165,830)],[[(170,284),(258,252),(258,312),(168,314)],[(290,240),(343,214),(343,312),(290,312)]],[],'rede'],
'2IB':[25,5,60,(0,.55),[(275,60),(612,-40),(612,550),(275,470)],[[(331,234),(400,227),(480,230),(560,245),(605,262),(611,548),(560,522),(520,509),(450,493),(331,478)]],[],'faixa2'],
'3IB':[100,5,50,(0,.28),[(439,40),(567,5),(567,430),(439,395)],[[(439,45),(500,30),(567,0),(566,311),(439,311)]],[],'rede'],
'403':[95,0,40,(0,.5),[(501,236),(800,200),(800,860),(501,700)],[[(501,236),(620,226),(720,214),(796,203),(794,645),(501,645)]],[],''],
}
def troca(e,n,prova=0):
    lo,la,fv,(a,b),Q,R,X,modo=J[n]; W=e.shape[1]; k=3; w,h=800*k,640*k; im=vista(e,lo,la,fv,w,h); S=np.float32([[a*TW,0],[b*TW,0],[b*TW,TH],[a*TW,TH]]); t=cv2.GaussianBlur(T,(0,0),.8)
    nv=cv2.warpPerspective(t,cv2.getPerspectiveTransform(S,np.float32(Q)*k),(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(np.float32(r)*k) for r in R],255)
    if X: cv2.fillPoly(m,[np.int32(np.float32(r)*k) for r in X],0)
    m=cv2.GaussianBlur(m,(0,0),2.2).astype(np.float32)/255.; f=im.astype(np.float32)
    if modo=='rede': L=cv2.GaussianBlur(f.max(2),(0,0),1.); M=cv2.GaussianBlur(cv2.dilate(cv2.resize(L,None,fx=.25,fy=.25),np.ones((27,27))),(0,0),6); M=cv2.resize(M,(w,h)); q=np.clip((L/(M+1)-.42)/.3,0,1); m*=q*q*(3-2*q)
    nv=nv*.92
    if modo.startswith('faixa'): # faixa jateada do vidro: a cor de trás muda, as letras ficam
        y0,y1={'faixa':(375,441),'faixa2':(322,388),'faixa3':(252,319)}[modo]; xx=np.arange(w)/k; f2=np.zeros((h,w),np.float32); f2[y0*k:y1*k]=1; f2=cv2.GaussianBlur(f2,(0,0),1.5)[...,None]
        pb=cv2.GaussianBlur(nv,(0,0),18); lum=cv2.GaussianBlur(f,(0,0),1).min(2,keepdims=True); nvf=.45*pb+.55*np.float32([205,205,202]); 
        nv=nv*(1-f2)+nvf*f2
    o=f*(1-m[...,None])+nv*m[...,None]
    if prova: return im,np.clip(o,0,255).astype(np.uint8)
    # volta para a esfera
    EH=W//2; lon,lat=np.meshgrid((np.arange(W)+.5)/W*2*np.pi-np.pi,np.pi/2-(np.arange(EH)+.5)/EH*np.pi); p,q=np.radians(lo),np.radians(la); x=np.sin(lon-p)*np.cos(lat); z=np.cos(lon-p)*np.cos(lat); y=np.sin(lat); y,z=y*np.cos(q)-z*np.sin(q),y*np.sin(q)+z*np.cos(q); F=.5*w/np.tan(np.radians(fv)/2)
    with np.errstate(all='ignore'): U=np.where(z>.05,F*x/z+w/2-.5,-1e4).astype(np.float32);V_=np.where(z>.05,-F*y/z+h/2-.5,-1e4).astype(np.float32)
    al=cv2.remap(m,U,V_,cv2.INTER_LINEAR,borderValue=0)[...,None]; c=cv2.remap(np.clip(o,0,255).astype(np.uint8),U,V_,cv2.INTER_LINEAR)
    al=(al>.004).astype(np.float32); return (e*(1-al)+c*al).astype(np.uint8)
def todas(e,n):
    for j in J:
        if j.split(':')[0]==n: e=troca(e,j)
    if n in B: e=borra(e,n)
    return e
B={'1IB':(115,-30,26,900,1100,[(228,494),(692,410),(694,498),(234,588)]),'7IB':(55,-3,40,800,640,[(376,532),(498,548),(498,590),(376,586)])}
def borra(e,n):
    lo,la,fv,w,h,Q=B[n]; im=vista(e,lo,la,fv,w,h); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(Q)],255); m=cv2.GaussianBlur(m,(0,0),2)/255.; r=14 if n=='1IB' else 6; o=im*(1-m[...,None])+cv2.GaussianBlur(im,(0,0),r)*m[...,None]
    W=e.shape[1];EH=W//2; lon,lat=np.meshgrid((np.arange(W)+.5)/W*2*np.pi-np.pi,np.pi/2-(np.arange(EH)+.5)/EH*np.pi); p,q=np.radians(lo),np.radians(la); x=np.sin(lon-p)*np.cos(lat); z=np.cos(lon-p)*np.cos(lat); y=np.sin(lat); y,z=y*np.cos(q)-z*np.sin(q),y*np.sin(q)+z*np.cos(q); F=.5*w/np.tan(np.radians(fv)/2)
    with np.errstate(all='ignore'): U=np.where(z>.05,F*x/z+w/2-.5,-1e4).astype(np.float32);V_=np.where(z>.05,-F*y/z+h/2-.5,-1e4).astype(np.float32)
    al=cv2.remap(m.astype(np.float32),U,V_,cv2.INTER_LINEAR,borderValue=0)[...,None]; c=cv2.remap(o.astype(np.uint8),U,V_,cv2.INTER_LINEAR); return (e*(1-al)+c*al).astype(np.uint8)
if __name__=='__main__':
    L=[]
    for n in J: L.append(cv2.resize(troca(cv2.imread(f'g/{n.split(":")[0]}.jpg'),n,1)[1],(800,640),interpolation=3))
    L+=[L[0]]*(len(L)%2); cv2.imwrite('jj.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,12,2)]))
