// ---- helpers ------------------------------------------------------------------
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),smooth=p=>{p=clamp(p);return p*p*(3-2*p)},outCubic=p=>1-Math.pow(1-clamp(p),3),
 inCubic=p=>Math.pow(clamp(p),3),outBack=p=>{p=clamp(p);const c=1.70158;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)},mixn=(a,b,t)=>a+(b-a)*t,
 rnd=n=>{const s=Math.sin(n*127.1)*43758.5453;return s-Math.floor(s)},seg=(t,a,b)=>clamp((t-a)/(b-a));
const OUT='#120f14',DEG=Math.PI/180;
const PC={};const pth=d=>PC[d]||(PC[d]=new Path2D(d));
/* shape: d = svg path, fill, lw outline (0 none), shades = [[d,color],...] clipped inside, painted AFTER the outline like the reference */
function shp(c,d,fill,lw=0,shades=null,col=INK){const p=typeof d==='string'?pth(d):d;
  c.lineJoin='round';c.lineCap='round';
  if(fill){c.fillStyle=fill;c.fill(p);}
  if(shades){c.save();c.clip(p);for(const [q,f] of shades){c.fillStyle=f;c.fill(typeof q==='string'?pth(q):q);}c.restore();}
  if(lw){c.lineWidth=lw;c.strokeStyle=col;c.stroke(p);}}
function ln(c,d,w,col=INK,al=1){c.save();c.globalAlpha*=al;c.lineCap='round';c.lineJoin='round';c.lineWidth=w;c.strokeStyle=col;c.stroke(pth(d));c.restore();}
/* group of limbs with one merged outline */
function limbs(c,L,fill,o){c.lineCap='round';c.lineJoin='round';for(const [d,w] of L){c.lineWidth=w+o*2;c.strokeStyle=OUT;c.stroke(pth(d));}for(const [d,w] of L){c.lineWidth=w;c.strokeStyle=fill;c.stroke(pth(d));}}
function at(c,x,y,s,r,f){c.save();c.translate(x,y);if(r)c.rotate(r);c.scale(Array.isArray(s)?s[0]:s,Array.isArray(s)?s[1]:s);f(c);c.restore();}
function cam(c,z,f,x=0,y=0,r=0){c.save();c.translate(540,960);c.scale(z,z);if(r)c.rotate(r);c.translate(-540+x,-960+y);f(c);c.restore();}
function vgrad(c,y0,y1,st){const g=c.createLinearGradient(0,y0,0,y1);st.forEach(([p,k])=>g.addColorStop(p,k));return g;}
function rgrad(c,x,y,r,st){const g=c.createRadialGradient(x,y,0,x,y,r);st.forEach(([p,k])=>g.addColorStop(p,k));return g;}
const CACHE={};
/* static picture cached at 1.16x so the push-in stays sharp; covers x/y -80..1160/-140..2060 */
function cached(c,key,f){const K=1.16,X=80,Y=140;let o=CACHE[key];if(!o){o=CACHE[key]=document.createElement('canvas');o.width=Math.ceil((1080+2*X)*K);o.height=Math.ceil((1920+2*Y)*K);const q=o.getContext('2d');q.scale(K,K);q.translate(X,Y);f(q);}
  c.drawImage(o,-X,-Y,1080+2*X,1920+2*Y);}
function vignette(c,k=.65){c.save();c.translate(540,900);c.scale(1.15,1.6);let g=c.createRadialGradient(0,0,280,0,0,820);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${.55*k})`);
  c.fillStyle=g;c.fillRect(-480,-570,960,1220);c.restore();g=c.createLinearGradient(0,1500,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,0,0,${.4*k})`);c.fillStyle=g;c.fillRect(0,1500,1080,420);}

// ---- scenery -------------------------------------------------------------------
const DAY={sky:[[0,'#66706d'],[.55,'#9a9c89'],[1,'#c2b795']],cloud:'rgba(235,228,200,.16)',far:'#5f7463',farS:'#4a5c50',river:'#6f8f8b',river2:'#5b7a78',glint:'#a9bdb0',
 leaf:'#587048',leafH:'#7a8f56',leafS:'#3c4f38',bark:'#6b5342',ground:[[0,'#a07c52'],[.5,'#84623f'],[1,'#4b382a']],wall:'#b98a5a',wallS:'#805b3d',wallH:'#d2a573',thatch:'#a98d54',thatchS:'#73603b',thatchH:'#c9ae70',door:'#3f6b6c',doorS:'#2c4c4f'};
const DUSK={sky:[[0,'#2b1a1c'],[.5,'#753b2f'],[1,'#c96f3c']],cloud:'rgba(255,190,120,.13)',far:'#3b2626',farS:'#2a1b1e',river:'#8a4a34',river2:'#5e3329',glint:'#e39a58',
 leaf:'#2f3026',leafH:'#4a4630',leafS:'#1e1e1c',bark:'#33241f',ground:[[0,'#4e3529'],[.5,'#35261f'],[1,'#171213']],wall:'#6b4632',wallS:'#432c23',wallH:'#835a3e',thatch:'#5a452c',thatchS:'#3a2c20',thatchH:'#77603a',door:'#29393a',doorS:'#1c2829'};
function sky(c,P,hz){c.fillStyle=vgrad(c,-140,hz,P.sky);c.fillRect(-80,-140,1240,hz+150);
  for(const [x,y,w] of [[120,150,520],[640,240,560],[-60,330,420],[560,95,300],[300,430,640]]){c.fillStyle=P.cloud;c.fill(pth(`M${x} ${y} q${w*.3} -26 ${w*.55} -8 q${w*.25} -10 ${w*.45} 8 q-${w*.3} 14 -${w*.6} 10 q-${w*.25} 4 -${w*.4} -10z`));}}
function treeline(c,P,y,seed=1,h=90){ // distant mangrove wall, angular lobes
  let d=`M-90 ${y+6} L-90 ${y-h*.6}`;let x=-90,i=0;while(x<1170){const w=70+rnd(seed+i)*80,k=h*(.55+rnd(seed*3+i)*.6);d+=` Q${x+w*.12} ${y-k} ${x+w*.45} ${y-k-6} Q${x+w*.92} ${y-k+2} ${x+w} ${y-h*.42}`;x+=w;i++;}d+=` L1170 ${y+6}Z`;
  shp(c,d,P.far,8,null,OUT);c.save();c.clip(pth(d));c.fillStyle=P.farS;for(let q=0;q<16;q++){const a=-70+q*82+rnd(seed+q*7)*30;c.fill(pth(`M${a} ${y+10} l34 -${h*.75} l40 ${h*.2} l-6 ${h*.6}z`));}
  c.restore();for(let q=0;q<30;q++){const a=-80+q*42+rnd(seed+q)*16;ln(c,`M${a} ${y} q6 -14 12 -18 q8 4 12 18`,4,OUT,.55);}}
function river(c,P,y0,y1){c.fillStyle=vgrad(c,y0,y1,[[0,P.river],[1,P.river2]]);c.fillRect(-90,y0,1260,y1-y0);
  for(let i=0;i<12;i++){const y=y0+12+(y1-y0-22)*rnd(i+3),x=-60+rnd(i*5+1)*1100,w=50+rnd(i+9)*120;ln(c,`M${x} ${y} q${w/4} -5 ${w/2} 0 t${w/2} 0`,4,P.glint,.55);}}
function ground(c,P,y,seed=1,k=1){c.fillStyle=vgrad(c,y,1920,P.ground);c.fillRect(-90,y,1260,2100-y);ln(c,`M-90 ${y} L1170 ${y}`,9,OUT);
  for(let i=0;i<16;i++){const x=-40+rnd(seed+i*3)*1160,yy=y+45+rnd(seed+i*7)*(1850-y);ln(c,`M${x} ${yy} l${40+rnd(i)*34} ${rnd(i+4)*4-2}`,4,OUT,.55);}
  for(let i=0;i<9;i++){const x=-20+rnd(seed+i*11+2)*1100,yy=y+70+rnd(seed+i*13+5)*(1800-y),s=.8+rnd(i+31)*.6;shp(c,`M${x} ${yy} l${14*s} ${-15*s} l${24*s} ${-2*s} l${13*s} ${14*s} l${-17*s} ${11*s} l${-25*s} ${-1*s}z`,'#8b8378',5,[[`M${x+26*s} ${yy-20*s} l30 0 l0 40 l-34 0z`,'#625b54']],OUT);}
  for(let i=0;i<9;i++){const x=rnd(seed+i*17+8)*1080,yy=y+60+rnd(seed+i*19+3)*(1780-y);ln(c,`M${x} ${yy} q-6 -26 -18 -44 M${x+3} ${yy} q0 -34 2 -58 M${x+7} ${yy} q8 -24 22 -40`,6,P.leafS,.6);}}
/* mangrove tree with stilt roots; origin = where trunk meets roots */
function mangrove(c,P,x,y,s,flip=1,seed=1){at(c,x,y,[s*flip,s],0,c=>{const o=9/s*.95;
  limbs(c,[['M4 -10 C-10 -120 26 -230 0 -380',46],['M2 -250 C50 -310 110 -340 150 -420',26],['M4 -200 C-60 -280 -120 -290 -150 -370',26],
   ['M0 -20 C-70 10 -120 70 -136 190',20],['M0 -40 C-40 30 -66 100 -70 200',19],['M4 -10 C0 60 -8 130 -4 205',20],['M4 -40 C50 20 70 100 74 200',19],['M4 -20 C80 0 130 70 150 190',20],['M4 -90 C110 -60 196 40 214 185',16],['M-4 -80 C-110 -50 -186 40 -206 186',16]],P.bark,o);
  ln(c,'M12 -60 C14 -150 30 -240 14 -330',6,OUT,.45);
  const blob=(d,sh,hi)=>shp(c,d,P.leaf,o,[[sh,P.leafS],[hi,P.leafH]],OUT);
  blob('M-330 -350 C-360 -430 -290 -500 -220 -480 C-200 -560 -80 -570 -50 -500 C0 -470 10 -400 -40 -360 C-90 -320 -160 -345 -190 -335 C-240 -300 -310 -310 -330 -350Z','M-200 -300 L-150 -420 L-60 -440 L40 -520 L40 -300Z','M-310 -400 L-250 -470 L-160 -520 L-190 -450 L-250 -420Z');
  blob('M10 -390 C-10 -470 50 -540 120 -530 C160 -590 280 -570 290 -490 C360 -470 360 -370 290 -355 C240 -330 190 -360 160 -350 C100 -325 30 -340 10 -390Z','M150 -320 L200 -420 L280 -440 L300 -560 L380 -560 L380 -320Z','M36 -430 L90 -500 L190 -545 L150 -470 L80 -440Z');
  blob('M-190 -500 C-230 -590 -150 -680 -60 -660 C-20 -730 110 -720 130 -630 C200 -610 200 -510 130 -490 C80 -460 20 -490 -20 -480 C-80 -455 -160 -450 -190 -500Z','M20 -440 L50 -560 L130 -590 L140 -720 L240 -700 L220 -440Z','M-170 -540 L-120 -620 L-10 -680 L-50 -600 L-110 -560Z');
  for(let i=0;i<14;i++){const a=-250+rnd(seed+i)*500,b=-620+Math.abs(a)*.6+rnd(seed+i*3)*110;ln(c,`M${a} ${b} q14 -12 30 -2`,5,OUT,.4);}
 });}
/* Bengali mud hut, curved thatch. origin = ground centre, ~520 wide */
function hut(c,P,x,y,s,lit=0){at(c,x,y,s,0,c=>{const o=9/s;
  shp(c,'M-250 0 L-236 -270 L236 -270 L250 0Z',P.wall,o,[['M90 -290 L130 -120 L112 10 L300 10 L300 -290Z',P.wallS],['M-250 -285 L-90 -285 L-150 -190 L-250 -160Z',P.wallH],['M-270 -268 L270 -268 L270 -214 Q0 -262 -270 -214Z','rgba(30,14,16,.42)']],OUT);
  shp(c,'M-285 26 L-268 -22 L268 -22 L285 26Z',P.wallS,o,[['M-300 -30 L70 -30 L40 40 L-300 40Z',P.wall]],OUT);
  shp(c,'M-54 -22 L-50 -190 L44 -190 L48 -22Z',P.doorS,o*.8,[['M-60 -196 L-4 -196 L-4 0 L-60 0Z',lit?'#f8c655':P.door]],OUT);if(!lit)ln(c,'M-3 -188 L-3 -26 M-28 -186 L-30 -26',4,OUT,.6);
  shp(c,'M112 -176 h62 v58 h-62z','#1b1417',o*.8,null,OUT);ln(c,'M132 -174 v54 M153 -174 v54',5,P.wallH);
  for(let i=0;i<9;i++)if(i<2||i>4){c.fillStyle='rgba(244,236,214,.75)';const a=-212+i*52;c.beginPath();c.moveTo(a,-46);c.lineTo(a+9,-58);c.lineTo(a+18,-46);c.lineTo(a+9,-34);c.fill();}
  ln(c,'M-190 -130 l18 14 l-6 20 l16 12 M200 -80 l-16 14 l6 16',4,OUT,.35);
  shp(c,'M-352 -186 C-262 -262 -196 -372 -118 -478 Q0 -560 118 -478 C196 -372 262 -262 352 -186 L322 -176 L296 -196 L262 -190 L232 -212 L190 -208 L160 -228 L110 -226 L70 -238 L20 -234 L-30 -240 L-80 -230 L-120 -232 L-170 -214 L-206 -214 L-238 -192 L-276 -194 L-312 -174Z',P.thatch,o,
   [['M60 -560 L150 -400 L130 -330 L210 -250 L190 -160 L380 -160 L380 -560Z',P.thatchS],['M-128 -510 L-20 -530 L-90 -420 L-190 -330 L-250 -270Z',P.thatchH]],OUT);
  for(let i=0;i<26;i++){const u=-1+2*(i+.5)/26,q=rnd(i+5),x0=u*(110+q*120),y0=-480+q*140+Math.abs(u)*30;ln(c,`M${x0} ${y0} q${u*20} 34 ${u*46} 62`,4,OUT,.38);}
  ln(c,'M-272 -262 Q0 -330 272 -262',5,OUT,.4);
  shp(c,'M-136 -462 Q0 -552 136 -462 L122 -500 Q0 -594 -122 -500Z',P.thatchS,o*.8,null,OUT);
 });}
function boat(c,P,x,y,s){at(c,x,y,s,0,c=>{shp(c,'M-190 -44 Q-120 -6 0 -4 Q120 -6 190 -48 Q150 34 60 36 L-60 36 Q-150 34 -190 -44Z',P.bark,8,[['M20 -20 L60 50 L220 50 L220 -60Z','rgba(12,2,14,.4)']],OUT);shp(c,'M-66 -6 C-66 -74 66 -74 66 -6Z',P.thatch,8,[['M16 -80 L30 0 L90 0 L90 -80Z',P.thatchS]],OUT);});}
/* reeds / blade leaves: n blades fanned from a base point */
function reeds(c,x,y,n,h,spread,col,o,seed,sway=0,w=30){for(let i=0;i<n;i++){const u=n>1?i/(n-1)*2-1:0,a=u*spread+ (rnd(seed+i)-.5)*.2+sway*(1+.3*rnd(seed+i*2)),H=h*(.7+.45*rnd(seed+i*5)),bx=x+u*w*n*.35,tx=bx+Math.sin(a)*H,ty=y-Math.cos(a)*H,mx=bx+Math.sin(a*.45)*H*.55,my=y-H*.58;
  c.beginPath();c.moveTo(bx-w/2,y);c.quadraticCurveTo(mx-w*.55,my,tx,ty);c.quadraticCurveTo(mx+w*.55,my+w*.2,bx+w/2,y);c.closePath();c.fillStyle=Array.isArray(col)?col[i%col.length]:col;c.fill();if(o){c.lineWidth=o;c.lineJoin='round';c.strokeStyle=OUT;c.stroke();}}}

// ---- mum's sari (head units) ----------------------------------------------------
const SARI={c:'#b5492f',d:'#7f2f22',h:'#d0684a',in:'#5d231d',trim:'#dba545',trimS:'#a4742c',bl:'#3f5a45'};
const SARI_OUT='M0 -1000 C370 -1000 625 -770 655 -400 C675 -90 690 330 660 720 C650 900 700 1000 830 1110 C1010 1270 1080 1700 1110 3600 L-1110 3600 C-1080 1700 -1010 1270 -830 1110 C-700 1000 -650 900 -660 720 C-690 330 -675 -90 -655 -400 C-625 -770 -370 -1000 0 -1000Z';
const SARI_IN='M0 -806 C255 -806 452 -640 494 -350 C530 -80 560 220 530 470 C505 700 455 860 430 1000 C390 1200 270 1390 60 1590 C-130 1440 -330 1240 -400 1010 C-440 860 -505 700 -530 470 C-560 220 -530 -80 -494 -350 C-452 -640 -255 -806 0 -806Z';
const SARI_RING=()=>PC._ring||(PC._ring=new Path2D(SARI_OUT+SARI_IN));
function sariBack(c){shp(c,SARI_OUT,SARI.in,34);}
function sariBody(c,NB){ // blouse + necklace under the opening
  shp(c,'M-430 1240 Q-250 1260 -205 1290 Q0 1460 205 1290 Q250 1260 430 1240 L430 1800 L-430 1800Z',SARI.bl,28,[['M150 1200 L230 1800 L500 1800 L500 1200Z','rgba(12,2,14,.4)']]);
  ln(c,'M-168 1215 Q-20 1440 178 1215',30,INK);ln(c,'M-168 1215 Q-20 1440 178 1215',14,'#dba545');}
function sariFront(c){const R=SARI_RING();
  c.fillStyle=SARI.c;c.fill(R,'evenodd');c.save();c.clip(R,'evenodd');
  for(const [d,f] of [['M250 -1100 L430 -760 L590 -420 L560 100 L600 640 L520 1010 L690 1300 L560 1800 L760 2500 L640 3600 L1300 3600 L1300 -1100Z',SARI.d],['M-60 -1010 L-240 -860 L-420 -700 L-520 -480 L-620 -440 L-700 -900Z',SARI.h],['M-640 760 L-560 1010 L-690 1330 L-840 1290 L-940 1700 L-1200 1800 L-900 1000Z',SARI.h]]){c.fillStyle=f;c.fill(pth(d));}
  c.restore();
  ln(c,SARI_OUT,34,INK);
  // border band follows the opening
  c.save();c.clip(R,'evenodd');ln(c,SARI_IN,150,INK);ln(c,SARI_IN,112,SARI.trim);c.clip(pth('M140 -1100 L330 -560 L440 0 L460 600 L300 1200 L60 1600 L300 1900 L1300 1900 L1300 -1100Z'));ln(c,SARI_IN,112,SARI.trimS);c.restore();
  ln(c,SARI_IN,28,INK);
  // the free end crosses the chest: second border
  ln(c,'M60 1600 C-80 1800 -420 2060 -1160 2150',150,INK);ln(c,'M60 1600 C-80 1800 -420 2060 -1160 2150',98,SARI.trim);
  ln(c,'M-640 -20 Q-612 180 -624 360 M612 -240 Q640 -40 628 160 M-590 1130 Q-690 1290 -720 1500 M-470 1240 Q-560 1420 -580 1640 M470 1230 Q600 1440 640 1700 M330 1420 Q440 1650 470 1950 M170 1660 Q260 1900 280 2250',13,INK);}
function drawMum(c,o){const S={x:380,y:690,W:470,...o};
  at(c,S.x,S.y,S.W/1000,0,c=>{sariBack(c);});
  drawFace(c,{x:S.x,y:S.y,W:S.W,age:'woman',skin:'brown',hair:'none',ears:false,lashes:true,bags:0,wide:.72,clothes:{draw:sariBody},...S.f,front:c=>{
     // hair, pulled back from a centre parting, red sindoor in it
     _parted(c,{fill:'#211c21',line:'#5b5259'},556,-880,520,190);
     ln(c,'M4 -606 L2 -790',30,INK);ln(c,'M4 -612 L2 -800',16,'#b8301f');
     c.fillStyle='#b8301f';c.beginPath();c.arc(-4,-318,33,0,7);c.fill();c.lineWidth=10;c.strokeStyle=INK2;c.stroke();
     for(const s of [-1,1]){shp(c,`M${s*478} 262 l${s*34} 74 l${-s*34} 62 l${-s*34} -62z`,s<0?'#e2ad4a':'#a4742c',14);}
     c.fillStyle='#e2ad4a';c.beginPath();c.arc(-122,254,17,0,7);c.fill();c.lineWidth=9;c.strokeStyle=INK2;c.stroke();}});
  at(c,S.x,S.y,S.W/1000,0,c=>{sariFront(c);});}

// ---- mask (own unit: width 1000, origin between eyes) ------------------------------
const MASK_D='M0 -690 C300 -690 505 -470 505 -90 C505 120 470 290 400 470 C320 670 170 800 0 800 C-170 800 -320 670 -400 470 C-470 290 -505 120 -505 -90 C-505 -470 -300 -690 0 -690Z';
const MK={b:'#eadbc1',h:'#fbf6ea',s:'#b8a48d',s3:'#8d7a69',r:'#b9301f',ch:'#d98262'};
function mEye(c,s,o){at(c,s*225,-40,1,0,c=>{
   const w='M-176 6 C-140 -96 -60 -134 6 -132 C84 -130 146 -76 176 -4 C140 84 66 120 -4 120 C-78 120 -140 82 -176 6Z';
   shp(c,'M-206 14 C-176 -140 -70 -190 6 -188 C100 -186 184 -110 208 -8 C180 120 84 176 -4 174 C-100 174 -176 120 -206 14Z',MK.s);
   shp(c,w,'#fffdf6',0);c.save();c.clip(pth(w));const x=o.look[0]*70,y=-4+o.look[1]*34,R=o.R||84;c.fillStyle='#171013';c.beginPath();c.arc(x,y,R,0,7);c.fill();c.fillStyle='#5a3322';c.beginPath();c.arc(x,y,R*.78,0,7);c.fill();c.fillStyle='#0d0809';c.beginPath();c.arc(x,y,R*.48,0,7);c.fill();c.fillStyle='#fffdf6';c.beginPath();c.arc(x-R*.3,y-R*.32,R*.24,0,7);c.fill();c.restore();
   ln(c,w,24,INK);ln(c,'M-184 4 C-146 -106 -60 -146 6 -144 C88 -142 152 -86 184 -4',38,INK);});}
function drawMask(c,o={}){o={look:[0,0],lw:34,...o};
  // shell thickness, then the painted front
  at(c,24,18,1,0,c=>shp(c,'M0 -752 C330 -752 566 -510 566 -95 C566 130 530 312 452 502 C364 720 194 866 0 866 C-194 866 -364 720 -452 502 C-530 312 -566 130 -566 -95 C-566 -510 -330 -752 0 -752Z','#c4a67c',o.lw,[['M300 -760 L470 -400 L500 100 L380 480 L160 780 L-120 830 L-200 900 L640 900 L640 -760Z','#86694c']]));
  shp(c,MASK_D,MK.b,o.lw*.8);c.save();c.clip(pth(MASK_D));
  for(const [d,f] of [['M-420 -520 L-110 -560 L-170 -330 L-520 -170Z',MK.h],['M-520 150 L-320 230 L-215 430 L-330 640 L-560 500Z',MK.h],['M-110 640 L70 632 L20 740 L-70 742Z',MK.h],
    ['M400 -640 L330 -330 L430 -160 L420 180 L330 380 L200 640 L40 820 L560 820 L560 -640Z',MK.s],['M12 -80 L30 190 L52 280 L120 282 L128 240 L92 160 L78 -70Z',MK.s],['M-46 -120 L16 -116 L26 200 L0 240 L-48 214Z',MK.h]]){c.fillStyle=f;c.fill(pth(d));}
  c.fillStyle=MK.ch;for(const s of [-1,1]){c.globalAlpha=.85;c.beginPath();c.arc(s*330,300,84,0,7);c.fill();}c.globalAlpha=1;
  // painted hair with side parting
  shp(c,'M-560 -120 C-470 -190 -452 -330 -380 -420 C-250 -452 -190 -520 -150 -580 C-40 -470 210 -420 380 -424 C452 -330 470 -190 560 -120 L560 -760 L-560 -760Z','#211c21',26);
  ln(c,'M-60 -640 C90 -560 260 -540 400 -500 M-20 -668 C130 -610 300 -600 430 -560 M-230 -650 C-280 -590 -340 -560 -400 -520',11,'#6a6068');
  c.restore();ln(c,MASK_D,o.lw*.6,INK);
  mEye(c,-1,o);mEye(c,1,o);
  shp(c,'M-440 -200 C-370 -330 -200 -370 -62 -268 C-50 -250 -62 -232 -84 -236 C-200 -290 -330 -270 -424 -186Z',INK,8);shp(c,'M440 -200 C370 -330 200 -370 62 -268 C50 -250 62 -232 84 -236 C200 -290 330 -270 424 -186Z',INK,8);
  ln(c,'M-104 214 C-140 250 -130 292 -94 288 Q-78 286 -66 274 C-38 306 36 306 62 273 Q76 288 96 286 C130 280 126 238 98 212',18,INK2);
  // moustache with curled tips
  shp(c,'M0 356 C-70 306 -190 316 -262 392 C-300 432 -356 436 -388 392 C-396 470 -330 520 -250 500 C-150 486 -60 470 0 412 C60 470 150 486 250 500 C330 520 396 470 388 392 C356 436 300 432 262 392 C190 316 70 306 0 356Z','#211c21',20);
  ln(c,'M-60 386 C-130 366 -200 392 -250 440 M60 386 C130 366 200 392 250 440',10,'#6a6068');
  shp(c,'M-150 560 C-90 520 -40 506 0 530 C40 506 90 520 150 560 C80 640 -80 640 -150 560Z',MK.r,16,[['M40 500 L30 660 L200 660 L200 500Z','#8a2318']]);ln(c,'M-168 556 Q0 590 168 556',18,INK);
  ln(c,'M-420 -30 l26 40 l-14 34 M250 700 l-30 -34 l10 -26 M-150 -500 l20 40',8,INK2,.55);
  for(const s of [-1,1]){c.fillStyle=INK;c.beginPath();c.arc(s*446,30,22,0,7);c.fill();}}
function drawMaskBack(c,lw=34){ // hollow inside, bare papier-mache strips
  shp(c,MASK_D,'#c9b08a',lw);const inn='M0 -610 C255 -610 430 -420 430 -80 C430 240 270 712 0 712 C-270 712 -430 240 -430 -80 C-430 -420 -255 -610 0 -610Z';
  shp(c,inn,'#7c634a',20,[['M-450 -640 L460 -640 L460 200 L250 -260 L-120 -430 L-300 -180 L-330 300 L-450 420Z','#54402f'],['M-120 720 L-250 420 L-60 250 L160 330 L250 560 L100 720Z','#98795a']]);
  ln(c,'M-380 -260 L-120 -420 L190 -350 M-300 120 L-20 -40 L330 60 M-220 430 L60 300 L300 380 M-120 -420 L-20 -40 L60 300 M190 -350 L140 10',9,INK2,.5);
  for(const s of [-1,1]){c.fillStyle='#e9e2d0';c.beginPath();c.ellipse(s*190,-40,84,52,0,0,7);c.fill();c.lineWidth=16;c.strokeStyle=INK;c.stroke();}
  for(const s of [-1,1]){c.fillStyle=INK;c.beginPath();c.arc(s*468,30,18,0,7);c.fill();}}
function cord(c,d,w){ln(c,d,w+16,INK);ln(c,d,w,'#d9c79c');}

// ---- hand that holds a thing by its edge (hand units as in drawHand) -------------------
/* layer 'back' = arm+palm (behind the prop), 'front' = thumb over it. Left hand; flip for the right. */
function holdHand(c,o,layer){const S=SKINS[o.skin||'brown'],L=o.arm||1500;at(c,o.x,o.y,[o.scale/1000*(o.flip?-1:1),o.scale/1000],(o.rot||0),c=>{
  const R=o.flip; // light side changes when mirrored
  if(layer==='back'){
    shp(c,`M-190 200 C-180 380 -170 500 -175 ${L} L245 ${L} C235 600 240 420 270 260Z`,S.base,38,[[R?`M-300 100 L-90 100 L-110 700 L-70 ${L} L-300 ${L}Z`:`M190 100 L170 700 L150 ${L} L400 ${L} L400 100Z`,S.s1]]);
    const q=o.at||780;if(o.sleeve)shp(c,`M-235 ${q} Q40 ${q+80} 305 ${q} L350 ${L+60} L-280 ${L+60}Z`,o.sleeve,38,[[R?`M-300 700 L-130 700 L-100 ${L+80} L-300 ${L+80}Z`:`M200 ${q-80} L170 ${q+220} L230 ${L+80} L400 ${L+80} L400 ${q-80}Z`,'rgba(12,2,14,.38)']]);
    // fingers curl away behind the prop
    for(const [a,b,w] of [[40,-560,140],[150,-480,140],[240,-380,130]])  shp(c,`M${a-w/2} 0 L${a-w/2+30} ${b} C${a-w/2+30} ${b-90} ${a+w/2+40} ${b-90} ${a+w/2+40} ${b} L${a+w/2} 0Z`,S.s1,38);
    shp(c,'M-262 -160 C-250 -330 -120 -420 40 -410 C200 -400 310 -320 326 -160 C340 40 330 190 260 290 C160 390 -30 380 -130 290 C-230 190 -270 0 -262 -160Z',S.base,38,[[R?'M-300 -400 L-150 -330 L-190 -60 L-100 260 L-60 420 L-320 420Z':'M260 -400 L200 -100 L240 80 L150 400 L400 400 L400 -400Z',S.s1]]);
    ln(c,'M-120 -230 q30 -40 70 -44 M20 -290 q40 -24 80 -10',16,INK2);
  }else{const th='M-40 60 C10 -90 110 -200 262 -276';ln(c,th,196,INK);ln(c,th,122,S.base);c.fillStyle=S.base;c.beginPath();c.ellipse(-60,110,128,150,.5,0,7);c.fill();ln(c,'M60 60 q-6 70 -50 116',16,INK2);
    ln(c,'M150 -190 C190 -226 230 -250 262 -262',70,R?S.base:S.hi,R?0:.55);
    at(c,262,-276,1,1.16,c=>{shp(c,'M-32 46 L-35 -10 Q-28 -46 0 -50 Q28 -46 35 -10 L32 46Z',_mix(S.hi,S.base,.25),13);});
    ln(c,'M96 -186 q30 8 44 38',14,INK2);}
 });}

// ---- dad from behind (head units, origin = middle of the head) --------------------------
const D_BODY='M-240 800 C-330 900 -560 930 -760 1010 C-930 1080 -1010 1250 -1050 1500 C-1090 1800 -1110 2300 -1120 3200 L1120 3200 C1110 2300 1090 1800 1050 1500 C1010 1250 930 1080 760 1010 C560 930 330 900 240 800Z';
const D_GAM='M-800 1010 C-640 900 -420 850 -290 780 Q0 960 290 780 C420 850 640 900 800 1010 C850 1080 870 1180 880 1290 C600 1290 330 1500 0 1510 C-330 1500 -600 1290 -880 1290 C-870 1180 -850 1080 -800 1010Z';
function gamcha(c,lw){shp(c,D_GAM,'#b03a2c');c.save();c.clip(pth(D_GAM));
  for(let i=0;i<7;i++){const y=i*104;ln(c,`M-960 ${1110+y*.62} C-640 ${930+y*.8} -330 ${900+y*1.0} 0 ${900+y*1.02} C330 ${900+y*1.0} 640 ${930+y*.8} 960 ${1110+y*.62}`,i%2?16:34,'#efe2c6',.9);}
  for(let i=-9;i<=9;i++){const x=i*92;ln(c,`M${x*.62} 760 C${x*.8} 1000 ${x*1.02} 1200 ${x*1.16} 1560`,Math.abs(i)%2?14:30,'#efe2c6',.8);}
  c.fillStyle='rgba(12,2,14,.42)';c.fill(pth('M250 740 L390 1010 L280 1220 L420 1560 L1000 1560 L1000 740Z'));c.restore();ln(c,D_GAM,lw,INK);
  ln(c,'M-560 960 Q-520 1080 -540 1230 M430 900 Q520 1060 520 1260 M-150 960 Q-130 1160 -170 1380',13,INK);}
const HEADB='M-500 10 C-505 -390 -300 -620 0 -620 C300 -620 505 -390 500 10 C492 300 330 610 0 620 C-330 610 -492 300 -500 10Z';
const HAIRB='M-512 40 C-560 -420 -330 -690 -10 -690 C330 -690 560 -420 512 40 C502 130 480 200 452 262 L424 238 C410 300 380 350 338 384 L322 356 C290 402 246 432 204 446 L186 414 C140 446 90 464 40 470 L10 440 L-26 472 C-80 466 -130 450 -176 424 L-196 448 C-246 430 -292 402 -326 362 L-344 386 C-384 346 -412 298 -426 240 L-454 262 C-482 200 -502 130 -512 40Z';
function dadBack(c,o){o={shirt:'#50664c',skin:SKINS.brown,...o};const S=o.skin,LW=o.lw||32;
  shp(c,'M-236 420 L-262 1000 L262 1000 L236 420Z',S.base,LW,[['M-300 400 L-300 640 Q-60 760 300 900 L300 400Z',S.s1],['M110 400 L150 1000 L300 1000 L300 400Z',S.s3]]);
  ln(c,'M-70 600 Q-60 720 -78 800 M66 600 Q58 720 80 800',13,INK2);
  shp(c,D_BODY,o.shirt,LW,[['M420 900 L640 1500 L520 2100 L700 3200 L1300 3200 L1300 900Z','rgba(12,2,14,.38)'],['M-760 1010 L-560 940 L-700 1300 L-900 1700 L-1100 1900 L-1050 1200Z','rgba(255,246,214,.16)']]);
  ln(c,'M-700 1620 Q-660 1900 -690 2300 M640 1560 Q600 1900 640 2200 M0 1620 Q10 2000 -6 2600 M-300 1800 l-20 300',13,INK);
  gamcha(c,LW*.94);
  for(const s of [-1,1]){ // ears seen from behind: back of the shell + fold
    const d=s<0?'M-450 -100 C-520 -180 -610 -180 -650 -90 C-690 20 -660 170 -610 240 C-560 300 -490 280 -440 210Z':'M450 -100 C520 -180 610 -180 650 -90 C690 20 660 170 610 240 C560 300 490 280 440 210Z';
    shp(c,d,s<0?S.base:S.s1,28,s<0?[['M-440 -140 L-540 -60 L-560 120 L-470 260 L-400 260Z',S.s1]]:[['M640 -200 L590 0 L600 260 L720 260 L720 -200Z',S.s3]]);ln(c,s<0?'M-618 -60 Q-640 50 -600 150':'M618 -60 Q640 50 600 150',13,INK2);}
  shp(c,HEADB,S.base,LW,[['M180 200 L120 640 L520 640 L520 0Z',S.s1]]);
  shp(c,HAIRB,'#2a2224',LW,[['M-330 -560 L-120 -650 L60 -640 L-90 -520 L-280 -380 L-400 -200Z','rgba(255,240,250,.10)'],['M330 -640 L300 -300 L380 0 L300 460 L560 460 L560 -640Z','rgba(4,0,6,.35)']]);
  for(let i=0;i<34;i++){const a=rnd(i+2)*2-1,b=rnd(i*3+1),x=a*410,y=-560+Math.abs(a)*170+b*760;if(y>250-Math.abs(a)*40)continue;ln(c,`M${x} ${y} q${a*18} 40 ${a*30} ${78+b*30}`,12,'#7a6c6c');}
  // whorl: short ticks turning round the crown; stray hairs on the nape
  for(let i=0;i<9;i++){const a=i/9*6.283,r=30,x=30+Math.cos(a)*r,y=-440+Math.sin(a)*r;ln(c,`M${x} ${y} q${Math.cos(a+.5)*40} ${Math.sin(a+.5)*40} ${Math.cos(a+1.1)*74} ${Math.sin(a+1.1)*74}`,12,'#8a7b7a');}
  for(const [x,y] of [[-300,430],[-230,480],[-120,500],[-50,520],[60,520],[150,490],[250,450]])ln(c,`M${x} ${y} l${-x*.05} 34`,9,INK,.7);}
