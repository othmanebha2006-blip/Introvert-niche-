import json
J=json.load(open('ep2/ep02_v1.json'));S=J['shot'];C=J['cap'];at=lambda n,k=0:C[S[n]+k][0]-.05
J['music']=[[2.45,at('crack')],[at('six'),at('astro')]]
json.dump(J,open('app/ep02.json','w'));print(J['music'],J['len'])
s=open('body2_v1.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r("let ROLL=0;","""let ROLL=0;const BP=.39;const beat=T=>{for(const[a,b]of D.music)if(T>=a-.02&&T<b)return Math.max(0,(T-a)/BP);return -1};
/* head dance: ONLY the head moves (tilt on every beat, chin dips); tied arms, legs and body stay still */
function bop(T,amp=1){const b=beat(T),v=w.v,H0=.86+K.H*.8;v.head.position.set(0,H0,.02);if(b<0||!amp)return{on:0};const i=Math.floor(b),f=b-i,q=ss(0,.42,f)+.10*sin(PI*cl((f-.42)/.4))*(f>.42);const A=i%2?1:-1,s=mix(-A,A,q),hit=Math.exp(-f*5),up=sin(PI*cl(f/.9));v.head.position.set(.045*s*amp,H0+(.018*up-.026*hit)*amp,.02);return{on:amp,s,hit,r:[(.13*hit-.05)*amp,-.12*s*amp,-.27*s*amp]}}""")
r("function tied(T,o={}){const v=w.v,st=o.st||0,tr=(o.tr||0)*.012;","function tied(T,o={}){const D0=bop(T,o.bop||0);if(D0.on){o={...o,sway:0,toes:0,kick:0,tr:0,curl:.75};const e=o.e;if(e){e.m.skew=.03*D0.s;e.brow=(e.brow||0)*.4+.9*D0.hit}}const v=w.v,st=o.st||0,tr=(o.tr||0)*.012;")
r("const br=.008*sin(T*(o.br||2.4))","const br=D0.on?0:.008*sin(T*(o.br||2.4))")
r("const h=o.head||[0,0,0];v.head.rotation.set(h[0]+J(47),h[1]+J(53),h[2]+J(59)+.02*sin(T*2.1))}","const h=o.head||[0,0,0],R0=D0.on?D0.r:[0,0,.02*sin(T*2.1)];v.head.rotation.set(h[0]+J(47)+R0[0],h[1]+J(53)+R0[1],h[2]+J(59)+R0[2])}")
r("w.face(v.f,e);v.head.rotation.set(-.03,mix(.35,.02,eo(c/.4)),.06*sin(T*5));","const D0=bop(T,1);w.face(v.f,e);v.head.rotation.set(-.03+(D0.on?D0.r[0]:0),mix(.35,.02,eo(c/.4))+(D0.on?D0.r[1]:0),D0.on?D0.r[2]:.06*sin(T*5));")
r("tied(T,{st:0,e:ex('shock',{px:.4*sin(T*6)}),kick:1,tr:.5,sway:1,curl:.2,","tied(T,{st:.05,bop:1.15,e:ex('smirk'),")
r("tied(T,{st:.05*spr(c-.42,26,8),","tied(T,{st:.05,bop:1.1,");r("curl:.25+.9*ss(.4,.5,c),e:ex('scared')})","e:ex('smirk')})")
r("cu([mix(-1.05,-.72,z)+s*sin(T*90),mix(3.4,3.5,z),mix(2.7,2.0,z)],[-.44,mix(3.2,3.33,z),-.3],31)","cu([mix(-.75,-.5,z)+s*sin(T*90),3.15,mix(3.4,2.95,z)],[-.24,mix(2.98,3.0,z),.1],31)")
r("toes:1,kick:c<.5?1:.2,toe:1,e:ex('scared')})","bop:1,toe:1,e:ex('smirk')})")
r("tied(T,{st:.05,e:ex('scared',{px:.8,py:-.7}),head:[.1,.35,0],tr:.4});","tied(T,{st:.05,bop:1.3,e:ex('smirk')});")
r("const z=eio(c/d);cu(m3([2.4,1.25,3.7]","const t3=c-(at('turn',3)-at('turn'))-.36;if(t3>=0){cu([.05,2.98,3.7-.32*t3],[0,2.86,0],31);return}const z=eio(c/d);if(1){cu([1.25+s*sin(T*85),2.0+s*cos(T*70),mix(5.9,5.2,z)],[.56,mix(2.0,2.03,z),.2],31);return}cu(m3([2.4,1.25,3.7]")
r("tied(T,{st:.05,curl:.4,sway:1,toes:1,br:1.8,","tied(T,{st:.05,bop:1.15,")
r("head:[-.05,.08*sin(T*1.6),.07*sin(T*1.6)]","head:[-.03,0,0]")
r("tied(T,{st:.95,e:lerpE","tied(T,{st:.95,bop:1.2,e:lerpE")
r("head:[-.06,.12*sin(T*2.4),.08*sin(T*2.4)]","head:[-.04,0,0]")
r("mix(4.5,3.4,z)-c*.12]","mix(4.6,3.6,z)-c*.05]")
open('body2.js','w').write(s);open('over2.js','w').write(open('over2_v1.js').read())
s=open('epmix3.py').read()
r("('boom',9.08,-9),('blast',9.10,-12),('hit',10.25,-9),('blast',10.27,-12),","")
r("pos=J['music'][1][1]","pos=J['music'][0][1]")
r("lv[(t>=7.967)&(t<J['music'][0][1])]=10**(-15.5/20)\n","lv[(t>=7.62)&(t<8.08)]=10**(-17/20)\n")
i=s.index("for a,b in((9.08");j=s.index("sm=np.ones(960)");s=s[:i]+s[j:]
i=s.index("cu=int(7.967");j=s.index("vo=vo/np.sqrt");s=s[:i]+s[j:]
open('epmix4.py','w').write(s)
import os
os.makedirs('F4',exist_ok=True)
for i in range(4436):
    if not(97<=i<703 or 1975<=i<2148) and not os.path.exists(f'F4/{i:04d}.jpg'):os.link(f'F_old/{i:04d}.jpg',f'F4/{i:04d}.jpg')
