const cv=document.getElementById('c'),X=cv.getContext('2d');
const F_HOOK='PatrickHand',F_CAP='EBGaramondB';
const CUT={C:4,C2:4.866,D:5.95,E:6.76,F:8,G:9.066};
// ---- captions --------------------------------------------------------------------
const CAPS=[[4.02,"You're seven",4.62],[4.94,"and your mom",5.42],[5.42,"asks you to",6.06],[6.06,"tie a face",6.58],[6.58,"to the back of",7.18],[7.18,"your dad's head",7.94],[8.0,"Because the tiger",8.68],[8.68,"attacks",9.066],[9.066,"from behind",9.9]];
function caption(c,t){for(const [a,s,b] of CAPS)if(t>=a-.017&&t<b-.017){const k=[.88,.926,.98,1][Math.min(3,Math.floor((t-a+.017)*30+.01))];let z=108;for(;;){c.font=`${z}px ${F_CAP}`;if(c.measureText(s).width<=900)break;z-=4;}
  c.save();c.translate(540,1190.6);c.scale(k,k);c.textAlign='center';c.lineJoin='round';c.lineWidth=z*.111;c.strokeStyle='#120f12';c.shadowColor='rgba(0,0,0,.85)';c.shadowBlur=28;c.shadowOffsetY=5;c.strokeText(s,0,0);c.shadowColor='transparent';c.fillStyle='#fbf9f7';c.fillText(s,0,0);c.restore();}}
// ---- A/B globe -------------------------------------------------------------------
const R=430,TLON=88.9,TLAT=21.9,HIT=67,STOP=59;let land,borders,india;
const proj=d3.geoOrthographic().scale(R).translate([0,0]).clipAngle(90).precision(.6);
const STARS=[[788,368],[779,411],[841,426],[24,426],[609,1446],[810,1461],[897,1468],[810,1541],[115,1548],[43,1619],[529,1685],[425,1706],[352,1757],[16,1779],[690,1779],[978,1781],[153,1815],[1025,1820],[25,1908],[287,1909],[70,60],[1010,90],[1046,250],[42,240],[968,392],[215,372],[655,352],[1052,1500],[250,1500],[720,1640]];
const DEV=[6.2,6.2,4.6,-.8,-3.8,-2.9,0,1.4,.7,-.8,-.4,.3,.6,.2,-.5,-.9,-.5,.3,.7,.4,-.1,-.4,-.2,0,.1,.2,.3];
const SHK=[[0,0],[5,10],[-8,8],[-7,11],[9,11],[8,11],[8,13],[11,10],[-5,-5],[-8,-5],[-9,-5],[0,-5],[-9,11],[-10,10],[9,10],[7,9],[4,9],[0,9],[2,8],[-4,7],[-6,3],[-7,3],[-2,3],[4,3],[6,5],[3,4],[1,3],[0,3],[-1,3],[0,2],[1,1]];
const TPOP=[.87,1.24,1.29,1.19,1.09,1.075,1.075,1.067,1.046,1.023,1.009,1.009,1.02,1.02,1.014,1.002];
/* own pointer: leaf-shaped spear blade, brass collar, lacquered knob. origin = tip */
function pointer(c,dev){c.save();c.rotate(dev+4.5*DEG);const o=10,K='#14101a';
  shp(c,'M0 0 C-14 -40 -42 -96 -40 -150 C-38 -192 -20 -214 -17 -244 L17 -244 C20 -214 38 -192 40 -150 C42 -96 14 -40 0 0Z','#f8f4e2',o,[['M2 4 L2 -260 L60 -260 L60 0Z','#c3b08e']],K);ln(c,'M0 -34 L0 -8',9,K);
  shp(c,'M-15 -262 h30 v-52 h-30z','#8c3527',o,[['M3 -262 h20 v-60 h-20z','#5f221b']],K);
  shp(c,'M-29 -272 Q0 -262 29 -272 L27 -242 Q0 -232 -27 -242Z','#d9a441',o,[['M6 -280 h40 v60 h-40z','#9c6f28']],K);
  shp(c,'M0 -392 C26 -392 38 -372 36 -352 C34 -330 20 -314 0 -314 C-20 -314 -34 -330 -36 -352 C-38 -372 -26 -392 0 -392Z','#a53d2b',o,[['M8 -400 L16 -300 L60 -300 L60 -400Z','#6f281e']],K);c.restore();}
function globe(c,t){const f=t*30,hit=f>=HIT-.01,h=f-HIT,hi=Math.floor(h+.01);
  c.fillStyle=hit?'#171312':'#1c2335';c.fillRect(0,0,1080,1920);
  STARS.forEach(([x,y],i)=>{c.fillStyle=`rgba(255,255,255,${.16+.26*rnd(i)*(.75+.25*Math.sin(t*2+i))})`;c.beginPath();c.arc(x,y,1.6+1.5*rnd(i+40),0,7);c.fill();});
  const s=hit?1.155+.00049*h-.111*Math.exp(-h/8.6):1+.06*f/HIT*.72,sh=hit?(SHK[hi]||[0,0]):[0,0];
  const rem=590*Math.pow(Math.max(0,1-f/STOP),2.6),lon=TLON+rem,lat=TLAT-10+10*Math.sin(rem/590*7);
  proj.rotate([-lon,-lat]);const gp=d3.geoPath(proj,c);
  c.save();c.translate(540+sh[0],960+sh[1]);c.scale(s,s);
  c.fillStyle=hit?'#2a1a1b':'#2e3e62';c.beginPath();c.arc(0,0,473,0,7);c.fill();
  c.save();c.beginPath();c.arc(0,0,R,0,7);c.clip();
  c.fillStyle=hit?rgrad(c,-80,-105,560,[[0,'#383234'],[.5,'#262223'],[1,'#1a181a']]):rgrad(c,-80,-105,540,[[0,'#5b87b2'],[.139,'#567aa4'],[.25,'#4f7097'],[.361,'#47648b'],[.472,'#3e577a'],[.583,'#384e71'],[.694,'#304465'],[.806,'#293959'],[.917,'#24314f'],[1,'#202a48']]);
  c.fillRect(-R,-R,2*R,2*R);c.lineJoin='round';
  c.beginPath();gp(land);c.fillStyle=hit?'#6a6462':'#a4a072';c.fill();c.strokeStyle='#14121c';c.lineWidth=5.5;c.stroke();
  if(f>=45){c.beginPath();gp(borders);c.lineWidth=4.5;c.stroke();}
  c.fillStyle=hit?'rgba(14,10,22,.36)':'rgba(16,14,34,.42)';c.fill(pth('M120 -413 L250 -172 L190 0 L237 172 L63 425 L63 440 L430 440 L430 -440 L120 -440Z'));
  const T=proj([TLON,TLAT])||[0,0];
  if(hit){c.beginPath();gp(india);c.fillStyle='#f24b27';c.fill();
    c.fillStyle=rgrad(c,T[0],T[1],260,[[0,'rgba(255,75,50,.92)'],[.08,'rgba(255,75,50,.92)'],[.385,'rgba(255,75,50,.6)'],[.577,'rgba(255,75,50,.38)'],[.77,'rgba(255,75,50,.19)'],[1,'rgba(255,75,50,0)']]);c.fillRect(-R,-R,2*R,2*R);
    c.beginPath();gp(india);c.fillStyle='#f24b27';c.fill();c.lineWidth=6.5;c.strokeStyle='#14100f';c.stroke();}
  c.restore();
  c.beginPath();c.arc(0,0,R,0,7);c.lineWidth=15;c.strokeStyle=hit?'#130f12':'#11111c';c.stroke();
  if(hit)for(let i=0;i<3;i++){const p=((h/43+i/3)%1+1)%1;c.beginPath();c.arc(T[0],T[1],40+300*p,0,7);c.lineWidth=8;c.strokeStyle=`rgba(255,184,160,${Math.min(.95,1.2*(1-p))})`;c.stroke();}
  c.save();if(hit){c.translate(T[0],T[1]);pointer(c,(DEV[hi]||0)*DEG);}else{c.translate(14.5,-226);pointer(c,.089*Math.max(0,1-f/STOP)*Math.sin(.8665*f));}c.restore();
  c.restore();
  const txt=(s,z,y,fill,lw,k=1)=>{c.save();c.translate(540,y);c.scale(k,k);c.font=`${z}px ${F_HOOK}`;c.textAlign='center';c.lineJoin='round';c.lineWidth=lw;c.strokeStyle='#100f16';c.shadowColor='rgba(0,0,0,.75)';c.shadowBlur=12;c.strokeText(s,0,0);c.shadowColor='transparent';c.fillStyle=fill;c.fillText(s,0,0);c.restore();};
  if(!hit){txt('Where do you wake up',108,189.4,'#ebeaeb',13);txt('this time?',108,305.6,'#eba13f',12);}
  else{const a=Math.floor(f-75+.01),b=(f-89.5)/9;if(a>=0)txt('INDIA',216,285.5,'#ebeaeb',8,TPOP[a]||1);if(b>0)txt('The Sundarbans',120,420,'#eb8038',8,outBack(b));
    const w=Math.min(1,1.2*Math.exp(-h/3));if(w>.02){c.fillStyle=`rgba(255,255,255,${w})`;c.fillRect(0,0,1080,1920);}}
  vig2(c,.6);}
function vig2(c,a){c.save();c.translate(540,875);c.scale(1/1.1,1);c.fillStyle=rgrad(c,0,0,1160,[[0,'rgba(0,0,0,0)'],[.47,'rgba(0,0,0,0)'],[1,`rgba(0,0,0,${a})`]]);c.fillRect(-660,-900,1320,2000);c.restore();}
// ---- timing helpers ----------------------------------------------------------------
const blink=(t,first)=>{const f=Math.floor((t-first)*30+.01);return f<0||f>3?0:[.55,1,1,.55][f];};
const talk=T=>{const o=Math.abs(Math.sin(12*T));return o<.12?0:o;};
// ---- C ------------------------------------------------------------------------------
function village(c,P,lay){sky(c,P,865);treeline(c,P,800,3,120);river(c,P,798,868);boat(c,P,lay.boat,836,.62);ground(c,P,866,5);
  mangrove(c,P,lay.tree,760,lay.ts||1.0,1,4);if(lay.tree2)mangrove(c,P,lay.tree2,790,.8,-1,9);if(lay.hut)hut(c,P,lay.hut,lay.hy||900,lay.hs||1.35);
  reeds(c,lay.reed,1010,7,190,.7,[P.leaf,P.leafS,P.leafH],6,4,0,22);}
const BOY={age:'child',skin:'brown',hair:'fringe',mouth:'closed',clothes:{type:'crew',color:'#2f6a78',trim:'#d9a441'}};
function sceneC1(c,t){cam(c,1+.06*(t-CUT.C),c=>{cached(c,'C1',q=>village(q,DAY,{boat:330,tree:70,ts:1.15,hut:960,hs:1.25,hy:930,reed:120}));
  drawFace(c,{...BOY,x:540,y:770,W:590,look:[0,0],blink:blink(t,4.5)});});vignette(c,.62);}
function sceneC(c,t){const T=t-CUT.C2;cam(c,1+.055*T,c=>{
  cached(c,'C',q=>village(q,DAY,{boat:560,tree:90,hut:895,hs:1.02,hy:845,reed:30}));
  const sp=t>4.92&&t<6,o=sp?talk(t):0;
  drawMum(c,{x:365,y:662,W:468,f:{tilt:sp?2*DEG*Math.sin(3*(t-4.92)):0,look:[.8,.5],mouth:o?'talk':'closed',open:o*.45,blink:blink(t,5.55),brow:[-22,-6]}});
  drawFace(c,{...BOY,x:800,y:900,W:352,look:[-.95,-.6],brow:[-26,-6],wide:.78});
  if(t>5.0)mumHand(c,540,1560+520*(1-outBack(seg(t,5.0,5.3)))-14*Math.sin((t-5.3)*6.7)*seg(t,5.3,5.5));
 });vignette(c,.62);}
function mumHand(c,x,y){c.save();c.translate(x,y);c.rotate(.05);c.translate(-x,-y);drawHand(c,{x,y,scale:282,pose:'point',skin:'brown',arm:1700,sleeve:{color:SARI.bl,at:1010}});
  at(c,x,y,.282,0,c=>{for(const [d,f,g] of [[470,'#f1e9d8','#b9ab97'],[545,'#b8301f','#7c2016'],[620,'#f1e9d8','#b9ab97']])shp(c,`M-168 ${d-30} Q70 ${d+34} 312 ${d-30} L316 ${d+34} Q70 ${d+100} -170 ${d+34}Z`,f,26,[[`M190 ${d-80} L160 ${d+140} L400 ${d+140} L400 ${d-80}Z`,g]]);});c.restore();}
// ---- D ------------------------------------------------------------------------------
function roomBG(c){c.fillStyle=vgrad(c,-140,1240,[[0,'#8f6840'],[.55,'#bd8f5c'],[1,'#a67a4b']]);c.fillRect(-80,-140,1240,1400);
  for(let i=0;i<26;i++){const x=-60+rnd(i+3)*1150,y=-60+rnd(i*7+1)*1220,w=90+rnd(i)*90;ln(c,`M${x} ${y} q${w/2} ${-34} ${w} 0`,4,'#5d3f25',.22);}
  ln(c,'M120 210 l34 60 l-22 44 l30 52 M960 700 l-40 40 l16 50 l-34 40 M900 160 l26 50 l-14 40',5,OUT,.5);
  c.fillStyle=rgrad(c,540,740,620,[[0,'rgba(255,226,160,.42)'],[1,'rgba(255,226,160,0)']]);c.fillRect(-80,-140,1240,1400);
  c.fillStyle='#e9dcc0';c.globalAlpha=.6;for(let i=0;i<13;i++){const x=-60+i*100;c.fill(pth(`M${x} 1196 l26 -34 l26 34 l-26 34z`));c.beginPath();c.arc(x+76,1196,9,0,7);c.fill();}c.globalAlpha=1;
  c.fillStyle=vgrad(c,1250,2060,[[0,'#6d8577'],[.35,'#3c5a53'],[1,'#172120']]);c.fillRect(-80,1250,1240,900);c.fillStyle='#7d5c3c';c.fillRect(-80,1246,1240,34);ln(c,'M-90 1246 H1170 M-90 1280 H1170',9,OUT);}
function handPair(c,x,y,dx,dy,s,arm,layer,sl,r=.16,q=980){for(const k of [-1,1])holdHand(c,{x:x+k*dx,y:y+dy,scale:s,flip:k>0,rot:k*-r,arm,sleeve:sl,at:q},layer);}
function sceneD(c,t){const T=t-CUT.D;cam(c,1+.07*T,c=>{cached(c,'D',roomBG);
  const fl=seg(t,6.2,6.38),a=Math.cos(Math.PI*smooth(fl)),front=a<0,sx=Math.max(.06,Math.abs(a)),pop=t>6.3?1+.10*Math.sin(Math.PI*seg(t,6.3,6.5)):1,yy=740+300*(1-outBack(seg(t+.034,5.95,6.2)));
  const W=540*pop,dx=mixn(110,250,sx)*(.9+.1*pop);
  handPair(c,540,yy,dx,400,330,3200,'back','#2f6a78');
  for(const k of [-1,1]){const x=540+k*446*W/1000*sx,y=yy+30*W/1000,sw=18*Math.sin(5*t+k);cord(c,`M${x} ${y} C${x+k*90} ${y-60} ${x+k*150} ${y+60} ${x+k*130+sw} ${y+190} S${x+k*170+sw} ${y+330} ${x+k*140+sw} ${y+400}`,9);}
  at(c,540,yy,[W/1000*sx,W/1000],0,c=>front?drawMask(c,{look:[0,0],R:80}):drawMaskBack(c));
  handPair(c,540,yy,dx,400,330,3200,'front');
 });vignette(c,.62);}
// ---- E : bare back of the head first, then the mask is brought in and tied ---------------
function sceneE(c,t){const T=t-CUT.E,A=7.15,land=7.36;cam(c,1+.07*T,c=>{
  cached(c,'E',q=>village(q,DAY,{boat:900,tree:960,ts:1.15,tree2:80,reed:60}));
  const hx=540,hy=690,W=570,k=t>land?12*Math.exp(-(t-land)*9)*Math.sin((t-land)*34):0;
  at(c,hx,hy+k*.5,W/1000,0,c=>dadBack(c));
  if(t<A)return;
  const p=outCubic(seg(t,A,land)),mW=mixn(440,268,p),mx=hx+mixn(70,4,p),my=mixn(1500,682,p)+k,rot=mixn(.34,.10,p),w=mW/1000;
  const off=smooth(seg(t,7.52,7.84)),hdx=mW*.47+off*170,hdy=mW*.74+off*950,hs=mixn(270,200,p),tg=seg(t,7.42,7.58);
  if(off<1)handPair(c,mx,my,hdx,hdy,hs,6500,'back','#2f6a78',.36,1500);
  if(p>.6)at(c,mx+20,my+30,w*1.1,rot,c=>{c.fillStyle=`rgba(6,2,8,${.5*seg(p,.6,1)})`;c.fill(pth(MASK_D));});
  const ca=Math.cos(rot),sa=Math.sin(rot);
  for(const s of [-1,1]){const lx=s*446*w,ly=30*w,x=mx+lx*ca-ly*sa,y=my+lx*sa+ly*ca;if(tg<=0)cord(c,`M${x} ${y} C${x+s*60} ${y+40} ${x+s*76} ${y+120} ${x+s*(56+10*Math.sin(9*t+s))} ${y+210}`,11);
    else{const q=clamp(outBack(tg)),ex=hx+s*292,ey=hy-40,v=t>7.55?7*Math.exp(-(t-7.55)*12)*Math.sin(t*90):0;cord(c,`M${x} ${y} Q${mixn(x,ex,.5)} ${mixn(y,ey,.5)+40*(1-q)+v-10} ${mixn(x,ex,q)} ${mixn(y+120*(1-q),ey,q)}`,11);}}
  at(c,mx,my,w,rot,c=>drawMask(c,{look:[0,0],R:80,lw:42}));
  if(off<1)handPair(c,mx,my,hdx,hdy,hs,6500,'front',0,.36,1500);
 });vignette(c,.62);}
// ---- F ------------------------------------------------------------------------------
function jungleBG(c,P){sky(c,P,980);c.fillStyle=rgrad(c,540,760,700,[[0,'rgba(255,150,70,.55)'],[1,'rgba(255,120,50,0)']]);c.fillRect(-80,-140,1240,1300);treeline(c,P,930,7,230);river(c,P,928,1000);ground(c,P,998,9);
  mangrove(c,P,60,900,1.75,1,2);mangrove(c,P,1040,900,1.75,-1,6);}
function sceneF(c,t){const T=t-CUT.F,sn=smooth(seg(t,8.66,8.76)),shk=t>8.68?Math.exp(-(t-8.68)*7):0,n=Math.floor(t*15);
  cam(c,1+.10*T+.10*outCubic(seg(t,8.66,8.8)),c=>{cached(c,'F',q=>jungleBG(q,DUSK));
  const e=smooth(seg(t,8.0,8.42)),lit=smooth(seg(t,8.30,8.46)),gl=t<8.34?.62+.1*Math.sin(t*9):t<8.4?.85:1;
  reeds(c,540,1500,15,1000,1.15,['#26261f','#1b1c19'],8,21,.02*Math.sin(3*t),76);
  at(c,540,mixn(790,700,e),mixn(.60,.70,e),1.2*DEG*Math.sin(3*T),c=>drawTiger(c,{lit:.27+.67*lit,glow:gl,open:sn,R:mixn(60,44,sn)}));
  shp(c,'M-120 1440 Q140 1380 330 1420 Q600 1470 820 1410 Q1000 1370 1200 1430 L1200 2200 L-120 2200Z','#191812',9,[['M-120 1500 Q200 1430 420 1500 L300 2200 L-120 2200Z','#22211a']],OUT);
  const q=e*300;for(const s of [-1,1]){c.save();c.translate(540,0);c.scale(s,1);c.translate(q,0);reeds(c,300,1980,9,980,.5,['#454a35','#2c2f24','#383c2c'],9,33+s,.12+.02*Math.sin(3*t+s),84);reeds(c,520,1500,6,600,.7,['#24261e','#2f3226'],9,50+s,-.02+.03*Math.sin(2.4*t+s),64);c.restore();}
  reeds(c,540,2120,11,620,.9,['#2c2f23','#1f211a'],9,77,.02*Math.sin(3.4*t),92);
 },shk*22*(rnd(n)-.5)*2,shk*22*(rnd(n+9)-.5)*2,shk*.03*(rnd(n+4)-.5));vignette(c,1);}
// ---- G : side view. dad looks left, the face on the back of his head looks right at the tiger ---
function creekBG(c,P){sky(c,P,800);c.fillStyle=rgrad(c,560,620,680,[[0,'rgba(255,170,90,.6)'],[1,'rgba(255,120,50,0)']]);c.fillRect(-80,-140,1240,1000);
  treeline(c,P,800,11,150);c.fillStyle=vgrad(c,798,2060,[[0,'#8a4a34'],[.35,'#5e3329'],[1,'#1c1214']]);c.fillRect(-90,798,1260,1300);ln(c,'M-90 800 H1170',9,OUT);
  for(let i=0;i<30;i++){const y=830+rnd(i+3)*900,x=-60+rnd(i*5+1)*1100,w=60+rnd(i+9)*150;ln(c,`M${x} ${y} q${w/4} -7 ${w/2} 0 t${w/2} 0`,5,P.glint,.4);}
  mangrove(c,P,1030,770,1.45,-1,15);
  shp(c,'M520 1230 C600 1130 760 1100 1170 1080 L1170 2100 L430 2100 C430 1700 470 1330 520 1230Z','#3b2a21',9,[['M700 1300 L620 1500 L640 2100 L1170 2100 L1170 1240Z','#291c18']],OUT);}
function sceneG(c,t){const T=t-CUT.G,b=t>=9.399,pn=b?.05*outCubic(seg(t,9.4,9.52)):0;
  cam(c,1+.08*T+pn,c=>{cached(c,'G',q=>creekBG(q,DUSK));
  c.translate(0,-50);
  const cr=1-outCubic(seg(t,CUT.G,9.4)),st=b?0:1,sw=b?.004*Math.sin(3*t):.03*Math.sin(9*t);
  // tiger, low in the reeds
  reeds(c,900,1330,9,520,.5,['#3a3728','#2c2b22','#4a4430'],8,61,sw,40);
  c.save();c.translate(812+190*cr,880+st*9*Math.sin(t*16));c.scale(.43,.43);tigerBody(c);c.rotate(-.10);drawTiger(c,{lit:.94,glow:1,look:[-.8,-.75],R:b?34:50});c.restore();
  reeds(c,840,1640,11,520,.5,['#4a4430','#2f2d22','#3b3828'],9,5,sw,50);
  // dad
  const bob=4*Math.sin(2*t);
  at(c,322,545+bob,.43,0,c=>{dadSide(c,{blink:0});
    ln(c,'M470 -120 C300 -210 40 -260 -180 -290 C-300 -300 -400 -290 -474 -262',44,INK);ln(c,'M470 -120 C300 -210 40 -260 -180 -290 C-300 -300 -400 -290 -474 -262',24,'#d9c79c');
    at(c,540,-110,.72,.05,c=>maskSide(c,{look:b?[.8,1.05]:[.3,-.1]}));});
  shp(c,'M745 1530 Q820 1505 900 1540 Q1040 1500 1200 1530 L1200 2200 L745 2200Z','#1b1611',9,[['M700 1580 Q820 1540 940 1590 L860 2200 L700 2200Z','#251e17']],OUT);c.fillStyle='#2a1715';c.fillRect(-120,1760,900,500);for(let i=0;i<7;i++)ln(c,`M${-40+i*120} ${1890+rnd(i)*60} q30 -8 60 0 t60 0`,5,'#a0573a',.6);
  // boat side and pole
  shp(c,'M-140 1556 Q300 1650 660 1560 Q760 1530 836 1452 L884 1476 Q850 1680 690 1790 Q480 1890 -140 1870Z','#75593f',18,[['M-140 1710 Q320 1790 640 1700 Q790 1650 890 1480 L900 1900 L-140 1900Z','#49372d'],['M-140 1550 Q300 1640 520 1604 L500 1640 Q280 1680 -140 1610Z','#93734f']],OUT);ln(c,'M-140 1622 Q310 1712 668 1618 Q780 1586 862 1500',11,INK);ln(c,'M-140 1740 Q310 1820 640 1726',8,INK,.8);for(const [x,y] of [[60,1690],[250,1712],[440,1706],[610,1674]])ln(c,`M${x} ${y} v3`,13,INK);
  reeds(c,980,2080,8,620,.6,['#17150f','#1f1d15'],9,91,sw*.6,74);
 });vignette(c,.9);}

window.draw=t=>{const c=X;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;t=Math.round(t*30+1e-4)/30;const e=1e-3;
  if(t<CUT.C-e)globe(c,t);else if(t<CUT.C2-e)sceneC1(c,t);else if(t<CUT.D-e)sceneC(c,t);else if(t<CUT.E-e)sceneD(c,t);else if(t<CUT.F-e)sceneE(c,t);else if(t<CUT.G-e)sceneF(c,t);else sceneG(c,t);
  caption(c,t);};
window.ready=async()=>{for(const [n,f] of [[F_HOOK,'PatrickHand-Regular.ttf'],[F_CAP,'EBGaramond-Bold.ttf']]){const q=new FontFace(n,`url(fonts/${f})`);await q.load();document.fonts.add(q);}
  land=topojson.feature(W110,W110.objects.land);borders=topojson.mesh(W110,W110.objects.countries,(a,b)=>a!==b);india=topojson.feature(W110,W110.objects.countries).features.find(d=>d.id==='356');
  for(const q of [4.1,5,6,6.9,8.2,9.3])draw(q);};
