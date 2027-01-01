import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/jan/pv/scripts')
import telao,otimizar_tour as ot
from telao import G,c0,c1,RA,D,EX,EZ
def Rm(y,p,r):
    y,p,r=np.radians([y,p,r]); Y=np.array([[np.cos(y),0,np.sin(y)],[0,1,0],[-np.sin(y),0,np.cos(y)]]); P=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]]); Q=np.array([[np.cos(r),-np.sin(r),0],[np.sin(r),np.cos(r),0],[0,0,1]]); return Y@P@Q
def mundo(u,v,x=(709.5,1691.5)):
    u=x[0]+(u-707)*(x[1]-x[0])/989.; h=(u/200-4.2)/RA; return np.array([c0,0,c1])+RA*(np.sin(h)[...,None]*EX+np.cos(h)[...,None]*EZ)+(2.585-v/200)[...,None]*D
def rect(eq,R,C,us,vs,x=(709.5,1691.5)):
    u,v=np.meshgrid(us,vs); d=(mundo(u,v,x)-C)@R.T; H,W=eq.shape[:2]; lo=np.arctan2(d[...,0],d[...,2]); la=np.arcsin(d[...,1]/np.linalg.norm(d,axis=-1))
    return cv2.remap(eq,((lo/np.pi+1)/2*W-.5).astype(np.float32),((.5-la/np.pi)*H-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def eq_tiles(n,W=4096,S=2470):
    o_=cv2.imread; import functools
    def face(raiz,n,c,S,l=2):
        o=np.zeros((S,S,3),np.uint8)
        for a in range(3):
            for b in range(3):
                t=cv2.imread(f'/home/claude/jan/pv/tour/tiles/node{n}/cf_{c}/l_2/c_{a}/tile_{b}.webp');X0,Y0=1022*a-1,1022*b-1;p,q=max(0,-X0),max(0,-Y0);w=min(t.shape[1]-p,S-max(X0,0));h=min(t.shape[0]-q,S-max(Y0,0));o[max(Y0,0):max(Y0,0)+h,max(X0,0):max(X0,0)+w]=t[q:q+h,p:p+w]
        return o
    f=ot.face; ot.face=face; e=ot.equi('',n,S,W); ot.face=f; return e
if __name__=='__main__':
    o=[]
    for n in(205,207,201):
        g=G['nos'][str(n)]; o.append(rect(eq_tiles(n),np.array(g['R']),np.array(g['C']),np.arange(0,1756,2),np.arange(0,860,2),g['x']))
    cv2.imwrite('t.jpg',np.vstack(o)); cv2.imwrite('ref.png',o[0]); cv2.imwrite('ref207.png',o[1])
    # foto nova no mesmo lugar: 24TC=201, 25TC=207
    for a,n in(('24TC',201),('25TC',207)):
        e=cv2.resize(cv2.imread(f'g/{a}.jpg'),(4096,2048),interpolation=3); g=G['nos'][str(n)]; cv2.imwrite(f't_{a}.jpg',rect(np.roll(e,2048,1),np.array(g['R']),np.array(g['C']),np.arange(0,1756,2),np.arange(0,860,2),g['x']))
