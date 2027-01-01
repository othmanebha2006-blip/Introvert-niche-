import numpy as np
from scipy.signal import welch,firwin2,fftconvolve
def spec(x,SR=48000):
    f,p=welch(x,SR,nperseg=4096);q=10*np.log10(p+1e-14);c=np.geomspace(90,15000,26);return c,np.array([q[(f>=k/1.25)&(f<=k*1.25)].mean() for k in c])
def match(x,ref,amt=.75,cap=7,SR=48000): # same tone colour as ref
    c,p=spec(x);_,r=spec(ref);d=r-p;d=np.clip((d-np.median(d))*amt,-cap,cap);d=np.convolve(np.pad(d,1,'edge'),[.25,.5,.25],'valid');t=firwin2(1025,np.r_[0,c,SR/2],10**(np.r_[d[0],d,d[-1]]/20),fs=SR);return fftconvolve(x,t,'same')
