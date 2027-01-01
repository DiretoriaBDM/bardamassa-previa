import cv2,numpy as np
def mapa(lon,lat,fov,W,H,EW,EH):
    f=.5*W/np.tan(np.radians(fov)/2); u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5); t,p=np.radians(lat),np.radians(lon); y,z=-v*np.cos(t)+f*np.sin(t),v*np.sin(t)+f*np.cos(t); x,z2=u*np.cos(p)+z*np.sin(p),-u*np.sin(p)+z*np.cos(p)
    lo=np.arctan2(x,z2);la=np.arctan2(y,np.hypot(x,z2)); return ((lo/np.pi+1)/2*EW-.5).astype(np.float32),((.5-la/np.pi)*EH-.5).astype(np.float32)
def vista(e,lon,lat,fov,W,H): a,b=mapa(lon,lat,fov,W,H,e.shape[1],e.shape[0]); return cv2.remap(e,a,b,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
V={'401':(145,-2,70),'402':(130,-2,75),'403':(95,0,40),'404':(112,0,40),'405':(85,0,30),'413':(140,2,50),'1IB':(38,8,50),'2IB':(25,5,60),'3IB':(100,5,50),'6IB':(18,0,50),'5IB':(115,0,40),'406':(130,0,40)}
if __name__=='__main__':
    T=[]
    for n,(a,b,f) in V.items():
        i=vista(cv2.imread(f'g/{n}.jpg'),a,b,f,800,640);cv2.imwrite(f'v_{n}.png',i);cv2.putText(i,n,(8,40),0,1.2,(0,255,255),3);T.append(i)
    cv2.imwrite('vv.jpg',np.vstack([np.hstack(T[i:i+3]) for i in range(0,12,3)]))
