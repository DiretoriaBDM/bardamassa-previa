import cv2,numpy as np,subprocess,sys
import kv; from kv import v
import otimizar_tour as ot
sys.path.insert(0,'pv2/scripts')
import telao,importlib.util
sp=importlib.util.spec_from_file_location('t2','pv2/scripts/telao.py');T2=importlib.util.module_from_spec(sp);sp.loader.exec_module(T2)
M={}
def face(raiz,n,c,S,l=2,f0=kv.face):
    if c not in M:M[c]=f0(raiz,n,c,S,l)
    return M[c]
ot.face=face;T2.A='pv/scripts/telao/'
import trib;ot.face=face;n=513;T2.G['nos']['513']=trib.geo('057')
c=cv2.VideoCapture('pv2/caminhada/jogo.mp4');J=[]
while 1:
    ok,a=c.read()
    if not ok:break
    J.append(a)
print(len(J),J[0].shape);B=T2.T.copy();ST=391.;px=lambda u:int(round((u-60)/200*ST))
x0,x1=px(262),px(1491);h=B.shape[0];N=200;W,H=960,640;out=[]
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 20 -i - -an -c:v libx264 -preset slow -crf 31 -pix_fmt yuv420p -movflags +faststart -vf scale=800:534 pv2/img/giro.mp4 -an -c:v libx264 -preset slow -crf 32 -pix_fmt yuv420p -movflags +faststart -vf scale=560:374 pv2/img/giro-m.mp4',shell=True,stdin=subprocess.PIPE)
for i in range(N):
    t=B.copy();j=J[min(len(J)-1,int(i/N*len(J)))];t[:,x0:x1]=cv2.resize(j,(x1-x0,h),interpolation=3);P=[t]
    for _ in range(3):P.append(cv2.resize(P[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    T2.PIR[:]=P;pan=-14+30*np.sin(2*np.pi*i/N+.35);ti=-9;fov=84
    im=ot.vista('novo2/tour',n,pan,ti,fov,W,H,2044)
    f=.5*W/np.tan(np.radians(fov)/2);u,w=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5);x,y,z=u,-w,np.full_like(u,f);a,b=np.radians(ti),np.radians(pan);y,z=y*np.cos(a)+z*np.sin(a),-y*np.sin(a)+z*np.cos(a);x,z=x*np.cos(b)-z*np.sin(b),x*np.sin(b)+z*np.cos(b)
    r=T2.aplica(n,im,x,y,z);im=im if r is None else r;p.stdin.write(im.tobytes())
    if i==0:cv2.imwrite('pv2/img/giro-960.webp',im,[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite('pv2/img/giro-560.webp',cv2.resize(im,(560,374),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,78])
    if i%50==25:out.append(im)
p.stdin.close();p.wait()
cv2.imwrite('gg.jpg',np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]))
