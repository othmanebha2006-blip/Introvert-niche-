import sys,numpy as np,soundfile as sf,scipy.signal as ss,subprocess
from sfx import *
V=sys.argv[1]; HIT=1.95; STOP=1.62; N=10*SR
h,_=sf.read(f"v/{V}_hook.wav"); s,_=sf.read(f"v/{V}_story.wav")
def cln(v,p=0):
    v=ss.sosfilt(ss.butter(2,80,'hp',fs=SR,output='sos'),v); e=np.sqrt(ss.fftconvolve(v**2,np.hanning(1440)/np.hanning(1440).sum(),'same').clip(1e-12)); l=20*np.log10(e/e.max()); v=v*10**(np.minimum(0,-(l+15)*.55)/20)
    return np.clip(v*10**(-18/20)/np.sqrt((v[np.abs(v)>.01]**2).mean()),-.85,.85)
h=cln(h)*.95; s=cln(s); v=h+s; tr=np.zeros((N,2)); add=lambda x,t,g=0:place(tr,np.asarray(x),t,g)
fade=lambda x,a=.02,b=.02:(np.asarray(x).T*np.minimum(1,np.minimum(np.arange(len(x))/(a*SR)+1e-9,(len(x)-1-np.arange(len(x)))/(b*SR)))).T
add(globe_spin(STOP),0.02); add(riser(.95,'A'),STOP+.0-.75,-2)
if V=='B': [add(tick_pop,.75,-10) for tick_pop in [title_pop('country')]]
if V=='C': add(whoosh(.3,True),STOP+.05,-3)
else: add(whoosh(.2,False),HIT-.2,-7)
if V!='C': tr[int((HIT-.06)*SR):int(HIT*SR)]=0
add(stab_impact('A',2.6),HIT,-1 if V!='C' else -4)
c={'A':[4.42,5.5,7.02,8.45],'B':[3.75,5.72,7.05,8.2],'C':[4.2,6.15,7.0,8.02]}[V]
def bed(a,b,g,**k):
    x=drone_bed(b-a,'A',**k); i=int(a*SR); x=fade(duck(x,s[i:i+len(x)]),.4,.03); add(x,a,g)
if V=='A': bed(3.6,8.45,-3,lift_db=5,end_swell=.5,seed=5); [add(footsteps(1,.3,'wood',False),7.1+i*.33,-9) for i in range(4)]
if V=='B': bed(3.3,8.2,-3,lift_db=5,end_swell=.5,seed=9); add(knock('door',3),5.8,-9); add(heartbeat(1.7,70),8.25,-6)
if V=='C':
    add(water_ambience(5.8,'sea'),4.2,-12); bed(3.5,7.0,-4,lift_db=5,end_swell=.5,seed=12); add(whoosh(.4,True),7.2,-6); x=fade(np.asarray(comic_bed(2.0)),.02,.4); i=int(8.02*SR); add(x[:N-i],8.02,-6); add(chime(),8.05,-10)
tr*=np.minimum(1,(N-1-np.arange(N))/(.25*SR))[:,None]
m=tr+v[:,None]
for _ in range(4):
    sf.write(f"{V}_m.wav",m,SR);o=subprocess.run(f"ffmpeg -hide_banner -i {V}_m.wav -af ebur128=peak=true -f null -",shell=True,capture_output=True,text=True).stderr
    L=float(o.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]);pk=o.split("Peak:")[-1].strip()[:11];m=limit(m*10**((-15.5-L)/20),-1.5)
sf.write(f"{V}.wav",m,SR); z=np.abs(s)>.01; r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); i=int(4*SR); print(V,L,pk,"voice over bed dB",round(r(s[i:][z[i:]])-r(tr[i:][z[i:]]),1), "hook voice over sfx",round(r(h[np.abs(h)>.01])-r(tr[np.abs(h)>.01]),1))
