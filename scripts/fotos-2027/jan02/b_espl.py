from lib import *
import telao_ext as te
T={1:((-8,2,16),[(200,384),(484,388),(484,458),(200,460)],(202,60,211,180)),9:((-6,1,24),[(195,312),(698,315),(698,416),(195,417)],(196,60,222,105)),11:((-12,1,18),[(490,326),(962,328),(962,425),(490,426)],(492,150,520,230)),12:((-4,0,20),[(520,281),(930,285),(929,357),(520,358)],(521,15,540,60)),14:((-4,1,18),[(437,325),(790,321),(790,398),(437,399)],(440,20,450,160))}
def roda(n):
    N=No(n);S=N.S
    for c in range(6):
        if c==5: continue
        x,y,z=N.d(c);el=y/np.sqrt(x*x+y*y+z*z);f=N.F[c].astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];Y=.2*B+.5*G+.3*R
        k=np.clip((R-B)/(R+1)/.03-.4,0,1)*np.clip((Y-150)/20,0,1)*np.clip((el-(.27 if n==5 else .235))/.03,0,1)*(R>=G*.99)*(G>=B*.99)
        if k.max()<.1: continue
        u,v,_=ot.projeta(x,y,z,*te.VISTA[n],1600,1400);q=(np.float32(te.CANTOS[n])*te.K);m=np.zeros((1400,1600),np.uint8);cv2.fillPoly(m,[np.int32(q)],255);m=cv2.dilate(m,np.ones((15,15)));k=k*(cv2.remap(m,u.astype(np.float32),v.astype(np.float32),1,borderValue=0)<128)
        k=cv2.dilate(k.astype(np.float32),np.ones((3,3)));k=cv2.GaussianBlur(k,(0,0),1)*np.clip((Y-120)/25,0,1);k=k[...,None]
        # ceu: cinza claro, com a luz alisada na passagem
        N.F[c]=np.clip(f*(1-k)+k*np.minimum(Y,236)[...,None]*np.float32([.985,1,.998]),0,255).astype(np.uint8)
    if n in T:
        V,P,a=T[n];V2=(*V,1920,1280);im=N.v(*V2).astype(np.float32);mar=np.median(im[a[1]*2:a[3]*2,a[0]*2:a[2]*2].reshape(-1,3),0);m=np.zeros(im.shape[:2],np.float32);cv2.fillPoly(m,[np.int32(np.float32(P)*2)],1)
        Y=im@np.float32([.11,.59,.3]);g=np.median(Y[(m>0)&(Y>68)]);gate=np.clip((cv2.GaussianBlur(Y,(0,0),1)-g*.72)/(g*.16),0,1);s=np.clip((Y-g*1.06)/(215-g),0,1)[...,None];o=(mar*np.clip(Y/g,.8,1.06)[...,None])*(1-s)+np.float32([196,210,232])*s
        print(n,mar,g);N.cola(V2,np.clip(o,0,255).astype(np.uint8),cv2.GaussianBlur(m,(0,0),1)*gate)
    t=N.salva();I=[]
    for o in(1,0): I.append(np.hstack([N.v(*q,660,440,o) for q in [(-79,18,75),(-90,45,95),(T[n][0] if n in T else (90,30,95))]]))
    cv2.imwrite(f'fixB/w/e{n}.jpg',np.vstack(I),[1,92]);print(n,t,flush=True)
if __name__=='__main__':
    for n in [int(a) for a in sys.argv[1].split(',')]: roda(n)
