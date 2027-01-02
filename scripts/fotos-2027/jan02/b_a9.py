from lib import *
I=[]
for n,a in [(76,(37,4,12)),(74,(40,8,30))]: I.append(rot(grade(No(n,"fixB/tour").v(*a,960,640)),f'      {n} {a}'))
folha('fixB/w/mais.jpg',I,2)
