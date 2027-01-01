import numpy as np,cv2,json,sys
from geo import *
from scipy.optimize import least_squares
ref=cv2.imread('ref.png'); rg=cv2.cvtColor(ref,6).astype(np.float32)
col=np.zeros(rg.shape,np.uint8); col[18:360,30:130]=1; col[18:360,748:846]=1
us,vs=np.arange(0,1756,2),np.arange(0,860,2)
def ncc(a,b,m): a=a[m]-a[m].mean();b=b[m]-b[m].mean(); return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6))
def grosso(e,x0,z0,y0):
    g=cv2.GaussianBlur(cv2.cvtColor(cv2.resize(e,(2048,1024),interpolation=3),6).astype(np.float32),(0,0),2.); best=None
    def sc(p,s,ks):
        r=rect(g,Rm(p[0],0,0),np.array([p[1],p[2],p[3]]),us[::s],vs[::s]); t=cv2.GaussianBlur(rg,(0,0),ks)[::s,::s]; return ncc(cv2.GaussianBlur(r,(0,0),max(.1,ks/s*.7)),t,col[::s,::s]>0)
    C=[(sc((y,x,yy,z),4,9),y,x,yy,z) for y in np.arange(-10,11,2.5) for x in x0+np.arange(-.6,.61,.2) for z in z0+np.arange(-.6,.61,.2) for yy in y0]
    C.sort(reverse=True); 
    from scipy.optimize import minimize
    B=[]
    for c in C[:6]:
        q=np.array(c[1:])
        for ks in(7,3):
            r=minimize(lambda p:-sc(p,2,ks),q,method='Nelder-Mead',options=dict(initial_simplex=q+np.vstack([np.zeros(4),np.diag([1.2,.08,.03,.08])]),maxiter=140,xatol=1e-4,fatol=1e-5)); q=r.x
        B.append((-r.fun,*q))
    return max(B)
def fino(e,p):
    "SIFT entre a referência e a foto retificada; ajusta seis parâmetros"
    s=cv2.SIFT_create(6000,contrastThreshold=.01); clahe=cv2.createCLAHE(3.,(8,8)); k1,d1=s.detectAndCompute(clahe.apply(rg.astype(np.uint8)),col); P=np.array([p[0],0,0,p[1],p[2],p[3]])
    for it in range(4):
        r=rect(e,Rm(*P[:3]),P[3:],us,vs); k2,d2=s.detectAndCompute(clahe.apply(cv2.cvtColor(r,6)),col); M=cv2.BFMatcher().knnMatch(d1,d2,k=8); A=[];lim=[22,10,6,5][it]
        for m in M:
            for q in m:
                a,b=np.array(k1[q.queryIdx].pt),np.array(k2[q.trainIdx].pt)
                if np.hypot(*(a-b))<lim and q.distance<m[0].distance*1.25: A.append((*a*2,*b*2));break
        A=np.array(A); X=mundo(A[:,0],A[:,1]); d=(mundo(A[:,2],A[:,3])-P[3:])@Rm(*P[:3]).T; d/=np.linalg.norm(d,axis=1)[:,None]
        def f(p): q=(X-p[3:])@Rm(*p[:3]).T; q/=np.linalg.norm(q,axis=1)[:,None]; return ((q-d)*1235).ravel()
        o=least_squares(f,P,loss='soft_l1',f_scale=1.,x_scale=[1,1,1,.02,.02,.02]); P=o.x; e_=np.linalg.norm(f(P).reshape(-1,3),axis=1)
    return P,len(A),float(np.median(e_))
L={}
for i,n in enumerate(range(31,36)): L[f'{n}TC']=(.6+.5*i,1.64,(-.16,))
for i,n in enumerate(range(13,18)): L[f'{n}TC']=(0,2.6,(-.25,-.34))
for n in range(18,24): L[f'{n}TC']=(-1.2,2.6,(-.25,-.34))
for n in range(1,12): L[f'{n}TC']=(0,3.8,(-.34,))
if __name__=='__main__':
    def um(n):
        x,z,y=L[n]; e=np.roll(cv2.resize(cv2.imread(f'g/{n}.jpg'),(4096,2048),interpolation=3),2048,1)
        if z>2: # procura larga no eixo x
            c=max(grosso(e,a,b,y) for a in {'19TC':(-1.2,),'22TC':(-2.4,),'4TC':(-2.4,-1.2),'3TC':(-2.4,-1.2),'9TC':(1.2,2.4),'11TC':(1.2,2.4)}.get(n,(0,)) for b in ((2.5,) if z<3 else (3.6,4.4)))
        else: c=grosso(e,x,z,y)
        try: P,k,er=fino(e,c[1:])
        except Exception as ex: P,k,er=np.array([c[1],0,0,*c[2:]]),0,9
        cv2.imwrite(f'r_{n}.jpg',rect(e,Rm(*P[:3]),P[3:],us,vs)); return n,round(c[0],3),[round(float(q),4) for q in P],k,round(er,2)
    N=sys.argv[1].split(',') if len(sys.argv)>1 else list(L); R={}
    for n in N:
        r=um(n); print(*r,flush=True); R[n]=r
    json.dump(R,open('reg_'+N[0]+'.json','w'))
