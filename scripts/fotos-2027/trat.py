import sys,os,cv2,numpy as np
sys.path.insert(0,'pv/scripts')
import tom,otimizar_tour as ot
def norte(e,g): return np.roll(e,int(round(-g/360*e.shape[1])),1)
def dirs(w):
    h=w//2; lo,la=np.meshgrid((np.arange(w)+.5)/w*2*np.pi-np.pi,np.pi/2-(np.arange(h)+.5)/h*np.pi); return [a.astype(np.float32) for a in(np.sin(lo)*np.cos(la),np.sin(la),np.cos(lo)*np.cos(la))]
def luz(im,x,y,z,P,f=.5,az=.35):
    "f: quanto da luz nova entra; az: quanto do azul sai (neons do Arcade continuam coloridos)"
    n=tom.aplica(im,x,y,z,P,.3).astype(np.float32); o=im.astype(np.float32); W=np.float32([.0722,.7152,.2126]); yo=(o@W)[...,None]+1; yn=(n@W)[...,None]+1
    a=o*(yn/yo)**f                # só a luz, na cor original
    Y=(a@W)[...,None]; M=a.max(2)+1e-3; k=(np.clip((a[...,0]-np.maximum(a[...,2],a[...,1]*.9))/M/.25,0,1)*az)[...,None]; a=a+(Y-a)*k
    return np.clip(a,0,255).astype(np.uint8)
if __name__=='__main__':
    w=1100; x,y,z=dirs(w); T=[]
    for n in('402','411','300','1IB','5IB','14IB'):
        e=cv2.resize(cv2.imread(f'mini/{n}.jpg'),(w,w//2),interpolation=3); P=tom.plano(cv2.resize(e,(1024,512),interpolation=3)); T.append(np.hstack([e,luz(e,x,y,z,P,.55,.4)]))
    cv2.imwrite('lz.jpg',np.vstack(T))
