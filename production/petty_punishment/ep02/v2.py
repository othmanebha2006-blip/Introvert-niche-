import json
J=json.load(open('ep2/ep02_v1.json'));B=152/60;m=J['shot']['m1']
for c in J['cap'][m:]:c[0]=round(c[0]+B,4)
J['len']=round(J['len']+B,4);J['dance']=478/60
S=J['shot'];C=J['cap'];at=lambda n,k=0:C[S[n]+k][0]-.05
J['music']=[[2.45,at('m1')],[at('m1',1),at('crack')],[at('six'),at('astro')]]
json.dump(J,open('app/ep02.json','w'));print(J['music'],J['len'])
p='body2.js';s=open('body2_v1.js').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# beat clock: BT = beats since the music started (or -1)
r("let ROLL=0;","""let ROLL=0;const BP=.39;const beat=T=>{for(const[a,b]of D.music)if(T>=a-.02&&T<b)return Math.max(0,(T-a)/BP);return -1};
/* head dance: tilt left/right on every beat, chin dips on the beat, body follows late */
function bop(T,amp=1){const b=beat(T),v=w.v,H0=.86+K.H*.8;v.head.position.set(0,H0,.02);if(b<0||!amp)return{on:0,s:0,hit:0,b};const i=Math.floor(b),f=b-i,q=ss(0,.42,f)+.10*sin(PI*cl((f-.42)/.4))*(f>.42);const A=i%2?1:-1,s=mix(-A,A,q),hit=Math.exp(-f*5),up=sin(PI*cl(f/.9));v.head.position.set(.055*s*amp,H0+(.018*up-.030*hit)*amp,.02);return{on:amp,s,hit,b,i,f,r:[(.13*hit-.05)*amp,-.12*s*amp,-.27*s*amp]}}""")
# tied(): apply the dance on top of the pose
r("const h=o.head||[0,0,0];v.head.rotation.set(h[0]+J(47),h[1]+J(53),h[2]+J(59)+.02*sin(T*2.1))}",
  "const h=o.head||[0,0,0];const R0=D0&&D0.on?D0.r:[0,0,0];v.head.rotation.set(h[0]+J(47)+R0[0],h[1]+J(53)+R0[1],h[2]+J(59)+.02*sin(T*2.1)+R0[2])}")
r("function tied(T,o={}){const v=w.v,","function tied(T,o={}){const v=w.v,D0=o.D=bop(T,o.bop||0),")
r("v.g.rotation.set(0,0,(o.sway||0)*.015*sin(T*2.1));v.head.scale","v.g.rotation.set(0,0,(o.sway||0)*.015*sin(T*2.1)+(D0.on?.045*D0.s*D0.on:0));if(D0.on){v.g.position.x+=.035*D0.s*D0.on;v.g.position.y-=.02*D0.hit*D0.on;const e=o.e;if(e){e.m.skew=.030*D0.s;e.m.dx=.012*D0.s;e.brow=(e.brow||0)*.4+.9*D0.hit;if(!e.wide){e.lid=mix(e.lid,.5,.5);e.lidR=.25*(D0.s>0?1:-1)*0}}}v.head.scale")
r("+.1*sin(T*3+s)*(o.toes||0)","+.1*sin(T*3+s)*(o.toes||0)+(D0.on?.5*D0.hit*((D0.i%2?1:-1)===s?1:.25):0)")
# villain reveal: starts to groove as soon as the music hits
r("w.face(v.f,e);v.head.rotation.set(-.03,mix(.35,.02,eo(c/.4)),.06*sin(T*5));const z=eo(c/.45);","const D0=bop(T,1);if(D0.on)e.m.skew=.03*D0.s;w.face(v.f,e);v.head.rotation.set(-.03+(D0.on?D0.r[0]:0),mix(.35,.02,eo(c/.4))+(D0.on?D0.r[1]:0),D0.on?D0.r[2]:.06*sin(T*5));const z=eo(c/.45);")
r("tied(T,{st:0,e:ex('shock',{px:.4*sin(T*6)}),kick:1,tr:.5,sway:1,curl:.2,","tied(T,{st:0,bop:1.15,e:ex('smirk'),kick:0,sway:0,curl:.4+.6*Math.exp(-frac(Math.max(0,beat(T)))*5),")
r("curl:.25+.9*ss(.4,.5,c),e:ex('scared')})","curl:.25+.9*ss(.4,.5,c),bop:1,e:ex('smirk')})")
r("vib:k,slack:1-ss(.36,.44,c),toes:1,kick:c<.5?1:.2,toe:1,e:ex('scared')})","vib:k*.4,slack:1-ss(.36,.44,c),bop:1.5,toe:1,e:ex('smirk')})")
r("tied(T,{st:.05,e:ex('scared',{px:.8,py:-.7}),head:[.1,.35,0],tr:.4});const s=shk(t1","tied(T,{st:.05,bop:1,e:ex('smirk')});const s=shk(t1")
r("tied(T,{st:.05,curl:.4,sway:1,toes:1,br:1.8,","tied(T,{st:.05,curl:.4,sway:beat(T)<0?1:0,toes:beat(T)<0?1:0,bop:1.1,br:1.8,")
r("const k=ss(c2-.1,c2+.2,c);tied(T,{st:.95,","const k=ss(c2-.1,c2+.2,c);tied(T,{st:.95,bop:1.25,")
r("mix(4.5,3.4,z)-c*.12],[0,3.1,0],31)},\nastro","mix(4.7,3.75,z)-.05*Math.exp(-frac(Math.max(0,beat(T)))*5)],[0,3.1,0],31);NOTES=1},\nastro")
r("m1(c,d,T){","""dance(c,d,T){const b=beat(T),i=Math.floor(b),f=b-i,p=Math.exp(-f*5);const k=i-Math.floor(beat(D.dance));const fut=k===3||k===6;
 if(fut){dungeon(T);tied(T,{st:1.25,tr:1.6,vib:1,e:ex('yell',{sweat:T+.01,m:{w:.088,open:.17,curve:-.015,teeth:.2,tongue:1}}),head:[-.08,0,.06*sin(T*40)]});U.warm.value=0;U.spot.value=1;cu([0,3.25,3.1-.5*f],[0,3.2,0],32);return}
 dungeon(T);tied(T,{st:.05,bop:1.45,curl:.3+.8*p,e:ex('smirk',k===5||k===4?{lidR:.64}:{})});const near=k<3?0:1;const x=near?-.35:.0;cu([x+.05*sin(T*4),near?2.98:3.02,(near?3.3:4.3)-.12*p-(near?.0:.25*eo(c/.9))],[0,near?2.86:2.80,0],31);NOTES=1},
m1(c,d,T){""")
r("const NAMES=Object.keys(SI).concat('both'),ST=NAMES.map((n,i)=>n==='both'?END+.02:i?at(n):0)","const NAMES=Object.keys(SI).concat('both');NAMES.splice(NAMES.indexOf('m1'),0,'dance');const ST=NAMES.map((n,i)=>n==='both'?END+.02:n==='dance'?D.dance:i?at(n):0)")
r("ZZ=0;const burst","ZZ=0,NOTES=0;const burst")
open(p,'w').write(s)
s=open('over2_v1.js').read()
r("if(k<0||T>END)return;","if(k<0||T>END||(T>=D.dance&&T<at('m1')+.02))return;")
r("BUR=[];SEP=0;","BUR=[];SEP=0;NOTES=0;")
r("BUR.forEach(drawBurst);","if(NOTES)notes(T);BUR.forEach(drawBurst);")
r("const big=(s,","""function notes(T){const b=beat(T);if(b<0)return;for(let j=0;j<5;j++){const i=Math.floor(b)-j;if(i<0)continue;const a=(b-i)*BP/1.5;if(a>1)continue;const s=i%2?1:-1;const x=540+s*(330+70*sin(i*2.3)+40*sin(a*7+i)),y=1230-a*620-60*(i%3),k=back(a/.12)*(1-ss(.7,1,a))*(1+.25*(i%3===0));if(k<=0)continue;X.save();X.translate(x,y);X.rotate(.22*sin(a*9+i));X.scale(k,k);const P=()=>{X.beginPath();if(i%2){X.ellipse(-34,44,25,18,-.35,0,7);X.moveTo(66,28);X.ellipse(42,30,25,18,-.35,0,7);X.roundRect(-20,-62,12,108,4);X.roundRect(56,-76,12,108,4);X.moveTo(-20,-62);X.lineTo(68,-78);X.lineTo(68,-50);X.lineTo(-20,-34);X.closePath()}else{X.ellipse(-10,46,27,19,-.35,0,7);X.roundRect(5,-70,12,118,4);X.moveTo(5,-70);X.quadraticCurveTo(54,-42,42,6);X.quadraticCurveTo(38,-28,5,-34);X.closePath()}};X.lineJoin='round';P();X.lineWidth=20;X.strokeStyle=INK;X.stroke();P();X.fillStyle=['#ffc93f','#fffaf0','#ff8a6a'][i%3];X.fill();X.restore()}}
const big=(s,""")
open('over2.js','w').write(s)
