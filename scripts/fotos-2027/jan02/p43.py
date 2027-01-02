import sys;sys.path.insert(0,'/home/claude/jan/fixB')
import lib;from lib import *
lib.OUT='mix/tour'
N=No(43);V=(-58,8,60,1650,1200);im=N.v(*V).astype(np.float32);r=(.5*1650/np.tan(np.radians(30)))/(.5*1100/np.tan(np.radians(20)))
c=lambda P:np.int32([((x-550)*r+825,(y-400)*r+600) for x,y in P])
B,G,R=im[...,0],im[...,1],im[...,2];Y=.2*B+.55*G+.25*R
k=np.clip((B/(R+1)-.55)/.25,0,1);k=np.maximum(k,np.clip((G/(R+1)-1.15)/.2,0,1));z=np.zeros(k.shape,np.float32);cv2.fillPoly(z,[c([(-430,100),(700,100),(660,290),(566,290),(566,780),(-430,780)])],1.);k=cv2.GaussianBlur(k*cv2.GaussianBlur(z,(0,0),4),(0,0),1.5)
YB=cv2.GaussianBlur(Y,(0,0),22);m=np.zeros(k.shape,np.float32)
for P in([(312,280),(422,288),(422,388),(312,380)],[(462,296),(566,304),(566,388),(462,388)],[(-60,400),(150,400),(150,640),(-60,640)],[(180,640),(420,640),(420,775),(180,775)],[(462,640),(566,640),(566,730),(462,730)]):cv2.fillPoly(m,[c(P)],1.)
m=cv2.GaussianBlur(m,(0,0),5)
L=(Y*(1-m)+YB*m)*.36+5;o=np.stack([L*.45,L*.8,L*1.25],-1)
N.cola(V,np.clip(o,0,255).astype(np.uint8),np.maximum(k,m*.9*np.clip((B/(R+1)-.3)/.2,0,1)));print(N.salva());cv2.imwrite('sg.jpg',np.hstack([N.v(-58,8,40,900,650),N.v(-40,2,95,1000,650)]))
