from vidro import *
# folha de vidros depois, zoom
import sys
I=[]
for n in [int(a) for a in sys.argv[2].split(',')]:
    F=[face(OUT,n,c,2) for c in range(6)]
    for (p,t,f),*_ in GV[n]: I.append(rot(vista(F,p,t,f,990,674),f'{n} {p,t,f}'))
folha(sys.argv[1],I,2)
