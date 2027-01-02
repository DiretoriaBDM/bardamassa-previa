from lib import *
I=[]
for n,L in {19:[(42,5,70),(-60,-5,70),(85,0,70),(0,0,95)],20:[(45,5,60),(85,0,60),(-60,0,70),(0,0,95)]}.items():
    N=No(n);I+=[rot(N.v(*a,640,440),f'{n} {a}') for a in L]
folha('fixB/w/n19.jpg',I,2)
