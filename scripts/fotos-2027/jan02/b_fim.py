from lib import *
import glob
from geral import Z
L=glob.glob(OUT+'/tiles/**/*.webp',recursive=True);ruim=[];igual=0
for p in L:
    a=cv2.imread(p);b=cv2.imread(p.replace(OUT,SRC))
    if b is None or a is None or a.shape!=b.shape: ruim.append(p)
print('tiles',len(L),'pontos',len(glob.glob(OUT+'/tiles/node*')),'ruins',ruim)
# emenda: diferença extra nas bordas entre faces vizinhas (0-1-2-3)
for d in sorted(glob.glob(OUT+'/tiles/node*')):
    n=int(d.split('node')[-1]);F=[face(OUT,n,c,2) for c in range(4)];G=[face(SRC,n,c,2) for c in range(4)]
    e=max(np.abs(F[c][:,-2].astype(float)-F[(c+1)%4][:,1]).mean()-np.abs(G[c][:,-2].astype(float)-G[(c+1)%4][:,1]).mean() for c in range(4))
    if e>1.2: print('emenda?',n,round(e,2))
def par(n,V):
    r=[]
    for R in(SRC,OUT):
        F=[face(R,n,c,2) for c in range(6)];r+=[rot(vista(F,*v,600,400),f'{n} {v} '+('ANTES' if R==SRC else 'DEPOIS')) for v in V]
    k=len(V);return sum([[r[i],r[i+k]] for i in range(k)],[])
S={'1_vidros':[(501,[(48,2,95),(-60,4,40)]),(502,[(45,2,80)]),(504,[(-85,8,62)]),(505,[(-60,6,66)]),(507,[(-52,8,66),(62,3,44)]),(509,[(-60,6,60)]),(521,[(-45,6,60),(60,3,40)]),(523,[(-42,6,56),(55,2,40)]),(528,[(55,2,36)]),(529,[(62,2,36)])],
'2_tvs':[(n,[(20,8,50)]) for n in(59,66,67,68,69,70,71,72,73,74,81,82,83,85,86,87,88,94,95,97,99,511)]+[(76,[(37,5,30)]),(93,[(103,15,80),(165,8,75),(-130,8,70)])],
'3_esmeralda':[(65,[(45,5,50)]),(67,[(0,0,95)]),(71,[(-20,0,60)]),(19,[(45,5,80)]),(20,[(45,5,80)])],
'4_cadeiras':[(521,[(15,-10,50)]),(523,[(30,-8,60)]),(528,[(10,-15,50)]),(507,[(10,-10,50)])],
'5_pessoas_caixas':[(508,[(-76,4,14)]),(531,[(-80,-1,14)]),(532,[(70,0,16)]),(528,[(46,-4,14)]),(514,[(-172,0,20)]),(516,[(-168,0,16)]),(519,[(-164,0,16)]),(510,[(-176,2,16)]),(529,[(69,-1,12)]),(207,[(45,-10,30)])],
'6_esplanada':[(1,[(-79,18,75),(-8,2,16)]),(9,[(-90,45,95),(-6,1,24)]),(3,[(-90,45,95)]),(5,[(-90,45,95)]),(7,[(-90,45,95)]),(11,[(-90,45,95),(-12,1,18)]),(12,[(-90,45,95),(-4,0,20)]),(14,[(-90,45,95),(-4,1,18)])]}
os.makedirs('fixB/provas',exist_ok=True)
for k,v in S.items():
    I=[]
    for n,V in v:I+=par(n,V)
    folha(f'fixB/provas/{k}.jpg',I,4)
    print(k,flush=True)
