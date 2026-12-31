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
const HIT=4.12,STOP=3.78,GX=540,GY=1030,R=409;let LAND,BORD,TGT;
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
  const spin=Math.pow(Math.max(0,1-t/STOP),2)*800,wob=!hit&&t>STOP?Math.sin((t-STOP)*40)*Math.exp(-(t-STOP)*14)*1.2:0;
  const lon=D.t[0]+D.lonOff+spin+wob,lat=D.t[1]-30.9-(H==2?14*Math.sin(Math.min(1,t/STOP)*Math.PI):0);
  proj.rotate([-lon,-lat]);const gp=d3.geoPath(proj,c),T=hit?proj(D.t):[0,-R*Math.sin(30.9*DEG)];
  let z=hit?1.03+.03*h+.09*Math.exp(-h/.22):1+.011*t,zx=0,zy=0;if(H==2&&hit){const q=smooth(h/1.5);z+=q*.85;zx=-T[0]*q*.9;zy=190*q;}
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
  const v=clamp(Math.abs(spin)/700);if(v>.04)for(let i=0;i<16;i++){const y=-360+i*47+rnd(i)*18,w=Math.sqrt(Math.max(0,R*R-y*y)),q=((t*(H==3?-2.2:2.2)*(1+rnd(i+4))+rnd(i+8))%1+1)%1;ln(c,`M${-w+q*2*w-90} ${y} q90 -10 180 0`,5+5*rnd(i+2),'#eaf4ff',v*.34);}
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
  else{const a=(t-4.36)/.2,b=(t-D.t2)/.2;if(a>0)tx(c,D.name[0],372,D.nz||208,'#f4efe4',outBack(a),20);if(b>0)tx(c,D.name[1],505,108,D.nc,outBack(b));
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
const BOYA={age:'child',skin:'wan',hair:'fringe',hairColor:'ginger',clothes:{type:'collar',color:'#56664f',trim:'#a79c8f'}};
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
  {const k=['#8a6544','#a5402f','#c22a22'][n],e=['#5a402b','#6a2a20','#7f1a19'][n];mom(c,540,1700,1.35,t,{shoe:k,sh:e});}});VG(c,.62+.2*dk);tx(c,'DAY '+(n+1),330,190,'#f0503a',outBack(clamp(u/.22)),20);}
function A4(c,t,T){cam(c,1+.09*T,c=>{cached(c,'std',q=>street(q,1));for(const [x,y,s,f,k] of [[110,1330,.95,1.2,1],[985,1330,.95,2.6,0],[330,1180,.6,4,0],[800,1180,.6,.4,1]])dancer(c,x,y,s,t*7+f,{skirt:k,col:'#0f0c12',eyes:'#efe9da'});
  drawFace(c,{...BOYA,x:540,y:770,W:580,look:[.9*Math.sin(Math.min(1,T*1.6)*3.14)*(T<.63?-1:0),0],wide:1,iris:62,brow:[-42,-6],blink:blink(t,9.35),bags:1,sweat:2});});VG(c,.95);}
