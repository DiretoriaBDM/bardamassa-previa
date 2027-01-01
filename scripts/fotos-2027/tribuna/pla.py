import cv2,numpy as np,glob
P='pv2/tour/img/planta/'
def junta(t,a='t'):
    o={}
    for f in glob.glob(f'{P}{t}-{a}-?-?.webp'):x,y=map(int,f[:-5].split('-')[-2:]);o[x,y]=cv2.imread(f,-1)
    print(t,a,{k:v.shape for k,v in o.items()} if t=='claro' else len(o));h,w=next(iter(o.values())).shape[:2];h=max(i.shape[0] for i in o.values());w=max(i.shape[1] for i in o.values());n=max(k[0] for k in o)+1;M=np.zeros((n*h,n*w,4),np.uint8)
    for (x,y),i in o.items():
        if i.shape[2]==3:i=np.dstack([i,np.full(i.shape[:2],255,np.uint8)])
        M[y*h:y*h+i.shape[0],x*w:x*w+i.shape[1]]=i
    return M,h,w
if __name__=='__main__':
    for t in('claro','escuro'):
        M,h,w=junta(t);cv2.imwrite(f'pl_{t}.png',M);c=M[1480:2200,2480:3520,:3];cv2.imwrite(f'pz_{t}.jpg',cv2.resize(c,None,fx=1.5,fy=1.5))
