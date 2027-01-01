import sys,os,json,cv2,numpy as np
sys.path.insert(0,'pv/scripts')
import tom,otimizar_tour as ot,telao
from geo import Rm,rect
import arquibancada as aq
import importlib
# recupera as funções originais que o módulo troca
tom_ap=aq._tom; tel_ap=aq._tel
from faz import face,grava_tudo,OUT
REG={}
for f in('reg.log','reg2.log'):
    if os.path.exists(f):
        for l in open(f):
            p=l.split(' ',2); q=json.loads(p[2][:p[2].index(']')+1]); REG[p[0]]=q
REG['31TC']=[-3.3922,0.0191,-0.7267,0.7579,-0.1478,1.5592]
def prepara(n,foto):
    y,p,r,cx,cy,cz=REG[foto]; R=Rm(0,p,r); # a foto gira para o telão ficar na frente
    telao.G['nos'][str(n)]={'R':[[round(float(a),7) for a in l] for l in R],'C':[cx,cy,cz],'x':[709.5,1691.5]}
    # máscara: o telão inteiro, menos o que passa na frente da beirada de baixo
    e=np.roll(cv2.resize(cv2.imread(f'g/{foto}.jpg'),(7760,3880)),3880,1); e=np.roll(e,int(round(-y/360*7760)),1)
    us,vs=np.arange(0,1756,.5),np.arange(0,851,.5); im=rect(e,R,np.array([cx,cy,cz]),us,vs); m=np.zeros(im.shape[:2],np.uint8); m[116:1500,524:2984]=255
    f=cv2.GaussianBlur(im,(0,0),2).astype(np.float32); B,G,Rr=f[...,0],f[...,1],f[...,2]; mad=((Rr>G*1.18)&(G>B*1.15)&(Rr>70)).astype(np.uint8); mad=cv2.morphologyEx(mad,cv2.MORPH_CLOSE,np.ones((9,9))); mad[:1380]=0
    k,lb=cv2.connectedComponents(mad); tocam=set(np.unique(lb[1506:1524]))-{0}; oc=np.isin(lb,list(tocam)).astype(np.uint8); oc=cv2.dilate(oc,np.ones((7,7))); m[oc>0]=0
    A='pv/scripts/telao/'; cv2.imwrite(f'{A}m{n}.png',m); cv2.imwrite(f'{A}f{n}.png',np.zeros((851,1756),np.uint8)); os.makedirs('novo/tour/telao',exist_ok=True); cv2.imwrite(f'novo/tour/telao/m{n}.webp',cv2.GaussianBlur(m,(0,0),1.6),[cv2.IMWRITE_WEBP_QUALITY,80])
    return e
def faz(n,foto):
    e=prepara(n,foto); P=tom.plano(cv2.resize(e,(1024,512),interpolation=3))
    def f6(c):
        im,x,y,z=face(e,c); im=aq.limpa(n,tom_ap(im,x,y,z,P),x,y,z); im=aq.colunas(n,im,x,y,z); r=tel_ap(n,im,x,y,z); return im if r is None else r
    grava_tudo(n,f6)
if __name__=='__main__':
    for a in sys.argv[1:]: n,f=a.split(':'); faz(int(n),f); print(a,flush=True)
