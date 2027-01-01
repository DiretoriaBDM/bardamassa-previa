import sys,os,cv2,numpy as np,shutil
sys.path.insert(0,'pv/scripts')
import tom,otimizar_tour as ot
from trat import luz
from janela import todas
# ponto: (foto, longitude do norte na foto)
P={301:('1IB',90),302:('2IB',92),303:('6IB',90),304:('7IB',103),305:('3IB',180),306:('5IB',-88),307:('8IB',-17),308:('12IB',-90),309:('13IB',0),310:('14IB',180),
400:('300',180),401:('401',179),402:('402',183.5),403:('403',179.7),404:('404',185),405:('405',175.5),406:('406',-87.5),407:('407',-91.5),408:('408',-94.5),409:('409',177.5),410:('410',179.4),411:('411',182.4),412:('412',89),413:('413',178.7),414:('414',-3.5)}
OUT='novo/tour'
def face(e,c,S=2044):
    g=(np.arange(S,dtype=np.float32)+.5)/S*2-1;a,b=np.meshgrid(g,g);x,y,z=ot.direcao(c,a,b);H,W=e.shape[:2];lo=np.arctan2(x,z);la=np.arctan2(y,np.hypot(x,z))
    return cv2.remap(e,((lo/np.pi+1)/2*W-.5).astype(np.float32),((.5-la/np.pi)*H-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP),x,y,z
def grava_tudo(n,f6):
    "f6(c)-> face 2044 pronta"
    d=f'{OUT}/tiles/node{n}';shutil.rmtree(d,ignore_errors=True);mini=[]
    for c in range(6):
        im=f6(c);ot.grava(OUT,n,c,2,im);m1=cv2.resize(im,(1022,)*2,interpolation=3);ot.grava(OUT,n,c,1,cv2.addWeighted(m1,1.18,cv2.GaussianBlur(m1,(0,0),.8),-.18,0));m0=cv2.resize(im,(511,)*2,interpolation=3);ot.grava(OUT,n,c,0,m0);mini.append(m0)
    t=cv2.imread('pv/tour/tiles/node201/cf_6/l_0/c_0/tile_0.webp');h,w=t.shape[:2];v=h>w;s=min(h,w);f=[cv2.resize(i,(s,s),interpolation=3) for i in mini];t=(np.vstack if v else np.hstack)(f)[:h,:w];os.makedirs(d+'/cf_6/l_0/c_0',exist_ok=True);cv2.imwrite(d+'/cf_6/l_0/c_0/tile_0.webp',t,[cv2.IMWRITE_WEBP_QUALITY,70])
def faz(n):
    f,g=P[n];e=cv2.imread(f'g/{f}.jpg');e=todas(e,f);e=np.roll(e,int(round(-g/360*e.shape[1])),1)
    pl=tom.plano(cv2.resize(e,(1024,512),interpolation=3));F=.95 if n==400 else .6
    def f6(c):
        im,x,y,z=face(e,c);im=luz(im,x,y,z,pl,F,.4);return cv2.addWeighted(im,1.25,cv2.GaussianBlur(im,(0,0),1.1),-.25,0)
    grava_tudo(n,f6)
if __name__=='__main__':
    cv2.setNumThreads(1)
    for n in ([int(a) for a in sys.argv[1].split(',')] if len(sys.argv)>1 else P): faz(n);print(n,flush=True)
