from lib import *
import vo as VO
def plano5(n):
    e=VO.eq(n);return tom.plano(cv2.resize(e,(1024,512),interpolation=3))
def dirv(V):
    pan,t,fov,W,H=V;f=.5*W/np.tan(np.radians(fov)/2);u,v=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)-H/2+.5);x,y,z=u,-v,np.full_like(u,f);t,p=np.radians(t),np.radians(pan)
    y,z=y*np.cos(t)+z*np.sin(t),-y*np.sin(t)+z*np.cos(t);x,z=x*np.cos(p)-z*np.sin(p),x*np.sin(p)+z*np.cos(p);return [a.astype(np.float32) for a in(x,y,z)]
FORTE=[False]
def limpa_vidro(im,V,dh=.8,T=None,D=None,K=None):
    "tira o reflexo do telão do vidro: usa o canal vermelho (onde o azul/verde do LED quase não entra) e desconta a névoa do painel"
    f=im.astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];M=f.max(2)+1e-3;ppd=V[3]/V[2]
    frio=np.clip((np.maximum(B,G)-R*1.04)/M/.12,0,1);quente=np.clip((R-B*1.15)/M/.15,0,1)
    L0=None
    # letreiro verde da emissora: caixa esmeralda + letras brancas dentro dela
    em=((G>B*1.12)&(G>R*1.35)&(G>70)).astype(np.uint8);k=max(3,int(ppd*.7))|1;em=cv2.morphologyEx(em,cv2.MORPH_OPEN,np.ones((3,3)));cx=cv2.morphologyEx(em,cv2.MORPH_CLOSE,np.ones((k,k)));cx=cv2.dilate(cx,np.ones((5,5)))
    L=.85*R+.15*np.minimum(R,G)
    if cx.any(): ab=cv2.morphologyEx(L,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(3,int(ppd*.45))|1,)*2));ab=cv2.GaussianBlur(ab,(0,0),1.5);a=cv2.GaussianBlur(cx.astype(np.float32),(0,0),1.5);L=L*(1-a)+ab*a
    if D is not None:
        for k_,lim in((max(3,int(ppd*.28))|1,2),(max(3,int(ppd*.8))|1,0)):
            fe=cv2.morphologyEx(L,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k_,k_)));m_=D if lim else (D>0)*0+(K if K is not None else 0);L=L*(1-m_)+cv2.GaussianBlur(fe,(0,0),1)*m_
    fr=cv2.GaussianBlur(frio,(0,0),ppd*.12)
    # névoa: envelope inferior local, só onde há reflexo frio
    r=max(3,int(ppd*.9))|1;H=cv2.erode(cv2.GaussianBlur(L,(0,0),1),np.ones((r,r)));H=cv2.ximgproc.guidedFilter((L/255).astype(np.float32),H.astype(np.float32),r,2e-3);H=np.clip(np.minimum(H,L),0,None)
    J=np.clip(L-H*dh*fr,0,255);g=1+.5*fr*np.clip(H/120,0,1);J=J*g+4*fr
    u8=lambda a:np.clip(a,0,255).astype(np.uint8)
    if D is not None:
        k=max(3,int(ppd*.33))|1;q=cv2.medianBlur(u8(J),k);q=cv2.GaussianBlur(q,(0,0),1).astype(np.float32);J=J*(1-D)+D*((cv2.GaussianBlur(q,(0,0),ppd*.8)*.5+3) if FORTE[0] else q*.30+J*.28);quente=quente*(1-D);fr=np.maximum(fr,D)
    if T is not None:
        k=max(5,int(ppd*.9))|1;q=cv2.medianBlur(u8(J),k).astype(np.float32);o_=cv2.morphologyEx(u8(J),cv2.MORPH_OPEN,np.ones((1,max(3,int(ppd*.6))|1))).astype(np.float32);q=cv2.GaussianBlur(np.minimum(q,cv2.GaussianBlur(o_,(0,0),2)+6),(0,0),1.2);J=J*(1-T)+q*T;quente=quente*(1-T);fr=np.maximum(fr,T)
    # cor natural só onde a cena é quente
    rosa=np.clip((np.minimum(R,B)-G*1.03)/M/.06,0,1)*np.clip((R-G*1.5)/M/-.1+1,0,1);w=np.maximum(fr*(1-quente),cv2.GaussianBlur(rosa,(0,0),1));o=f*(1-w[...,None])+J[...,None]*np.float32([.97,1,1.01])*w[...,None]
    return np.clip(o,0,255).astype(np.uint8)
def mascara(polys,W,H,S=3,bl=1.5):
    m=np.zeros((H*S,W*S),np.uint8)
    for p in polys: cv2.fillPoly(m,[np.int32(np.float32(p)*S)],255)
    return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=3),(0,0),bl).astype(np.float32)/255

r4=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
# vista (pan,tilt,fov em 990x674): vidros, letreiros (T), desenho/imagem da transmissão refletida (D)
GV={501:[((48,2,95),[[(247,0),(850,0),(893,250),(893,470),(800,480),(690,540),(620,530),(590,525),(490,590),(480,690),(247,690)]],[[(666,290),(778,272),(780,310),(666,326)]],[])],
502:[((45,2,80),[[(40,-9),(690,-9),(775,110),(775,500),(580,560),(560,500),(400,490),(200,500),(200,690),(20,690),(20,100)]],[[(614,285),(735,280),(735,314),(614,324)],r4(455,408,640,458)],[r4(412,185,520,330)])],
504:[((-85,8,62),[[(-9,60),(415,45),(415,265),(-9,270)],[(-9,308),(515,308),(515,500),(300,560),(-9,575)]],[r4(140,390,280,428)],[])],
505:[((-60,6,66),[[(288,60),(420,-9),(700,-9),(700,170),(288,250)],[(283,290),(450,260),(850,230),(850,460),(690,540),(520,550),(283,562)]],[r4(480,352,600,388),[(340,490),(530,470),(530,505),(340,522)]],[r4(352,272,418,500),r4(283,280,348,420)])],
507:[((-52,8,66),[[(125,-9),(570,-9),(420,110),(125,230)],[(100,285),(430,185),(560,135),(740,75),(860,120),(880,560),(640,640),(430,640),(100,625)]],[r4(490,372,634,412)],[r4(262,335,420,430),[(108,520),(420,470),(420,540),(108,585)],r4(392,300,424,500)]),((62,3,44),[[(-9,105),(575,150),(575,540),(-9,500)]],[],[r4(430,312,566,390),r4(296,430,450,462),r4(315,225,560,320)])],
509:[((-60,6,60),[[(368,150),(692,65),(692,262),(368,292)],[(368,320),(790,290),(790,460),(480,530),(368,525)]],[r4(495,370,620,410),r4(420,465,460,520)],[]),((58,3,44),[[(-9,-9),(999,-9),(999,620),(560,560),(420,530),(340,600),(340,690),(-9,690)]],[r4(800,522,875,565)],[r4(630,215,752,380),r4(560,105,750,190)])],
521:[((-45,6,60),[[(188,-9),(535,-9),(430,110),(188,215)],[(168,268),(420,178),(660,95),(690,90),(980,60),(980,560),(670,560),(330,602),(168,595)]],[r4(570,350,686,396),[(415,510),(595,500),(595,545),(415,560)]],[[(172,265),(520,150),(522,560),(172,590)],r4(188,150,300,215),r4(530,190,640,240)]),((60,3,40),[[(40,105),(672,155),(672,575),(560,560),(100,475),(40,560)]],[r4(595,500,672,540)],[[(345,160),(668,160),(668,475),(345,475)]])],
523:[((-42,6,56),[[(128,50),(390,90),(320,145),(128,225)],[(125,290),(400,185),(660,185),(660,545),(400,545),(125,565)]],[],[r4(355,310,402,460),[(128,290),(400,190),(400,340),(128,370)]]),((55,2,40),[[(232,115),(765,150),(765,485),(232,465)]],[],[r4(345,150,750,300)])],
528:[((-45,5,50),[[(590,235),(999,225),(999,530),(590,530)]],[r4(612,350,745,385)],[]),((55,2,36),[[(55,145),(622,180),(622,500),(55,492)]],[],[r4(255,205,610,330),r4(390,300,612,460)])],
529:[((62,2,36),[[(-9,135),(505,165),(505,522),(230,522),(-9,480)]],[],[r4(310,160,500,345)])]}
GV[501].append(((-60,4,36),[[(612,275),(999,262),(999,520),(612,520)]],[r4(675,322,825,402)],[]))
GV[502].append(((-62,4,40),[[(492,268),(999,258),(999,520),(740,552),(492,552)]],[r4(570,325,670,386),r4(490,515,745,552)],[]))
GV[505].append(((56,2,42),[[(-9,0),(600,50),(608,545),(440,520),(-9,455)]],[r4(450,485,625,535),r4(455,160,505,220)],[]))
KL={(507,-52):[r4(266,338,408,425)],(507,62):[r4(520,312,566,388)]}
ESC=1.55
def novo(n,g,P):
    FORTE[0]=n in(505,509);(p,t,f),Gp,Tp,Dp=g;k=ESC if f>50 else 1.25;W,H=int(990*k),int(674*k);V=(p,t,f,W,H);e=lambda L:[[(a*k,b*k) for a,b in q] for q in L]
    im=VO.vo(n,*V);M=mascara(e(Gp),W,H,1,2.5);T=mascara(e(Tp),W,H,1,2) if Tp else None;D=mascara(e(Dp),W,H,1,5) if Dp else None
    K=mascara(e(KL[(n,p)]),W,H,1,2) if (n,p) in KL else None;x,y,z=dirv(V);vd=tom.aplica(limpa_vidro(im,V,.8,T,D,K),x,y,z,P);return V,vd,M
if __name__=='__main__':
    I=[]
    for n in [int(a) for a in sys.argv[1].split(',')]:
        P=plano5(n);N=No(n)
        for g in GV[n]:
            V,vd,M=novo(n,g,P);h=N.v(*V);r=(h*(1-M[...,None])+vd*M[...,None]).astype(np.uint8);I+=[rot(cv2.resize(i,(990,674),interpolation=3),'      '+s) for i,s in((h,f'{n} hoje'),(r,'novo'))]
    folha('fixB/w/vid.jpg',I,2)
