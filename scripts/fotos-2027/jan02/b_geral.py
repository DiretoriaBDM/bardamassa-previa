from lib import *
Z=json.load(open('fixB/w/z.json'));Z={k:[tuple(a),[tuple(p) for p in q]] for k,(a,q) in Z.items()}
def aj(k,**m):
    for i,p in m.items(): Z[k][1][int(i[1])]=p
aj('66_0',q0=(158,128),q1=(500,160),q2=(494,418),q3=(146,415));aj('70_0',q0=(273,158),q1=(446,265),q2=(454,388),q3=(245,333));aj('70_1',q1=(361,127));aj('71_1',q2=(352,486));aj('87_1',q1=(402,112));aj('95_0',q0=(276,128),q3=(253,407));aj('94_0',q3=(172,441))
Z['93_0']=[(75,22,70,960,640),[(315,64),(823,128),(823,412),(293,390)]];Z['93_1']=[(113,18,60,960,640),[(119,137),(625,-36),(682,355),(153,427)]];Z['93_2']=[(146,10,45,960,640),[(339,155),(597,-29),(657,326),(384,395)]];Z['93_3']=[(146,10,45,960,640),[(158,248),(303,178),(350,398),(195,433)]];Z['93_4']=[(173,5,30,960,640),[(703,165),(808,90),(867,348),(756,368)]]
Z['93_5']=[(-142,6,16,960,640),[(452,297),(763,373),(745,607),(433,598)]];Z['93_6']=[(-112,10,40,960,640),[(137,323),(362,338),(348,456),(129,449)]];Z['93_7']=[(-112,10,40,960,640),[(478,343),(664,353),(645,461),(469,458)]]
Z['76_0']=[(37,4,12,960,640),[(530,168),(953,190),(940,552),(520,548)]]
FR={'76_0':[[(300,-50),(711,-50),(711,700),(300,700)]],'93_5':[[(480,-40),(560,352),(775,378),(790,-40)]]}
BR={}
def telmask(n,x,y,z):
    "quanto do pixel é o nosso telão (0..1)"
    if str(n) not in telao.G['nos']: return np.zeros(x.shape,np.float32)
    u,v=telao.ret_xy(n,x,y,z);m=cv2.imread(f'{SRC}/telao/m{n}.webp',0)
    if m is None: return np.zeros(x.shape,np.float32)
    e=m.shape[1]/1756;return cv2.remap(m,(u*e-.5).astype(np.float32),(v*e-.5).astype(np.float32),1,borderValue=0).astype(np.float32)/255
def sem_cor(im,azul=False,rosa=True,verde=True,pl=1):
    f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3;Y=.2*B+.4*G+.4*R;o=f;s=lambda k:cv2.GaussianBlur(k.astype(np.float32),(0,0),1.2)[...,None]
    
    if verde:
        ex=(G-np.maximum(R,B))/M;planta=((B<.5*G)&(R>.42*G)&(R<.86*G)).astype(np.float32)*pl;k=np.clip((ex-.012)/.05,0,1)*(1-planta)*(M>14)
        R2=np.maximum(R,1);fraco=np.stack([np.clip(B,.72*R2,.90*R2),.955*R2,R2],-1);yf=fraco@np.float32([.2,.4,.4]);fraco*=(np.clip(.93*Y/(yf+1),.8,1.5))[...,None]
        forte=(Y*.62)[...,None]*np.float32([.93,.99,1.05]);a=np.clip(((G-R)/(G+1)-.12)/.25,0,1)[...,None];k=s(k);o=o*(1-k)+k*(fraco*(1-a)+forte*a)
    if rosa:
        B,G,R=o[...,0],o[...,1],o[...,2];M=o.max(2)+1e-3;ex=(np.minimum(R,B)-G)/M;k=s(np.clip((ex-.015)/.05,0,1)*(M>18));Y=.2*B+.4*G+.4*R;o=o*(1-k)+k*(Y*.95)[...,None]*np.float32([.90,.99,1.06])
    if azul:
        B,G,R=o[...,0],o[...,1],o[...,2];M=o.max(2)+1e-3;ex=(B-np.maximum(R,G))/M;k=s(np.clip((ex-.02)/.05,0,1)*(M>14));Y=.25*B+.4*G+.35*R;o=o*(1-k)+k*(Y*.97)[...,None]*np.float32([.97,1.,1.02])
    return np.clip(o,0,255).astype(np.uint8)
AZUL={93,66,94,99,86,74,83,70,71,69,68,72}
LISTA=[59,65,66,67,68,69,70,71,72,73,74,76,78,81,82,83,85,86,87,88,93,94,95,97,99]
def roda(n):
    N=No(n)
    for c in range(6):
        if c==5 and n==93: continue
        x,y,z=N.d(c);r=np.sqrt(x*x+y*y+z*z);t=telmask(n,x,y,z) if c in(0,1,3,4) else np.zeros_like(x)
        t=cv2.erode((t>.25).astype(np.uint8),np.ones((3,3))).astype(np.float32);t=cv2.GaussianBlur(t,(0,0),.7)
        w=(1-t) if n==93 else (1-t)*np.clip((z/r+.55)/.25,0,1)
        if w.max()<=0: continue
        q=sem_cor(N.F[c],n in AZUL,pl=n==93);N.F[c]=np.clip(N.F[c]*(1-w[...,None])+q*w[...,None],0,255).astype(np.uint8)
    for k,(V,q) in Z.items():
        if int(k.split('_')[0])==n: N.tela(tuple(V),q,FR.get(k,()),BR.get(k,.9))
    return N
if __name__=='__main__':
    L=[int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else LISTA
    from a2 import V as VV
    def g(n):
        N=roda(n);t=N.salva();
        for o in(1,0):cv2.imwrite(f'fixB/w/g{n}_{"ad"[1-o]}.jpg',np.hstack([N.v(*a,660,440,o) for a in [(20,6,55),(-20,0,60),(0,0,95)]]),[1,92])
        return n,t
    from multiprocessing import Pool
    with Pool(2) as P:
        for r in P.imap(g,L): print(*r,flush=True)
