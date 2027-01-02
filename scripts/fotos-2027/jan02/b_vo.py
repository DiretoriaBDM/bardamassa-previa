import sys,os;os.chdir('/home/claude/jan');sys.path[:0]=['/home/claude/jan','/home/claude/jan/ag2']
import cv2,numpy as np,json
SEL='044,045,047,060,061,077,076,078,048,050,051,058,057,055,053,054,063,065,067,069,075,073,072,070,082,085,086,088,091'.split(',')
NF={501+i:f for i,f in enumerate(SEL)}
J=json.load(open('pose1.json'))[1];Y=json.load(open('bufy.json'))
FOT='159 160 161 163 164 165 166 167 168 169 170'.split()
NF.update({531+i:f for i,f in enumerate(FOT)})
yaw=lambda f:J[f][0] if f in J else Y[f]
_c={}
def eq(n):
    if n not in _c:
        _c.clear();f=NF[n];e=cv2.imread(f'g/{f}.jpg');_c[n]=np.roll(e,int(round(-yaw(f)/360*e.shape[1])),1)
    return _c[n]
def vo(n,pan,tilt,fov,W,H):
    e=eq(n);f=.5*W/np.tan(np.radians(fov)/2);u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5);x,y,z=u,-v,np.full_like(u,f);t,p=np.radians(tilt),np.radians(pan)
    y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t);x,z=x*np.cos(p)-z*np.sin(p),x*np.sin(p)+z*np.cos(p);lo=np.arctan2(x,z);la=np.arctan2(y,np.hypot(x,z));h,w=e.shape[:2]
    return cv2.remap(e,((lo/np.pi+1)/2*w-.5).astype(np.float32),((.5-la/np.pi)*h-.5).astype(np.float32),1,borderMode=cv2.BORDER_WRAP)
