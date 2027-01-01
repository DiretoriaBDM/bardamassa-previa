"""4ª mesa redonda da Geral: a primeira à direita de quem entra pela Esplanada (Gustavo, 01/01/2027). Peças tiradas da planta original (op/, commit ba4bde16)."""
import cv2,numpy as np,sys,glob,pla,red
from scipy.ndimage import gaussian_filter as G
k=red.k;OX,OY=2911,3312;PP=pla.P
src=open(red.__file__).read();i=src.index("    def peca(");j=src.index("    junY=");PECAS=src[i:j]
def monta(t):
    pla.P='op/tour/img/planta/';M,h,w=pla.junta(t);pla.P=PP
    for x in range(1,5):
        for d in(-1,0):c=x*w+d;b=M[:,c,3]<M[:,c-2,3];M[b,c]=M[b,c-2]
    for y in range(1,5):
        for d in(-1,0):l=y*h+d;b=M[l,:,3]<M[l-2,:,3];M[l,b]=M[l-2,b]
    F=M[...,:3].astype(np.float32);X,Y=np.meshgrid(np.arange(M.shape[1]),np.arange(M.shape[0]));cx,cy=red.CEN[0]
    g=dict(vars(red));g.update(F=F,X=X,Y=Y,cx=cx,cy=cy,t=t)
    import textwrap;exec(textwrap.dedent(PECAS),g);return g
def faz(t,grava):
    g=monta(t);sw=g['SW'][1];sw[:12,sw.shape[1]//2:]=0;M,h,w=pla.junta(t)
    for x in range(1,5):
        for d in(-1,0):c=x*w+d;b=M[:,c,3]<M[:,c-2,3];M[b,c]=M[b,c-2]
    for y in range(1,5):
        for d in(-1,0):l=y*h+d;b=M[l,:,3]<M[l-2,:,3];M[l,b]=M[l-2,b]
    F=M[...,:3].astype(np.float32);R0=190;a=(slice(OY-R0,OY+R0),slice(OX-R0,OX+R0));Z=F[a];O=Z.copy();Y,X=np.mgrid[OY-R0:OY+R0,OX-R0:OX+R0].astype(float);cxx=(X-2640)*1.3;cyy=(Y-3090)*1.3
    lum=Z.mean(2);er=(cxx>238)&(cxx<530)&(cyy>190)&(cyy<442)&~((cxx>368)&(cxx<470)&(cyy<219))&~((cxx<262)&(cyy>385));er&=~((cxx>405)&(cyy>430))
    ref=np.median(lum[er==0][lum[er==0]>np.percentile(lum,50)]);B,R=Z[...,0],Z[...,2];lar=(R-B)/(R+1)>.55
    salao=(cxx>72)&(cxx<612)&(cyy>75)&(cyy<480)&~((cxx<262)&(cyy>318))&~((cyy>428+(cxx-250)*.24)&(cxx>200))&~((cxx>362)&(cxx<560)&(cyy<232))
    er|=cv2.dilate((lar&(R>75)&(cxx>300)&(cxx<420)&(cyy>185)&(cyy<262)).astype(np.uint8),np.ones((5,5))).astype(bool)
    pil=np.zeros(er.shape,np.uint8);cv2.fillPoly(pil,[np.int32([((x/1.3+2640)-(OX-R0),(y/1.3+3090)-(OY-R0)) for x,y in((197,391),(259,404),(250,536),(182,531))])],1);pil=G(pil.astype(np.float32),.6)[...,None]
    jm=np.zeros(er.shape,bool);J=np.ones(er.shape);f=1 if t=='claro' else 3
    for q,L in((Y,[3142.3+74.95*n for n in range(-1,6)]),(X,[2778.5+86.4*n for n in range(0,5)])):
        for v in L:jm|=np.abs(q-v)<3.5;J*=1-.085*f*np.exp(-((q-v)/1.3)**2)
    K=salao&~er&~jm&~lar;nu=np.zeros(Z.shape);de=np.zeros(er.shape)+1e-9
    for s,p in((4,300),(18,1),(50,.02),(120,.0005)):nu+=np.dstack([G((O[...,c]*K).astype(float),s) for c in range(3)])*p;de+=G(K.astype(float),s)*p
    L=nu/de[...,None];L=np.dstack([G(L[...,c],8) for c in range(3)]);m=(G(er.astype(np.float32),1.5)*er)[...,None];Z[:]=Z*(1-m)+L*J[...,None]*m
    rx=(X-OX)/k;ry=(Y-OY)/k;sh=np.clip(1-((rx-8)/92)**2-((ry-30)/88)**2,0,1)**.5
    for u,v in[(0,-84),(84,-42),(84,66),(0,109),(-84,66),(-84,-42)]:sh=np.maximum(sh,.8*np.clip(1-((rx-u-8)/34)**2-((ry-v-26)/24)**2,0,1)**.5)
    Z*=1-(G(sh.astype(np.float32),7)*(.24 if t=='claro' else .35)*salao)[...,None]
    def cola(pc,dx,dy,esp=0):
        s,mm=pc;s=s[:,::-1] if esp else s;mm=mm[:,::-1] if esp else mm;H,W=s.shape[:2];x=int(round(R0+dx*k-W/2));y=int(round(R0+dy*k));q=Z[y:y+H,x:x+W];q[:]=q*(1-mm)+s*mm
    cola(g['PN'],0,-114);cola(g['NW'],-85,-76);cola(g['NW'],85,-76,1);me,am=g['mesa'],g['am'];H,W=me.shape[:2];q=Z[int(R0-64*k):int(R0-64*k)+H,int(R0-76*k):int(R0-76*k)+W];q[:]=q*(1-am)+me*am
    cola(g['SW'],-85,24);cola(g['SW'],85,24,1);cola(g['PS'],0,76)
    Z[:]=Z*(1-pil)+O*pil
    M[...,:3]=np.clip(F,0,255).astype(np.uint8)
    if grava:
        for f_ in glob.glob(f'{PP}{t}-t-?-?.webp'):
            xx,yy=map(int,f_[:-5].split('-')[-2:])
            if yy in(3,4) and xx in(3,):
                i=cv2.imread(f_,-1);a_,b=i.shape[:2];n=M[yy*h:yy*h+a_,xx*w:xx*w+b]
                if np.abs(n[...,:3].astype(int)-i[...,:3]).max()>3:cv2.imwrite(f_,n if i.shape[2]==4 else n[...,:3],[cv2.IMWRITE_WEBP_QUALITY,90]);print('gravou',f_)
        f_=f'{PP}{t}-t.webp';i=cv2.imread(f_,-1);a_,b=i.shape[:2];q=cv2.resize(M,(b,a_),interpolation=3);s=(slice(int((OY-R0)/4140*a_),int((OY+R0)/4140*a_)),slice(int((OX-R0)/4255*b),int((OX+R0)/4255*b)));i[s][...,:3]=q[s][...,:3];cv2.imwrite(f_,i,[cv2.IMWRITE_WEBP_QUALITY,91])
    return M[3090:3560,2640:3240,:3]
if __name__=='__main__':cv2.imwrite('rn4.jpg',cv2.resize(np.hstack([faz(t,len(sys.argv)>1) for t in('claro','escuro')]),None,fx=1.3,fy=1.3))
