import cv2,sys,numpy as np
o=[]
for f in sys.argv[2:]:
    f=int(f);a=cv2.imread(f'../an/f/{f+1:04d}.jpg');b=cv2.resize(cv2.imread(f'o/t{f:04d}.png'),(576,1024),interpolation=cv2.INTER_CUBIC);cv2.putText(a,str(f),(8,1000),0,1,(0,255,0),2);o+=[a,b]
cv2.imwrite(sys.argv[1],np.hstack(o),[1,88])
