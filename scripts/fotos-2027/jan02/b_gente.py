from lib import *
# rosto: vista (pan,tilt,fov) 640x440, [(cx,cy,rx,ry,escurece)]
RO={508:[((-76,4,14),[(283,235,46,82,.5)])],531:[((-80,-1,14),[(468,262,34,46,.55)])],514:[((-172,0,20),[(603,243,24,24,.9)])],516:[((-168,0,16),[(316,145,28,30,.85),(106,243,24,30,.85)])],519:[((-164,0,16),[(90,218,38,48,.9)] and [(370,212,32,42,.9)])],510:[((-176,2,16),[(220,252,20,26,1),(462,290,28,30,1)])],529:[((69,-1,12),[(242,232,24,32,.95)])]}
def borra(N,V,L,k=2):
    V=(*V,640*k,440*k);im=N.v(*V).astype(np.float32);M=np.zeros(im.shape[:2],np.float32);R=im.copy()
    for cx,cy,rx,ry,e in L:
        m=np.zeros_like(M);cv2.ellipse(m,(int(cx*k),int(cy*k)),(int(rx*k*.82),int(ry*k*.82)),0,0,360,1,-1);m=cv2.GaussianBlur(m,(0,0),rx*k*.16);b=cv2.GaussianBlur(im,(0,0),rx*k*.33)*e;R=R*(1-m[...,None])+b*m[...,None];M=np.maximum(M,m)
    N.cola(V,R.astype(np.uint8),np.clip(M*6,0,1))
def clona(im,dst,des,al=None,k=2,bl=3):
    "copia o pedaço (x0,y0,x1,y1) deslocado de des=(dx,dy)"
    x0,y0,x1,y1=[int(a*k) for a in dst];dx,dy=int(des[0]*k),int(des[1]*k);o=im.copy();s=im[y0+dy:y1+dy,x0+dx:x1+dx].copy();m=np.zeros(im.shape[:2],np.float32)
    if al: cv2.fillPoly(m,[np.int32(np.float32(al)*k)],1)
    else: m[y0:y1,x0:x1]=1
    m=cv2.GaussianBlur(m,(0,0),bl);t=im.astype(np.float32);t2=t.copy();t2[y0:y1,x0:x1]=s;lim=np.zeros_like(m);lim[y0:y1,x0:x1]=1;m=(m*lim)[...,None];return np.clip(t*(1-m)+t2*m,0,255).astype(np.uint8)
def ed532(N):
    V=(70,0,16,1280,880);im=N.v(*V);a=im
    a2=clona(a,(500,290,640,336),(0,-50))  # fonte sem os copos
    a2=clona(a2,(494,150,516,290),(28,0))
    o=clona(a2,(325,60,466,336),(173,0),[(325,128),(340,75),(365,60),(420,66),(455,100),(466,150),(464,215),(462,336),(325,336)])
    gx=np.clip((400-np.arange(1280)/2)/70,0,1)[None,:,None]*.13+1;gy=(np.arange(880)/2>138)[:,None,None];o=np.clip(o*np.where(gy,gx,1),0,255).astype(np.uint8)
    M=np.zeros(im.shape[:2],np.float32);cv2.fillPoly(M,[np.int32(np.float32([(322,125),(338,70),(365,57),(422,62),(456,98),(462,150),(458,215),(459,337),(322,337)])*2)],1);M=cv2.GaussianBlur(M,(0,0),2.5);N.cola(V,o,M)
def ed93(N):
    V=(160,-12,24,1280,880);im=N.v(*V).astype(np.float32);H,W=im.shape[:2];yy,xx=np.mgrid[0:H,0:W]/2.
    cor=lambda x0,y0,x1,y1:np.median(im[int(y0*2):int(y1*2),int(x0*2):int(x1*2)].reshape(-1,3),0)
    banco=cor(332,60,352,90);mesa=cor(110,118,160,128);b=136-.155*(xx-165)*0-.06*(xx-165)-22  # quina do fundo da mesa
    t=np.clip((yy-b)/3+.5,0,1)[...,None];g=1+.25*np.clip((yy-50)/60,-.5,1)[...,None]*0;o=banco*.86*(1-t)+mesa*.78*t;rng=np.random.default_rng(1);o=o+cv2.GaussianBlur(rng.normal(0,3,(H,W)).astype(np.float32),(0,0),1)[...,None]
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.float32([(160,112),(166,84),(184,76),(200,74),(202,64),(224,44),(324,48),(328,78),(318,120),(300,128),(180,130),(163,126)])*2)],1);N.cola(V,np.clip(o,0,255).astype(np.uint8),cv2.GaussianBlur(m,(0,0),2))
def ed207(N):
    V=(45,-10,30,1280,880);im=N.v(*V);o=clona(im,(222,34,317,212),(192,0));o=clona(o,(0,34,172,182),(458,0));M=np.zeros(im.shape[:2],np.float32);M[int(36*2):int(212*2),222*2:317*2]=1;M[36*2:182*2,0:172*2]=1;N.cola(V,o,cv2.GaussianBlur(M,(0,0),2))
if __name__=='__main__':
    I=[]
    for n,V,f in [(532,(70,0,16),ed532),(93,(160,-12,24),ed93)]:
        N=No(n);f(N);I+=[rot(N.v(*V,640,440,o),str(n)) for o in(1,0)]
    for n in(519,510):
        N=No(n)
        for V,L in RO[n]: borra(N,V,L);I.append(rot(N.v(*V,640,440),str(n)))
    folha('fixB/w/gen.jpg',I,2)
