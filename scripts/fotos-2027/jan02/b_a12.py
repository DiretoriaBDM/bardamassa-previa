from lib import *
I=[]
for n,L in {501:[(-60,4,36)],502:[(-62,4,40)],504:[(62,4,42)],505:[(56,2,42),(-60,6,50)],529:[(-45,5,40)],509:[(58,3,44)]}.items():
    F=[face(OUT,n,c,2) for c in range(6)];G=[face(SRC,n,c,2) for c in range(6)]
    for a in L: I+=[rot(vista(G,*a,900,600),f'{n} {a} antes'),rot(vista(F,*a,900,600),'depois')]
folha('fixB/w/zv.jpg',I,4)
