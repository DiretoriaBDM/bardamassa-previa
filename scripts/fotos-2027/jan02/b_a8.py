from vidro import *
im=VO.vo(528,46,-4,8,960,660);N=face(SRC,528,3,2)
F=[face(SRC,528,c,2) for c in range(6)]
cv2.imwrite('fixB/w/p528.jpg',np.hstack([grade(im,80),grade(vista(F,46,-4,8,960,660),80)]))
m=cv2.imread(SRC+'/telao/m528.webp',0);print(m.shape);cv2.imwrite('fixB/w/m528.png',m)
