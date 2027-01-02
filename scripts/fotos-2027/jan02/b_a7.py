from lib import *
V={1:(-8,2,16),9:(-6,1,24),11:(-12,1,18),12:(-4,0,20),14:(-4,1,18)};I=[]
for n,a in V.items():
    F=[face(SRC,n,c,2) for c in range(6)];I.append(rot(grade(vista(F,*a,960,640)),f'      {n} {a}'))
    del F
folha('fixB/w/ex.jpg',I,2)
