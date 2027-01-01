"""Mesas redondas da planta: todas iguais, com 6 lugares (Gustavo, 01/01/2027)."""
import cv2,numpy as np,sys,glob
from pla import junta,P
from scipy.ndimage import gaussian_filter as G
k=1/1.1
CEN=[(2780+211*k,1830+209*k),(2870+194*k,2720+211*k),(3400+294*k,1420+190*k)]
MK={}
def faz(t,grava):
    M,h,w=junta(t)
    for x in range(1,5):
        for d in(-1,0):c=x*w+d;b=M[:,c,3]<M[:,c-2,3];M[b,c]=M[b,c-2]
    for y in range(1,5):
        for d in(-1,0):l=y*h+d;b=M[l,:,3]<M[l-2,:,3];M[l,b]=M[l-2,b]
    F=M[...,:3].astype(np.float32);X,Y=np.meshgrid(np.arange(M.shape[1]),np.arange(M.shape[0]));cx,cy=CEN[0]
    def peca(q,x0,y0,x1,y1):
        ax,ay=CEN[q];a=(slice(int(ay+y0*k),int(ay+y1*k)),slice(int(ax+x0*k),int(ax+x1*k)));s=F[a].copy();B,R=s[...,0],s[...,2];yy=(Y[a]-ay)/k;xx=(X[a]-ax)/k
        bo=np.concatenate([s[-4:].reshape(-1,3),s[:,:2].reshape(-1,3),s[:,-2:].reshape(-1,3)]);l=bo.mean(1);ref=bo[l>np.percentile(l,55)].mean(0)
        c=((R-B)/(R+1)>(ref[2]-ref[0])/(ref[2]+1)+.17)&(R>ref[2]*.38);c[(xx/74)**2+((yy-4)/66)**2<1]=0
        n,l,st,_=cv2.connectedComponentsWithStats(c.astype(np.uint8),connectivity=8);c=np.isin(l,[i for i in range(1,n) if st[i,4]>60]).astype(np.uint8)
        H,W=c.shape;g=cv2.copyMakeBorder(c,9,9,9,9,cv2.BORDER_CONSTANT);g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(11,11)))[9:-9,9:-9];cs,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);g=cv2.drawContours(np.zeros_like(g),cs,-1,1,-1)
        es=(s.mean(2)<ref.mean()*.5)&(g==0)&(yy>(np.nonzero(g.any(1))[0].max()+a[0].start-ay)/k-26);es[(xx/78)**2+((yy-4)/72)**2<1]=0
        n,l,st,_=cv2.connectedComponentsWithStats(g,connectivity=8);g=(l==1+np.argmax(st[1:,4])).astype(np.uint8);xs=np.nonzero(g.any(0))[0];es[:,:xs[0]]=0;es[:,xs[-1]+1:]=0
        m=np.maximum(G(g.astype(np.float32),.6)*(cv2.dilate(g,np.ones((3,3)))),G(es.astype(np.float32),.5)*1.2).clip(0,1);i=(q,x0,y0);MK.setdefault(i,m);return s,MK[i][...,None]
    PN=peca(0,-48,-114,13,-40);NW=peca(2,-127,-62,-62,12);SW=peca(2,-127,16,-62,104);PS=peca(2,-72,68,-10,148)
    mesa=F[int(cy-64*k):int(cy+72*k),int(cx-76*k):int(cx+76*k)].copy();yy,xx=np.mgrid[:mesa.shape[0],:mesa.shape[1]];yy=yy/k-64;xx=xx/k-76;am=np.clip((1-((xx/73.2)**2+((yy)/62.5)**2))*16,0,1);ped=((np.abs(xx)<27)&(yy>50)).astype(np.float32)*np.clip((.6-mesa.mean(2)/mesa[-3:,:20].mean())/.2,0,1);am=np.maximum(am,ped)[...,None]
    junY=[1870+75.15*i for i in range(-8,16)];junX=[2778.3+86.45*i for i in range(-1,14)]
    for i,(ox,oy) in enumerate(CEN):
        R0=180;a=(slice(int(oy-R0),int(oy+R0)),slice(int(ox-R0),int(ox+R0)));Z=F[a];O=Z.copy();rx=(X[a]-ox)/k;ry=(Y[a]-oy)/k
        er=(rx/146)**2+((ry-16)/146)**2<1
        lum=Z.mean(2);ref=np.median(lum[(~er)&(lum>np.percentile(lum,45))]);esc=lum<ref*.55;lar=(Z[...,2]-Z[...,0])/(Z[...,2]+1)>.5
        if i==0:er&=~(((ry<-98)&(np.abs(rx)>32))|(ry<-112))
        if i==0:er|=cv2.dilate((lar&(np.abs(rx)<80)&(ry>-120)&(ry<-85)).astype(np.uint8),np.ones((5,5))).astype(bool)
        if i==1:er&=~((ry<-112)&(rx>30));er&=~((ry<-76)&(rx<22)&cv2.dilate(((lum<ref*.8)&~cv2.dilate(lar.astype(np.uint8),np.ones((9,9))).astype(bool)).astype(np.uint8),np.ones((3,3))).astype(bool));er&=~(ry<-113)
        if i==2:er|=((rx/158)**2+((ry-22)/158)**2<1)&(rx<148)&(ry>20);er&=~((rx<-72)&(ry>108));er&=~((rx<-119)&(ry>0))
        chao=(~er)&(lum>ref*(.6 if t=='claro' else .42))&(lum>cv2.medianBlur(lum.astype(np.float32).clip(0,255).astype(np.uint8),9)*.93)&(~cv2.dilate(lar.astype(np.uint8),np.ones((5,5))).astype(bool));jm=np.zeros(er.shape,bool);J=np.ones(er.shape)
        for y in junY:
            d=np.abs(Y[a]-y);jm|=d<3.5
        for x in junX:
            d=np.abs(X[a]-x);jm|=d<3.5
        K=chao&~jm;nu=np.zeros(Z.shape);de=np.zeros(er.shape)+1e-9
        for s,p in((4,300),(18,1),(50,.02),(120,.0005)):nu+=np.dstack([G((O[...,c]*K).astype(float),s) for c in range(3)])*p;de+=G(K.astype(float),s)*p
        L=nu/de[...,None];L=np.dstack([G(L[...,c],8) for c in range(3)])
        for y in junY:J*=1-.085*np.exp(-((Y[a]-y)/1.3)**2)*(1 if t=='claro' else 3)
        for x in junX:J*=1-.085*np.exp(-((X[a]-x)/1.3)**2)*(1 if t=='claro' else 3)
        m=np.maximum(G(er.astype(np.float32),1.5)*er,0)[...,None];Z[:]=Z*(1-m)+(L*J[...,None])*m
        # sombra
        sh=np.clip(1-((rx-8)/92)**2-((ry-30)/88)**2,0,1)**.5;ang=[(0,-84),(84,-42),(84,66),(0,109),(-84,66),(-84,-42)]
        for u,v in ang:sh=np.maximum(sh,.8*np.clip(1-((rx-u-8)/34)**2-((ry-v-26)/24)**2,0,1)**.5)
        Z*=1-(G(sh.astype(np.float32),7)*(.24 if t=='claro' else .35)*(er|(np.hypot(rx,ry)<135)))[...,None]*np.clip(er+0.,0,1)[...,None]
        def cola(pc,dx,dy,esp=0):
            s,mm=pc;s=s[:,::-1] if esp else s;mm=mm[:,::-1] if esp else mm;H,W=s.shape[:2];x=int(round(R0+dx*k-W/2));y=int(round(R0+dy*k));q=Z[y:y+H,x:x+W];q[:]=q*(1-mm)+s*mm
        cola(PN,0,-114);cola(NW,-85,-76);cola(NW,85,-76,1)
        H,W=mesa.shape[:2];q=Z[int(R0-64*k):int(R0-64*k)+H,int(R0-76*k):int(R0-76*k)+W];q[:]=q*(1-am)+mesa*am
        cola(SW,-85,24);cola(SW,85,24,1);cola(PS,0,76)
    M[...,:3]=np.clip(F,0,255).astype(np.uint8)
    if grava:
        for f in glob.glob(f'{P}{t}-t-?-?.webp'):
            xx,yy=map(int,f[:-5].split('-')[-2:])
            if yy in(1,2,3) and xx in(3,4):
                i=cv2.imread(f,-1);a,b=i.shape[:2];n=M[yy*h:yy*h+a,xx*w:xx*w+b]
                if np.abs(n[...,:3].astype(int)-i[...,:3]).max()>3:cv2.imwrite(f,n if i.shape[2]==4 else n[...,:3],[cv2.IMWRITE_WEBP_QUALITY,90]);print(f)
        f=f'{P}{t}-t.webp';i=cv2.imread(f,-1);a,b=i.shape[:2];q=cv2.resize(M,(b,a),interpolation=3)
        for ox,oy in CEN:s=(slice(int((oy-175)/4140*a),int((oy+175)/4140*a)),slice(int((ox-175)/4255*b),int((ox+175)/4255*b)));i[s][...,:3]=q[s][...,:3]
        cv2.imwrite(f,i,[cv2.IMWRITE_WEBP_QUALITY,91])
    return np.hstack([M[int(y-190):int(y+190),int(x-230):int(x+230),:3] for x,y in CEN])
if __name__=='__main__':cv2.imwrite('rn.jpg',cv2.resize(np.vstack([faz(t,len(sys.argv)>1) for t in('claro','escuro')]),None,fx=1.2,fy=1.2))
