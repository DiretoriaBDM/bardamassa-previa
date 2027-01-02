from vidro import *
I=[]
for n in GV:
    for p,t,f in GV[n]: I.append(rot(grade(VO.vo(n,p,t,f,990,674)),f'      {n} {(p,t,f)}'))
for k in range(0,len(I),6): folha(f'fixB/w/gv{k//6}.jpg',I[k:k+6],2)
print(len(I))
