from lib import *
I=[]
for n in(501,69,68,59,93,509,511):
    F=[face(OUT,n,c,2) for c in range(6)];G=[face(SRC,n,c,2) for c in range(6)];r=[]
    for c in range(4):
        d=lambda Q,a,b:np.abs(Q[c][:,-1-a].astype(float)-Q[(c+1)%4][:,b]).mean()
        r.append((round(d(G,0,0),1),round(d(F,0,0),1),round(float(np.abs(F[c][:,-1].astype(float)-F[c][:,-3]).mean()),1)))
    print(n,r);k=int(np.argmax([b-a for a,b,_ in r]));p=[-45,-135,135,45][k]
    I+=[rot(vista(G,p,0,50,640,560),f'{n} {p} antes'),rot(vista(F,p,0,50,640,560),'depois')]
folha('fixB/w/em.jpg',I,4)
