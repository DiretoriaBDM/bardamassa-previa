from lib import *
I=[]
for n in (501,502,504,505,507,509,521,523,528,529):
    F=[face(OUT,n,c,2) for c in range(6)]
    for p in(-65,60,130,-130): I.append(rot(vista(F,p,4,66,640,400),f'{n} {p}'))
folha('fixB/w/volta.jpg',I,4)
