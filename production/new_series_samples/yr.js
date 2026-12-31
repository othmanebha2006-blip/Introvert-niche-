const cv=document.getElementById('c'),X=cv.getContext('2d'),Q=new URLSearchParams(location.search).get('v')||document.body.dataset.v||'A';
const F1='PatrickHand',F2='EBGaramondB';
const VG=(c,a=.6)=>{c.save();c.translate(540,875);c.scale(1/1.1,1);c.fillStyle=rgrad(c,0,0,1160,[[0,'rgba(0,0,0,0)'],[.47,'rgba(0,0,0,0)'],[1,`rgba(0,0,0,${a})`]]);c.fillRect(-660,-900,1320,2000);c.restore();};
const blink=(t,...L)=>{for(const f0 of L){const f=Math.floor((t-f0)*30+.01);if(f>=0&&f<=3)return[.55,1,1,.55][f];}return 0};
const talk=T=>{const o=Math.abs(Math.sin(12*T));return o<.12?0:o;};
const dot=(c,x,y,r,f)=>{c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,7);c.fill();};
const tx=(c,s,y,z,fill,k=1,lw=16,x=540)=>{c.save();c.translate(x,y);c.scale(k,k);c.font=`${z}px ${F1}`;c.textAlign='center';c.lineJoin='round';c.shadowColor='rgba(20,14,8,.85)';c.shadowBlur=16;c.lineWidth=lw;c.strokeStyle='#1d1a1c';c.strokeText(s,0,0);c.shadowColor='transparent';c.fillStyle=fill;c.strokeStyle=fill;c.lineWidth=z*.035;c.strokeText(s,0,0);c.fillText(s,0,0);c.restore();};
function caption(c,t){for(const [a,s,b] of D.caps)if(t>=a-.017&&t<b-.017){const k=[.88,.926,.98,1][Math.min(3,Math.floor((t-a+.017)*30+.01))];let z=108;for(;;){c.font=`${z}px ${F2}`;if(c.measureText(s).width<=900)break;z-=4;}
  c.save();c.translate(540,D.low&&D.low.includes(s)?1500:1190.6);c.scale(k,k);c.textAlign='center';c.lineJoin='round';c.lineWidth=z*.111;c.strokeStyle='#120f12';c.shadowColor='rgba(0,0,0,.85)';c.shadowBlur=28;c.shadowOffsetY=5;c.strokeText(s,0,0);c.shadowColor='transparent';c.fillStyle='#fbf9f7';c.fillText(s,0,0);c.restore();}}
/* ================= HOOK: globe + eye pin ================= */
const HIT=1.95,STOP=1.62,GX=540,GY=1030,R=409;let LAND,BORD,TGT;
const proj=d3.geoOrthographic().scale(R).translate([0,0]).clipAngle(90).precision(.4);
/* eye pin, tip at 0,0 */
function pin(c,o={}){const {look=[0,0],bl=0,k=1,cone='#e2653f',coneS='#a8412a',iris=null}=o;c.save();c.scale(k,k);
  shp(c,'M0 0 L-19 -146 L19 -146Z',cone,7,[['M3 6 L4 -160 L40 -160 L40 6Z',coneS]],'#211d1e');
  dot(c,0,-182,48,'#211d1e');dot(c,0,-182,41,'#f3ecdb');c.save();c.beginPath();c.arc(0,-182,41,0,7);c.clip();c.fillStyle='rgba(120,96,70,.30)';c.fill(pth('M12 -240 L22 -190 L4 -136 L60 -130 L60 -240Z'));
  if(iris)dot(c,look[0]*15,-182+look[1]*15,23,iris);dot(c,look[0]*17,-182+look[1]*17,14,'#171013');dot(c,look[0]*17-5,-188+look[1]*17,4.6,'#fff');
  if(bl>0){c.fillStyle=cone;c.fillRect(-50,-232,100,54*bl);c.fillRect(-50,-182+48-46*bl,100,50);ln(c,`M-44 ${-232+54*bl} H44`,7,'#211d1e');}
  c.restore();c.beginPath();c.arc(0,-182,44,0,7);c.lineWidth=7;c.strokeStyle='#211d1e';c.stroke();c.restore();}
const GL={ // before / after palettes
 day:{bg:[[0,'#2c3b5a'],[1,'#32496c']],halo:'#355688',sea:[[0,'#66a6dc'],[.55,'#5b99d1'],[.8,'#4577ad'],[1,'#2b558a']],land:'#a5b57a',landS:'#7f9160',line:'#1f2a2b',ring:'#262327'},
 dark:{bg:[[0,'#1a1415'],[1,'#120f11']],halo:'#3a1c1b',sea:[[0,'#37323a'],[.6,'#28242a'],[1,'#17151a']],land:'#6e6865',line:'#151217',ring:'#120f12',hot:'#f24b27',glow:'255,75,50'},
 radium:{bg:[[0,'#0d1815'],[1,'#0a100f']],halo:'#17392c',sea:[[0,'#26373a'],[.6,'#1a2729'],[1,'#101819']],land:'#54625c',line:'#0d1413',ring:'#0c1111',hot:'#6df08a',glow:'90,255,140'},
 sun:{bg:[[0,'#58c3ef'],[1,'#2f9fdc']],halo:'#ffd84d',sea:[[0,'#74c5f2'],[.6,'#4fa9e2'],[1,'#2f7cbd']],land:'#a9d27a',line:'#1f2a2b',ring:'#262327',hot:'#ff8a2b',glow:'255,214,70'}};
function hook(c,t){const h=t-HIT,hit=h>=-.001,P=hit?GL[D.after]:GL.day,H=D.hook,f=t*30;
  c.fillStyle=vgrad(c,0,1920,P.bg);c.fillRect(0,0,1080,1920);
  if(P!==GL.sun)for(let i=0;i<64;i++){const x=rnd(i+3)*1080,y=rnd(i*5+1)*1920,r=1.4+rnd(i+40)*2.4;dot(c,x,y,r,`rgba(235,240,255,${(.35+.5*rnd(i+9))*(.75+.25*Math.sin(t*3+i))})`);}
  else for(const [x,y,w] of [[60,250,420],[690,520,420],[-80,1560,520],[640,1660,520]]){c.fillStyle='rgba(255,255,255,.75)';c.fill(pth(`M${x} ${y} q${w*.3} -30 ${w*.55} -8 q${w*.25} -12 ${w*.45} 8 q-${w*.3} 18 -${w*.6} 12 q-${w*.25} 4 -${w*.4} -12z`));}
  const spin=Math.pow(Math.max(0,1-t/STOP),2.3)*(H==3?-760:680),wob=!hit&&t>STOP?Math.sin((t-STOP)*40)*Math.exp(-(t-STOP)*14)*1.2:0;
  const lon=D.t[0]+D.lonOff+spin+wob,lat=D.t[1]-30.9-(H==2?14*Math.sin(Math.min(1,t/STOP)*Math.PI):0);
  proj.rotate([-lon,-lat]);const gp=d3.geoPath(proj,c),T=hit?proj(D.t):[0,-R*Math.sin(30.9*DEG)];
  let z=hit?1.03+.03*h+.09*Math.exp(-h/.22):1+.025*t,zx=0,zy=0;if(H==2&&hit){const q=smooth(h/1.5);z+=q*.85;zx=-T[0]*q*.9;zy=190*q;}
  if(H==3&&!hit)z*=mixn(.12,1,outBack(seg(t,0,.4)));
  const sh=hit?Math.exp(-h*9)*15:0,sx=sh*Math.sin(h*95),sy=sh*Math.cos(h*80);
  c.save();c.translate(GX+sx,GY+sy);c.scale(z,z);c.translate(zx,zy);
  const pul=hit?1+.02*Math.sin(h*7):1+.008*Math.sin(t*5);dot(c,0,0,444*pul,P.halo);
  c.save();c.beginPath();c.arc(0,0,R,0,7);c.clip();c.fillStyle=rgrad(c,-60,-70,480,P.sea);c.fillRect(-R,-R,2*R,2*R);
  c.lineJoin='round';c.beginPath();gp(LAND);c.fillStyle=P.land;c.fill();
  c.save();c.clip();c.fillStyle='rgba(20,30,20,.20)';c.fill(pth('M120 -413 L250 -172 L190 0 L237 172 L63 425 L63 440 L430 440 L430 -440 L120 -440Z'));c.restore();
  c.beginPath();gp(BORD);c.lineWidth=2;c.strokeStyle=hit?P.line:'rgba(40,55,30,.45)';c.stroke();
  if(t>STOP-.25&&!hit){c.beginPath();gp(TGT);c.fillStyle=`rgba(236,244,196,${.75*seg(t,STOP-.25,STOP)})`;c.fill();}
  if(hit){const g=.8+.2*Math.sin(h*7);c.fillStyle=rgrad(c,T[0],T[1],300,[[0,`rgba(${P.glow},${.85*g})`],[.4,`rgba(${P.glow},${.45*g})`],[1,`rgba(${P.glow},0)`]]);c.fillRect(-R,-R,2*R,2*R);c.beginPath();gp(TGT);c.fillStyle=P.hot;c.fill();}
  c.beginPath();gp(LAND);c.lineWidth=4;c.strokeStyle=P.line;c.stroke();if(hit){c.beginPath();gp(TGT);c.lineWidth=5;c.stroke();}
  // speed streaks while it spins fast
  const v=clamp(Math.abs(spin)/330);if(v>.04)for(let i=0;i<16;i++){const y=-360+i*47+rnd(i)*18,w=Math.sqrt(Math.max(0,R*R-y*y)),q=((t*(H==3?-2.2:2.2)*(1+rnd(i+4))+rnd(i+8))%1+1)%1;ln(c,`M${-w+q*2*w-90} ${y} q90 -10 180 0`,5+5*rnd(i+2),'#eaf4ff',v*.34);}
  c.fillStyle=rgrad(c,-90,-100,620,[[0,'rgba(0,0,0,0)'],[.62,'rgba(8,18,40,0)'],[1,`rgba(8,16,36,${hit&&P!==GL.sun?.6:.42})`]]);c.fillRect(-R,-R,2*R,2*R);
  c.restore();c.beginPath();c.arc(0,0,R,0,7);c.lineWidth=8;c.strokeStyle=P.ring;c.stroke();
  if(hit)for(let i=0;i<3;i++){const p=((h/1.35+i/3)%1+1)%1;c.beginPath();c.arc(T[0],T[1],26+250*p,0,7);c.lineWidth=7;c.strokeStyle=`rgba(255,245,225,${Math.min(.9,1.1*(1-p))*cl01(h*6)})`;c.stroke();}
  // the pin
  const d=seg(t,STOP+.06,HIT),dev=hit?Math.exp(-h*6)*Math.sin(h*46)*.16:0,sq=hit?1+.18*Math.exp(-h*12)*Math.sin(h*60):1;
  c.translate(T[0]*(hit?1:1),T[1]);
  if(H==1){const y=hit?0:t<STOP?-30+4*Math.sin(t*8):mixn(mixn(-30,-78,outCubic(d/.55)),0,inCubic((d-.5)/.5));c.translate(0,y);c.rotate(hit?dev:.05*Math.sin(t*11)*(1-t/STOP));c.scale(1/sq,sq);pin(c,{k:.86,look:[0,0]});}
  if(H==2){const bl=blink(t,.75,STOP+.02),lk=t<STOP?[Math.sin(t*7),.35]:[0,hit?.2:.9],y=hit?0:t<STOP?-34+6*Math.sin(t*6):mixn(mixn(-34,-72,outCubic(d/.5)),0,inCubic((d-.45)/.55));c.translate(0,y);c.rotate(hit?dev:.10*Math.sin(t*7)*(1-t/STOP));c.scale(1/sq,sq);pin(c,{k:1.12/Math.pow(z,.55),look:lk,bl:hit?blink(t,HIT+.5,HIT+1.2):bl,iris:hit?'#4ecb6d':'#6fae5a',cone:hit?'#58d97a':'#e2653f',coneS:hit?'#2e8a4b':'#a8412a'});}
  if(H==3){if(hit){c.rotate(dev+.12);c.scale(1/sq,sq);pin(c,{k:.95});}else if(t<STOP+.05){c.translate(0,-26);c.rotate(.42*Math.sin(t*9.2)*(1-.8*t/STOP));pin(c,{k:.95*outBack(seg(t,.12,.4)),look:[.6*Math.sin(t*9.2),0]});}
    else{const p=inCubic(seg(t,STOP+.05,HIT)),k=mixn(5.5,.95,Math.pow(seg(t,STOP+.05,HIT),.6));c.translate(mixn(380,0,p),mixn(1050,0,p));c.rotate(mixn(-1.6,.12,p));pin(c,{k});}}
  if(hit&&h<.5)for(let i=0;i<12;i++){const a=i/12*6.283+.2,r=30+outCubic(h/.4)*(110+60*rnd(i));c.save();c.globalAlpha=1-h/.5;ln(c,`M${Math.cos(a)*r} ${Math.sin(a)*r} L${Math.cos(a)*(r+34)} ${Math.sin(a)*(r+34)}`,8,'#fff6df');c.restore();}
  c.restore();
  if(!hit){const k=i=>H==1?1:outBack(seg(t,.02+i*.42,.24+i*.42));tx(c,D.q[0],H==1?370:H==2?320:360,120,'#f1ece0',H==1?1:k(0));if(H==1||t>.44)tx(c,D.q[1],H==1?484:H==2?434:476,122,'#f0b43c',H==1?1:k(1));}
  else{const a=(t-2.18)/.2,b=(t-D.t2)/.2;if(a>0)tx(c,D.name[0],372,D.nz||208,'#f4efe4',outBack(a),20);if(b>0)tx(c,D.name[1],505,108,D.nc,outBack(b));
    const w=Math.min(1,1.25*Math.exp(-h/.085));if(w>.02){c.fillStyle=`rgba(255,255,255,${w})`;c.fillRect(0,0,1080,1920);}}
  VG(c,hit&&P!==GL.sun?.5:.28);}
const cl01=x=>clamp(x);
/* ================= A: STRASBOURG 1518 ================= */
const AP={wall:'#a69a86',wallS:'#6f675d',beam:'#4c3d34',roof:'#594a45',roofS:'#3d3334'};
function thouse(c,x,y,w,h,s=1,lit=0){at(c,x,y,1,0,c=>{ // front, ground centre
  const W=w/2,g=h*.36;shp(c,`M${-W} 0 L${-W} ${-h} L${W} ${-h} L${W} 0Z`,AP.wall,9,[[`M${W*.35} ${-h-9} L${W*.55} ${-h*.5} L${W*.4} 9 L${W+20} 9 L${W+20} ${-h-9}Z`,AP.wallS]],OUT);
  shp(c,`M${-W-26} ${-h} L0 ${-h-g} L${W+26} ${-h}Z`,AP.wall,9,[[`M0 ${-h-g} L${W*.3} ${-h+9} L${W+40} ${-h+9}Z`,AP.wallS]],OUT);
  const b=d=>{ln(c,d,22,OUT);ln(c,d,12,AP.beam)};
  for(const q of [.33,.66])b(`M${-W+6} ${-h*q} H${W-6}`);b(`M${-W+8} ${-h} H${W-8}`);b(`M0 ${-h} V${-h-g+30}`);b(`M${-W*.62} ${-h} L0 ${-h-g*.62} L${W*.62} ${-h}`);
  for(const s2 of [-1,1]){b(`M${s2*(W-16)} ${-h*.36} L${s2*W*.55} ${-h*.62}`);b(`M${s2*(W-16)} ${-h*.70} L${s2*W*.55} ${-h*.96}`)}
  for(const q of [.42,.76])for(const s2 of [-.3,.3])shp(c,`M${s2*w-26} ${-h*q-52} h52 v62 h-52z`,lit?'#e8b04c':'#221c1f',8,null,OUT),ln(c,`M${s2*w} ${-h*q-50} v58`,5,AP.beam);
  shp(c,`M-44 0 V-104 Q0 -150 44 -104 V0Z`,'#4a372d',9,[['M4 -160 V6 H60 V-160Z','#30241f']],OUT);
  const rf=`M${-W-46} ${-h+16} L0 ${-h-g-34} L${W+46} ${-h+16}`;ln(c,rf,48,OUT);ln(c,rf,30,AP.roof);});}
function street(c,dk=0){c.fillStyle=vgrad(c,-140,900,dk?[[0,'#1b1c24'],[1,'#3a3a42']]:[[0,'#5c6066'],[.6,'#8d8f8f'],[1,'#b3b0a6']]);c.fillRect(-80,-140,1240,1100);
  for(const [x,y,w] of [[60,140,560],[560,260,620],[-60,390,460]]){c.fillStyle='rgba(235,232,222,.13)';c.fill(pth(`M${x} ${y} q${w*.3} -26 ${w*.55} -8 q${w*.25} -10 ${w*.45} 8 q-${w*.3} 14 -${w*.6} 10 q-${w*.25} 4 -${w*.4} -10z`));}
  // cathedral
  shp(c,'M430 960 V470 L452 470 V330 L474 330 L500 80 L526 330 L548 330 V470 L570 470 V560 L700 560 V960Z',dk?'#2a2a31':'#77746f',9,[['M505 60 L520 330 L520 980 L720 980 L720 540 L560 440 L540 300Z',dk?'#1d1d23':'#5a5855']],OUT);
  for(const x of [478,512])shp(c,`M${x} 560 v-60 q11 -26 22 0 v60z`,'#2a2629',6,null,OUT);dot(c,500,640,38,OUT);dot(c,500,640,28,dk?'#d99b3c':'#3f3b42');ln(c,'M500 614 v52 M474 640 h52',5,OUT);
  c.fillStyle=vgrad(c,955,1920,dk?[[0,'#38343a'],[1,'#121015']]:[[0,'#8b8272'],[.5,'#6d6558'],[1,'#35302e']]);c.fillRect(-90,955,1260,1200);
  thouse(c,120,965,330,520,1,dk);thouse(c,960,965,330,560,1,dk);thouse(c,-90,1010,330,760,1,dk);thouse(c,1170,1010,330,740,1,dk);
  ln(c,'M-90 962 H1170',9,OUT);for(let r=0;r<13;r++){const y=990+r*r*5.2+r*20,w=66+r*13;for(let i=-1;i<1170/w+1;i++){const x=i*w+(r%2)*w/2+rnd(r*31+i)*8;ln(c,`M${x} ${y+w*.2} q${w*.05} ${-w*.27} ${w*.42} ${-w*.27} q${w*.38} 0 ${w*.42} ${w*.25}`,4+r*.2,OUT,dk?.6:.42);}}}
const MOMA={age:'woman',skin:'wan',hair:'long',hairColor:'darkbrown',lashes:true,clothes:{type:'collar',color:'#8a4a3c',trim:'#d8d0c0'}};
const BOYA={age:'child',skin:'wan',hair:'fringe',hairColor:'brown',clothes:{type:'collar',color:'#56664f',trim:'#a79c8f'}};
function A1(c,t,T){cam(c,1+.06*T,c=>{cached(c,'st',q=>street(q));const b=Math.sin(t*9);
  drawFace(c,{...MOMA,x:350+b*26,y:650+Math.abs(b)*-22,W:470,tilt:b*.09,look:[-.2,-.6],wide:.95,iris:70,mouth:'talk',open:.35+.25*Math.abs(b),sweat:4,brow:[-40,-5],bags:1});
  drawFace(c,{...BOYA,x:790,y:880,W:372,look:[-.95,-.55],brow:[-30,-8],wide:.8,blink:blink(t,5.0)});});VG(c,.62);}
function A2(c,t,T){const p=t*7.2,b=Math.sin(p),j=Math.abs(b);cam(c,1+.05*T,c=>{cached(c,'st2',q=>{q.save();q.translate(540,960);q.scale(1.12,1.12);q.translate(-540,-960);street(q);q.restore();});
  const x=540+b*70,y=770-j*46;for(const s of [-1,1]){const a=s*b;drawArm(c,{from:[x+s*250,y+900],to:[x+s*(400-a*36),y-120-a*170],W:400,skin:'wan',sleeve:'#8a4a3c',sleeveFrac:.42,flip:s>0});}
  drawFace(c,{...MOMA,x,y,W:440,tilt:-b*.14,look:[b*.6,-.5],wide:1,iris:62,mouth:'cry',open:.35+.4*j,sweat:5,brow:[-45,-5],bags:2,tears:.15});
  for(let i=0;i<7;i++){const q=(t*1.7+i/7)%1,a=-2.7+i*.36;c.save();c.globalAlpha=1-q;shp(c,`M${x+Math.cos(a)*(270+q*190)} ${y-60+Math.sin(a)*(300+q*190)} q-14 26 0 36 q14 -10 0 -36z`,'#fbf8f8',7);c.restore();}
 },0,0,b*.012);VG(c,.62);}
/* full-length dancer, silhouette or dressed. origin = feet centre, ~700 high */
function dancer(c,x,y,s,p,o={}){const {col='#17131a',skirt=1,dress=null,eyes=null}=o,b=Math.sin(p),q=Math.cos(p),j=Math.abs(b);at(c,x,y-j*46*s,s,b*.10,c=>{const K=dress?OUT:col,skin=dress?'#d6c5b4':col,F=dress||col;c.lineCap='round';c.lineJoin='round';
  const tube=(d,w,f)=>{if(dress)ln(c,d,w+16,OUT);ln(c,d,w,f);};
  tube(`M-34 -210 Q${-60-b*40} -110 ${-46-b*60} ${-14-Math.max(0,b)*70}`,36,skin);tube(`M34 -210 Q${60-b*40} -110 ${46-b*60} ${-14-Math.max(0,-b)*70}`,36,skin);
  for(const s2 of [-1,1])tube(`M${s2*66} -505 Q${s2*(170+q*20)} ${-520+s2*b*60} ${s2*(150+b*30)} ${-690+s2*b*110}`,34,skin);
  shp(c,skirt?`M-70 -540 Q0 -566 70 -540 L56 -400 Q${150+b*50} -260 ${170+b*60} -160 Q0 -110 ${-170+b*60} -160 Q${-150+b*50} -260 -56 -400Z`:`M-80 -540 Q0 -566 80 -540 L74 -330 L86 -200 L-86 -200 L-74 -330Z`,F,dress?9:0,dress?[['M20 -560 L50 -390 L70 -120 L280 -120 L280 -560Z','rgba(12,2,14,.38)']]:null,OUT);
  tube('M0 -540 V-590',34,skin);at(c,b*10,-660,1,b*.2,c=>{if(skirt)shp(c,`M-62 -20 Q-72 ${90+b*20} ${-50-b*40} 130 L${50-b*40} 130 Q72 90 62 -20Z`,dress?'#332828':col,dress?8:0,null,OUT);dot(c,0,0,dress?70:64,K);dot(c,0,0,62,skin);if(dress)drawFace(c,{...MOMA,x:0,y:-6,W:132,clothes:null,look:[b*.6,-.4],wide:1,iris:62,mouth:'cry',open:.6,brow:[-45,-5]});
    if(eyes)for(const s2 of [-1,1]){c.fillStyle=eyes;c.beginPath();c.ellipse(s2*24,2,15,9,0,0,7);c.fill();dot(c,s2*24,2,5,'#120d12');}});});}
function A3(c,t,T){const day=T/1.38*3,n=Math.min(2,Math.floor(day)),u=day-n,dk=smooth(u/.45)*(1-smooth((u-.8)/.2));cam(c,1+.05*T,c=>{
  cached(c,'st',q=>street(q));c.save();c.globalAlpha=dk;cached(c,'std',q=>street(q,1));c.restore();
  const a=Math.PI*(u*1.0),sx=540-Math.cos(a)*470,sy=660-Math.sin(a)*170;c.save();c.globalAlpha=1;if(u<.5){dot(c,sx,sy,72,OUT);dot(c,sx,sy,62,'#e9c25a');}else{dot(c,sx,sy,66,OUT);dot(c,sx,sy,56,'#e9e4d6');dot(c,sx-18,sy-10,11,'#c4beb0');dot(c,sx+16,sy+18,8,'#c4beb0');}c.restore();
  for(const [x,y,s,f,k] of [[250,1230,.55,1.2,1],[830,1225,.55,2.6,0],[395,1160,.42,4,0],[700,1160,.42,.4,1]])dancer(c,x,y,s,t*9+f,{skirt:k,col:'#211c22'});
  dancer(c,540,1640,1.25,t*9.5,{dress:'#8a4a3c'});});VG(c,.62+.2*dk);tx(c,'DAY '+(n+1),330,190,'#f0503a',outBack(clamp(u/.22)),20);}
function A4(c,t,T){cam(c,1+.09*T,c=>{cached(c,'std',q=>street(q,1));for(const [x,y,s,f,k] of [[110,1330,.95,1.2,1],[985,1330,.95,2.6,0],[330,1180,.6,4,0],[800,1180,.6,.4,1]])dancer(c,x,y,s,t*7+f,{skirt:k,col:'#0f0c12',eyes:'#efe9da'});
  drawFace(c,{...BOYA,x:540,y:860,W:600,look:[.9*Math.sin(Math.min(1,T*1.6)*3.14)*(T<.63?-1:0),0],wide:1,iris:62,brow:[-42,-6],blink:blink(t,9.35),bags:1,sweat:2});});VG(c,.95);}
/* ================= B: NEW JERSEY 1917, RADIUM ================= */
const GRN='#7dffa0';
function glow(c,x,y,r,a=1){c.save();c.globalCompositeOperation='screen';c.fillStyle=rgrad(c,x,y,r,[[0,`rgba(110,255,150,${.75*a})`],[.35,`rgba(70,230,120,${.32*a})`],[1,'rgba(40,200,90,0)']]);c.fillRect(x-r,y-r,2*r,2*r);c.restore();}
function shop(c,dk=0){c.fillStyle=vgrad(c,-140,1200,dk?[[0,'#0f1416'],[1,'#141c1c']]:[[0,'#5a4a35'],[.5,'#8d7347'],[1,'#6f5a3b']]);c.fillRect(-80,-140,1240,1400);
  for(let i=0;i<13;i++)ln(c,`M${-60+i*100} -140 V1240`,5,OUT,dk?.5:.22);
  for(const x of [150,930]){shp(c,`M${x-120} 160 h240 v380 h-240z`,dk?'#0b1418':'#39525a',12,[[`M${x-120} 540 L${x+40} 160 L${x+110} 160 L${x-40} 540Z`,dk?'#101d22':'#56757c']],OUT);ln(c,`M${x} 164 v374 M${x-116} 350 h232`,9,OUT);}
  ln(c,'M540 -140 V120',9,OUT);shp(c,'M430 210 Q440 116 540 112 Q640 116 650 210Z','#2f4a43',10,[['M560 100 L600 220 L680 220 L680 100Z','#1f322e']],OUT);if(!dk){dot(c,540,214,34,'#ffe9a8');c.fillStyle=rgrad(c,540,300,700,[[0,'rgba(255,222,140,.42)'],[1,'rgba(255,210,120,0)']]);c.fillRect(-80,-140,1240,1400);}
  c.fillStyle=vgrad(c,1200,2060,dk?[[0,'#121817'],[1,'#070a0a']]:[[0,'#3c5a53'],[1,'#172120']]);c.fillRect(-80,1200,1240,900);ln(c,'M-90 1200 H1170',9,OUT);}
function dial(c,x,y,r,o={}){at(c,x,y,r/100,o.rot||0,c=>{if(o.strap){shp(c,'M-46 -80 L-40 -250 L40 -250 L46 -80Z','#6b4632',9,[['M10 -260 V-70 H60 V-260Z','#49302a']]);shp(c,'M-46 80 L-40 250 L40 250 L46 80Z','#6b4632',9,[['M10 60 V260 H60 V60Z','#49302a']]);}
   dot(c,0,0,108,INK);dot(c,0,0,99,'#c9a24a');c.save();c.beginPath();c.arc(0,0,99,0,7);c.clip();c.fillStyle='#8a6a2c';c.fill(pth('M30 -110 L50 0 L20 110 L120 110 L120 -110Z'));c.restore();dot(c,0,0,84,INK);dot(c,0,0,78,'#17191c');
   const n=o.n==null?12:o.n;c.font=`34px ${F1}`;c.textAlign='center';c.textBaseline='middle';for(let i=1;i<=12;i++){const a=i/12*6.283-1.571;c.fillStyle=i<=n?GRN:'#3a403f';c.fillText(i,Math.cos(a)*60,Math.sin(a)*60);}c.textBaseline='alphabetic';ln(c,'M0 0 L-16 -34 M0 0 L30 -22',7,GRN);dot(c,0,0,6,GRN);});if(o.g)glow(c,x,y,r*2.1,o.g*(.9+.1*Math.sin(o.t*9)));}
function brush(c,x,y,rot,s,g=1){at(c,x,y,s,rot,c=>{shp(c,'M-15 -96 L-11 -760 Q0 -790 11 -760 L15 -96Z','#a3482f',10,[['M3 -90 V-790 H30 V-90Z','#6f2c20']]);shp(c,'M-20 -60 L-16 -112 H16 L20 -60Z','#c9a24a',9,[['M4 -50 V-120 H30 V-50Z','#8a6a2c']]);shp(c,'M0 0 C-8 -16 -24 -34 -18 -64 H18 C24 -34 8 -16 0 0Z',GRN,9);});if(g)glow(c,x,y-20*s,170*s*g,.95);}
const GIRL={age:'teen',skin:'wan',hair:'bun',hairColor:'brown',lashes:true,clothes:{type:'collar',color:'#3f6b74',trim:'#ded5c0'}};
function B1(c,t,T){cam(c,1+.055*T,c=>{cached(c,'shop',q=>shop(q));drawFace(c,{...GIRL,x:470,y:650,W:520,look:[.35*smooth(seg(T,.5,.8)),.9*smooth(seg(T,.5,.8))],blink:blink(t,D.c[0]+.45),mouth:'smile',wide:.75});
  shp(c,'M-120 1400 H1200 V2200 H-120Z','#5a3f2e',12,[['M-120 1440 H1200 V1480 H-120Z','#78563c']],OUT);
  for(const [x,y,r,q] of [[120,1560,92,.2],[330,1610,98,-.1],[930,1700,100,.25],[190,1810,104,.1]])dial(c,x,y,r,{rot:q,g:.55,t});dial(c,590,1580,150,{n:Math.floor(4+T*6),g:.75,t});
  const w=Math.sin(t*10)*8;brush(c,640+w,1500+w*.5,.62,.62);drawHand(c,{x:900+w,y:1235+w*.5,scale:300,rot:-.95,flip:true,pose:'grip',skin:'wan',arm:2600,sleeve:{color:'#3f6b74',at:700}});});VG(c,.62);}
const DSK={base:'#3d4a49',hi:'#5d7370',s1:'#232d2e',s2:'#121819',s3:'#192021',lip:'#263030'};
function teeth(c,x,y,W,my,op){const k=W/1000,Y=y+my*k;c.save();c.beginPath();c.ellipse(x-3*k,Y+20*k,268*k,(66+100*op)*k,0,0,7);c.clip();c.globalCompositeOperation='multiply';c.fillStyle='#7dffa0';c.fillRect(x-300*k,Y-90*k,600*k,320*k);c.restore();}
function B2(c,t,T){const on=T>.10?(T<.18?.5:1):0;cam(c,1+.07*T,c=>{cached(c,'shopd',q=>shop(q,1));const W=640,y=800,my=511;
  drawFace(c,{...GIRL,skin:DSK,hairColor:{fill:'#15171a',line:'#2f3b3b'},clothes:{type:'collar',color:'#1b2c2f',trim:'#39474a'},x:540,y,W,look:[0,0],wide:.9,iris:74,mouth:'grin',open:.12+.05*Math.sin(t*4),blink:blink(t,D.c[1]+.75)});
  if(on){teeth(c,540,y,W,my,.12);glow(c,540,y+my*.64,430,on*(.95+.08*Math.sin(t*23)));for(const [dx,dy] of [[-190,150],[-150,190],[215,170],[240,120],[120,470],[-90,455]])dot(c,540+dx,y+dy,5,GRN);}
  if(on)for(const s of [-1,1]){const hy=1500+30*Math.sin(t*3+s)+260*(1-outBack(seg(T,.35,.65)));drawHand(c,{x:540+s*330,y:hy,scale:330,rot:s*.12,flip:s>0,skin:DSK,arm:2200,sleeve:{color:'#1b2c2f',at:900}});for(const [a,b] of [[-232,-690],[-52,-790],[146,-752],[322,-632]]){const q=s*.12,px=(s>0?-1:1)*a*.33,py=b*.33,X1=540+s*330+px*Math.cos(q)-py*Math.sin(q),Y1=hy+px*Math.sin(q)+py*Math.cos(q);dot(c,X1,Y1,17,GRN);glow(c,X1,Y1,90,.8);}}
 });VG(c,.8);}
function B3(c,t,T){cam(c,1+.08*T,c=>{cached(c,'shop',q=>shop(q));const sp=t<D.c[2]+.95?talk(t):0;
  drawFace(c,{x:540,y:700,W:600,age:'adult',skin:'wan',hair:'swoop',hairColor:'black',moustache:'black',glasses:'round',look:[0,.15],wide:.6,mouth:sp?'talk':'closed',open:sp*.5,brow:[60,-30],tilt:.03*Math.sin(t*6),clothes:{type:'collar',color:'#2b2a33',trim:'#e9e4d8'}});
  const e=outBack(seg(T,.1,.35));drawHand(c,{x:850,y:1560+500*(1-e)+10*Math.sin(t*9),scale:330,rot:.12,flip:true,pose:'point',skin:'wan',arm:2200,sleeve:{color:'#2b2a33',at:560}});});VG(c,.62);}
function B4(c,t,T){const e=smooth(seg(T,.12,.5)),x=mixn(960,566,e),y=mixn(1330,1016,e),l=T>.5?1:0,q=seg(T,.5,.8);cam(c,1+.09*T,c=>{cached(c,'shopd2',q=>{q.save();q.translate(540,960);q.scale(1.2,1.2);q.translate(-540,-960);shop(q,1);q.restore();});
  drawFace(c,{...GIRL,skin:{base:'#a99b8c',hi:'#d3cbb6',s1:'#6f645e',s2:'#3b3234',s3:'#4f4743',lip:l?'#6fd48c':'#6f5a58'},clothes:{type:'collar',color:'#2c4b52',trim:'#a9a393'},x:540,y:620,W:780,look:[.25*e,.95*e],wide:.86,iris:80,brow:[-40,-6],mouth:T>.42&&T<.72?'talk':'closed',open:.12,blink:blink(t,D.c[3]+.78)});
  brush(c,x,y,2.1+.05*Math.sin(t*12)*l,1.0,1.4);if(l)glow(c,555,1020,360+240*q,.8);
  drawHand(c,{x:x+415,y:y+265,scale:330,rot:-.85,flip:true,pose:'grip',skin:{base:'#a99b8c',hi:'#d3cbb6',s1:'#6f645e',s2:'#3b3234',s3:'#4f4743',lip:'#6f5a58'},arm:1900,sleeve:{color:'#2c4b52',at:820}});});VG(c,.9);}
/* ================= C: ICELAND ================= */
function seaSky(c,hz=900){c.fillStyle=vgrad(c,-140,hz,[[0,'#2fa8e6'],[.6,'#7fd3f3'],[1,'#d6f3f6']]);c.fillRect(-80,-140,1240,hz+150);dot(c,860,250,190,'rgba(255,246,190,.45)');dot(c,860,250,112,'#fff2a0');
  for(const [x,y,w] of [[-60,190,520],[420,330,460],[60,480,360],[620,560,520],[-90,660,480]]){c.fillStyle='rgba(255,255,255,.85)';c.fill(pth(`M${x} ${y} q${w*.3} -30 ${w*.55} -8 q${w*.25} -12 ${w*.45} 8 q-${w*.3} 18 -${w*.6} 12 q-${w*.25} 4 -${w*.4} -12z`));}
  c.fillStyle=vgrad(c,hz,1920,[[0,'#38b6e0'],[1,'#0f7fb8']]);c.fillRect(-90,hz,1260,1200);ln(c,`M-90 ${hz} H1170`,9,OUT);
  for(let i=0;i<26;i++){const y=hz+26+rnd(i+3)*(1000),x=-60+rnd(i*5+1)*1100;ln(c,`M${x} ${y} q20 -12 40 0 t40 0 t40 0`,6,'#c9f1fa',.8);}}
function stack(c,x,y,s){at(c,x,y,s,0,c=>{shp(c,'M-170 20 L-150 -160 L-110 -330 L-40 -400 L70 -390 L130 -280 L160 -120 L180 20Z','#6c625c',9/s,[['M30 -420 L60 -260 L30 -120 L80 40 L220 40 L220 -420Z','#494246'],['M-150 -150 L-90 -300 L-70 -180 L-100 -20Z','#8c8177']],OUT);shp(c,'M-122 -300 Q-90 -420 10 -432 Q110 -420 140 -270 L100 -300 L70 -262 L30 -306 L-14 -268 L-60 -310 L-90 -272Z','#7dbb52',9/s,[['M40 -440 L70 -250 L170 -250 L170 -440Z','#548a3c']],OUT);for(let i=0;i<6;i++)ln(c,`M${-110+i*44} ${-60-rnd(i)*150} l${8} 40`,5/s,OUT,.5);});}
function grass(c,y,seed=1){shp(c,`M-120 ${y+30} Q160 ${y-30} 460 ${y} Q800 ${y+30} 1200 ${y-20} L1200 2200 L-120 2200Z`,'#86c255',10,[[`M620 ${y-40} L760 ${y+300} L640 2200 L1300 2200 L1300 ${y-60}Z`,'#5d9a3f']],OUT);for(let i=0;i<34;i++){const x=rnd(seed+i)*1100-10,yy=y+60+rnd(seed+i*3)*700;ln(c,`M${x} ${yy} q-6 -20 -16 -34 M${x+4} ${yy} q0 -28 2 -46 M${x+8} ${yy} q8 -18 20 -32`,6,'#3f7230',.75);}for(let i=0;i<9;i++){const x=rnd(seed+i*9)*1080,yy=y+90+rnd(seed+i*4)*600;for(let k=0;k<5;k++)dot(c,x+Math.cos(k*1.257)*10,yy+Math.sin(k*1.257)*10,8,'#fbf6e8');dot(c,x,yy,7,'#f2c238');}}
function isle(c){seaSky(c);stack(c,190,960,.95);stack(c,960,930,.6);grass(c,1090);}
const MOMC={age:'woman',skin:'pale',hair:'bun',hairColor:'blond',lashes:true,clothes:{type:'jacket',color:'#e8b62f'}};
const KIDC={age:'child',skin:'pale',hair:'beanie',hat:'#d8472f',hairColor:'ginger',clothes:{type:'crew',color:'#2f6fae',trim:'#e9e4d8',stripe:'#e9e4d8'}};
/* puffling: 1000 wide, origin = between the eyes */
function chick(c,x,y,W,o={}){const {rot=0,look=[0,0],bl=0,flap=null,feet=1,open=0}=o;at(c,x,y,W/1000,rot,c=>{const wing=s=>{const f=flap==null?0:flap;c.save();c.translate(s*430,330);c.scale(s,1);c.rotate(flap==null?.12:-1.35+f*1.5);shp(c,flap==null?'M-40 -120 Q150 -40 130 300 Q90 460 -10 500 Q-60 300 -40 -120Z':'M-60 -110 Q330 -170 760 -40 Q640 70 520 60 Q420 170 300 130 Q180 210 -50 160Z','#34313a',30,[[flap==null?'M60 -120 V520 H200 V-120Z':'M0 60 L800 -20 L700 260 L0 260Z','#211f27']]);c.restore();};
   if(flap!=null){wing(-1);wing(1);}
   if(feet)for(const s of [-1,1])shp(c,`M${s*130-20} 1010 L${s*130-100} 1130 L${s*130-40} 1112 L${s*130} 1140 L${s*130+44} 1110 L${s*130+100} 1126 L${s*130+24} 1010Z`,'#8a7f7a',26);
   let d='M0 -520';const B=[[250,-490],[430,-330],[490,-60],[530,260],[560,560],[470,860],[250,1030],[0,1070],[-250,1030],[-470,860],[-560,560],[-530,260],[-490,-60],[-430,-330],[-250,-490],[0,-520]];let p=[0,-520];B.forEach((q,i)=>{const mx=(p[0]+q[0])/2,my=(p[1]+q[1])/2,L=Math.hypot(mx,my-250)||1;d+=` Q${mx+mx/L*70} ${my+(my-250)/L*70} ${q[0]} ${q[1]}`;p=q;});
   shp(c,d+'Z','#45414c',34,[['M260 -560 L330 -100 L300 300 L420 700 L260 1100 L700 1100 L700 -560Z','#2f2c36'],['M-440 -330 L-200 -500 L-330 -200 L-420 0 L-520 40Z','#5d5866']]);
   shp(c,'M-330 520 Q-360 330 0 330 Q360 330 330 520 Q350 930 0 1010 Q-350 930 -330 520Z','#f4efe4',22,[['M150 300 L210 560 L120 900 L60 1020 L400 1020 L400 300Z','#c3b9ae']]);
   for(let i=0;i<9;i++)ln(c,`M${-190+rnd(i)*380} ${520+rnd(i+7)*330} q12 26 30 30`,13,INK,.45);
   ln(c,'M-60 -520 Q-90 -610 -40 -640 M0 -525 Q0 -640 40 -670 M60 -515 Q100 -590 140 -590',26,INK);
   shp(c,'M-420 60 Q-440 -230 -210 -250 Q-60 -250 0 -130 Q60 -250 210 -250 Q440 -230 420 60 Q390 270 200 270 L0 240 L-200 270 Q-390 270 -420 60Z','#9b97a0',20,[['M250 -260 L330 0 L240 280 L460 280 L460 -260Z','#77737d']]);
   for(const s of [-1,1]){const ex=s*215;dot(c,ex,10,140,'#5c5862');if(bl>.7){ln(c,`M${ex-104} 20 Q${ex} 50 ${ex+104} 20`,26,INK);continue;}
     c.save();c.beginPath();c.ellipse(ex,0,112,112*(1-bl*.7),0,0,7);c.fillStyle='#fbf9f7';c.fill();c.lineWidth=26;c.strokeStyle=INK;c.stroke();c.clip();dot(c,ex+look[0]*36,look[1]*34,72,'#49413f');dot(c,ex+look[0]*36,look[1]*34,50,'#0d0809');dot(c,ex+look[0]*36-24,look[1]*34-26,20,'#fff');c.restore();}
   if(open)shp(c,`M-70 160 Q0 ${200+open*150} 70 160Z`,'#7c2f2a',18);shp(c,'M0 40 Q96 90 84 170 Q40 210 0 250 Q-40 210 -84 170 Q-96 90 0 40Z','#4b4650',24,[['M10 30 L24 260 L120 200 L120 60Z','#312d37'],['M-90 170 Q0 200 90 170 L90 196 Q0 232 -90 196Z','#d9743c']]);
   if(flap==null){wing(-1);wing(1);}});}
function C1(c,t,T){cam(c,1+.055*T,c=>{cached(c,'isle',q=>isle(q));const sp=t>D.c[0]+.45?talk(t):0;
  drawFace(c,{...MOMC,x:375,y:650,W:455,look:[.8,.5],mouth:sp?'talk':'smile',open:sp*.45,tilt:sp?.035*Math.sin(t*4):0,brow:[-10,-6]});drawFace(c,{...KIDC,x:800,y:880,W:352,look:[-.95,-.6],wide:.78,blink:blink(t,D.c[0]+.6)});
  const e=outBack(seg(T,.45,.75));if(e>0)drawHand(c,{x:560,y:1530+560*(1-e)-10*Math.sin(t*7),scale:275,rot:.06,pose:'point',skin:'pale',arm:1700,sleeve:{color:'#e8b62f',at:640}});});VG(c,.32);}
function C2(c,t,T){cam(c,1+.07*T,c=>{cached(c,'isle2',q=>{q.save();q.translate(540,960);q.scale(1.25,1.25);q.translate(-540,-900);isle(q);q.restore();});const p=1-outBack(seg(T,0,.28)),b=Math.sin(t*5)*8,y=690+420*p+b;
  handPair2(c,540,y,270,440,420,'back');chick(c,540,y,560,{look:[Math.sin(t*2.4)*.5,-.3],bl:blink(t,D.c[1]+.5,D.c[1]+1.05),rot:.05*Math.sin(t*6),feet:0});handPair2(c,540,y,270,440,420,'front');});VG(c,.32);}
function handPair2(c,x,y,dx,dy,s,l){for(const k of [-1,1])holdHand(c,{x:x+k*dx,y:y+dy,scale:s,flip:k>0,rot:k*-.2,arm:3200,sleeve:'#2f6fae',at:760,skin:'pale'},l);}
function cliff(c){seaSky(c,980);stack(c,930,1040,.9);shp(c,'M-120 1150 L560 1130 L640 1160 L610 1330 L660 1480 L590 1650 L640 2200 L-120 2200Z','#75695f',10,[['M430 1120 L480 1400 L420 1700 L470 2200 L760 2200 L760 1120Z','#4c444a'],['M-120 1250 L160 1230 L60 1500 L-120 1560Z','#8f8276']],OUT);shp(c,'M-120 1110 Q200 1060 560 1096 Q650 1104 668 1160 L620 1200 L580 1170 L520 1216 L460 1172 L380 1220 L300 1176 L220 1226 L120 1180 L20 1230 L-120 1180Z','#86c255',10,[['M400 1050 L470 1240 L700 1240 L700 1050Z','#5d9a3f']],OUT);for(let i=0;i<14;i++)ln(c,`M${rnd(i)*540} ${1300+rnd(i+5)*560} l14 60`,6,OUT,.45);}
function C3(c,t,T){const p=seg(T,.22,.95),r=smooth(seg(T,.0,.2));cam(c,1+.05*T,c=>{cached(c,'cliff',q=>cliff(q));const bx=mixn(420,860,p),by=mixn(640,330,Math.sin(p*1.7))+(p>.9?0:0);
  const kx=330,ky=600;for(const s of [-1,1]){const u=T<.22?mixn(0,1,r):1;drawArm(c,{from:[kx+s*78,ky+250],to:[kx+s*92+40*p,mixn(ky+60,ky-190,u)],W:170,skin:'pale',sleeve:'#2f6fae',sleeveFrac:.62,flip:s>0});}
  drawBack(c,{x:kx,y:ky,W:195,skin:'pale',hairColor:{fill:'#d8472f',line:'#8f2c1e'},coat:'#2f6fae',trousers:'#3a4458',step:.1,noArms:true});
  for(let i=0;i<4;i++)if(p>.02&&p<.8)ln(c,`M${bx-120-i*14} ${by+60+i*36} q-60 20 -110 ${70}`,8,'#fff',.8);
  chick(c,T<.22?kx+10:bx,T<.22?mixn(520,300,r):by,205,{flap:.5+.5*Math.sin(t*38),rot:mixn(0,.35,p),look:[.5,.6],open:1,bl:0});});VG(c,.32);}
function C4(c,t,T){const e=outCubic(seg(T,0,.35));cam(c,1+.06*T,c=>{cached(c,'sky4',q=>{seaSky(q,1250);stack(q,140,1290,.8);stack(q,980,1270,.55);});
  for(const [x,y,s,f] of [[190,330,120,1],[880,520,140,2.2],[250,900,110,3.1],[860,960,95,4]])chick(c,x+40*Math.sin(t*1.3+f),y+22*Math.sin(t*3+f),s,{flap:.5+.5*Math.sin(t*24+f),rot:-.12});
  chick(c,540+14*Math.sin(t*2),mixn(900,690,e)+20*Math.sin(t*4),430,{flap:.5+.5*Math.sin(t*22),rot:.07*Math.sin(t*3),look:[0,0],open:.8*seg(T,.5,.7),bl:blink(t,D.c[3]+.7)});});VG(c,.3);}
/* ================= data ================= */
const ALL={
A:{hook:1,after:'dark',t:[7.75,48.58],lonOff:0,id:'250',q:['Where will you be born','this time?'],name:['FRANCE','Strasbourg, 1518'],nc:'#f0803a',t2:2.95,c:[4.42,5.5,7.02,8.45],f:[A1,A2,A3,A4],
 caps:[[4.51,"You're seven",4.92],[4.92,'and your mom',5.62],[5.62,"can't stop",6.27],[6.27,'dancing',7.02],[7.06,"It's been",7.44],[7.44,'three days',8.4],[8.52,'There is',8.8],[8.8,'no music',9.9]]},
B:{hook:2,after:'radium',t:[-74.4,40.7],lonOff:0,id:'840',q:['Where will you open','your eyes?'],name:['AMERICA','New Jersey, 1917'],nz:196,nc:'#7dffa0',t2:2.95,c:[3.75,5.72,7.05,8.2],f:[B1,B2,B3,B4],caps:[[3.84,"You're seventeen",4.34],[4.34,'and your new job',5.62],[5.62,'makes your teeth',6.18],[6.18,'glow',6.95],[7.09,'Your boss says',7.95],[8.13,'just lick',8.62],[8.62,'the brush',9.6]]},
C:{hook:3,after:'sun',t:[-20.27,63.42],lonOff:0,id:'352',q:['Which life do you get','this time?'],name:['ICELAND','The Westman Islands'],nc:'#ffe04a',t2:2.82,c:[4.2,6.15,7.0,8.02],f:[C1,C2,C3,C4],
 caps:[[4.29,"You're seven",4.7],[4.7,'and your mom',5.5],[5.5,'asks you to',6.2],[6.2,'throw a baby bird',7.08],[7.08,'off a cliff',7.95],[8.06,"Because that's",8.62],[8.62,'how you save it',9.7]]}};
let D=ALL[Q];
window.draw=t=>{const c=X;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;t=Math.round(t*30+1e-4)/30;c.imageSmoothingQuality='high';
  let i=-1;D.c.forEach((q,k)=>{if(t>=q-1e-3)i=k;});if(i<0)hook(c,t);else D.f[i](c,t,t-D.c[i]);caption(c,t);};
window.ready=async()=>{for(const [n,f] of [[F1,'PatrickHand-Regular.ttf'],[F2,'EBGaramond-Bold.ttf']]){const q=new FontFace(n,`url(fonts/${f})`);await q.load();document.fonts.add(q);}
  const w=window.WORLD;LAND=topojson.feature(w,w.objects.land||w.objects.countries);BORD=topojson.mesh(w,w.objects.countries,(a,b)=>a!==b);TGT=topojson.feature(w,w.objects.countries).features.find(d=>d.id===D.id);};
