import json,cv2,os,numpy as np,re
from kv import v
s=open('pv2/tour/index.html').read();i=s.index('var NOS=')+8;N=json.JSONDecoder().raw_decode(s[i:])[0]
for n,d in N.items():
    if int(n)<501:continue
    cv2.imwrite(f'pv2/tour/img/vistas/{n}.webp',cv2.resize(v(int(n),d['t'],-9 if d['s']!='arquibancada' else -5,100,960,640,'novo2/tour'),(480,320),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,74])
T=[]
for n,a in((514,(3,-10,88)),(513,(0,-9,90)),(516,(0,-9,92)),(519,(0,-10,92)),(520,(5,-9,95)),(518,(-4,-9,95))):T.append(v(n,*a,960,630,'novo2/tour'));cv2.putText(T[-1],str(n),(10,40),0,1.3,(0,0,255),3)
cv2.imwrite('cap.jpg',np.vstack([np.hstack(T[i:i+2]) for i in(0,2,4)]))
for f,n,a in(('tribuna',514,(3,-10,88)),('geral',516,(0,-9,92))):cv2.imwrite(f'pv2/tour/img/{f}.jpg',v(n,*a,960,630,'novo2/tour'),[cv2.IMWRITE_JPEG_QUALITY,84])
