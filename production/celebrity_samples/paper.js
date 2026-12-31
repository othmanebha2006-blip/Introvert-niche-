// paper.js : sample style 2, "Paper Cut-Out". Everything is a scissor-cut paper piece with a shadow, moved 12 times a second. Hook: a flip-book of faces in three strips
import VO from 'voice/a.json';
const W=1080,H=1920,TAU=Math.PI*2,sin=Math.sin,cos=Math.cos,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
let cv,c,grain,F={};const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const mk=(w,h)=>{const x=document.createElement('canvas');x.width=w;x.height=h;return x};
// ---- shapes: straight little scissor cuts instead of perfect curves
const poly=P=>{const p=new Path2D();P.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath();return p};
const ell=(x,y,rx,ry,n=22,s=1,j=.018)=>{const r=rng(s*97+n);return poly([...Array(n)].map((_,i)=>{const a=i/n*TAU,k=1+(r()-.5)*2*j;return[x+cos(a)*rx*k,y+sin(a)*ry*k]}))};
const rect=(x,y,w,h,s=1,j=4)=>{const r=rng(s*31+7),q=()=>(r()-.5)*2*j;return poly([[x+q(),y+q()],[x+w/2,y+q()*.6],[x+w+q(),y+q()],[x+w+q()*.6,y+h/2],[x+w+q(),y+h+q()],[x+w/2,y+h+q()*.6],[x+q(),y+h+q()],[x+q()*.6,y+h/2]])};
// one piece of paper. e = white cut edge, sh = how high it lies
const pp=(p,col,{e=5,sh=10,g=1,k=c,ec='#fffaf0'}={})=>{k.save();k.shadowColor='rgba(30,15,20,.42)';k.shadowBlur=sh*1.5;k.shadowOffsetX=sh*.45;k.shadowOffsetY=sh*.8;k.lineJoin='round';k.fillStyle=col;if(e){k.strokeStyle=ec;k.lineWidth=e*2;k.stroke(p)}k.fill(p);k.shadowColor='transparent';if(e)k.stroke(p);k.fill(p);k.clip(p);k.globalCompositeOperation='multiply';k.globalAlpha=.5*g;k.fillStyle=grain;k.fillRect(-1400,-2200,2800,4400);k.restore()};
const at=(x,y,r,s,f,k=c)=>{k.save();k.translate(x,y);k.rotate(r);k.scale(s,s);f();k.restore()};
const pin=(x,y,r=15,k=c)=>{pp(ell(x,y,r,r,16),'#d9a637',{e:0,sh:6,k});k.fillStyle='rgba(255,255,255,.65)';k.beginPath();k.ellipse(x-r*.3,y-r*.35,r*.34,r*.2,-.6,0,7);k.fill()};
// ---- faces: same grid for everybody (centre 0,0, about 520 wide) so the strips fit together
const eye=(x,y,o={},k)=>{const w=o.w||62,h=(o.h||54)*(1-(o.blink||0)*.85);pp(ell(x,y,w,h,20,3),'#ffffff',{e:0,sh:5,k});if(!o.blink||o.blink<.7){pp(ell(x+(o.lx||0)*22,y+(o.ly||0)*18,27,27,16,5),o.ic||'#4a2c1c',{e:0,sh:0,k});k.fillStyle='#120b0c';k.beginPath();k.arc(x+(o.lx||0)*22,y+(o.ly||0)*18,14,0,7);k.fill();k.fillStyle='#fff';k.beginPath();k.arc(x+(o.lx||0)*22-9,y+(o.ly||0)*18-10,6,0,7);k.fill()}};
const brow=(x,y,r,w,h,col,k)=>at(x,y,r,1,()=>pp(poly([[-w,h*.6],[-w*.6,-h*.7],[w*.3,-h],[w,-h*.1],[w*.92,h*.6],[w*.2,h*.1],[-w*.5,h*.45]]),col,{e:0,sh:7,k}),k);
const teeth=(x,y,w,h,col,k,lip)=>{const P=[];for(let i=0;i<=12;i++){const u=i/12*2-1;P.push([x+u*w,y-h*.18*(1-u*u)*-1])}for(let i=12;i>=0;i--){const u=i/12*2-1;P.push([x+u*w,y+h*Math.sqrt(Math.max(0,1-u*u))])}if(lip)pp(poly(P.map(([a,b])=>[x+(a-x)*1.17,y+(b-y)*1.28-4])),lip,{e:0,sh:5,k});pp(poly(P),col,{e:0,sh:0,k});k.save();k.clip(poly(P));k.fillStyle='#fffdf6';k.fillRect(x-w,y-20,w*2,h*.62);k.restore()};
const SK={ROCK:'#b57a52',TAYLOR:'#f8cfb8',BEAST:'#efbd99',OPRAH:'#8d5a3d',HART:'#74492f'};
export const face=(n,o={},k=c)=>{const s=SK[n],dk={ROCK:'#99623f',TAYLOR:'#e8ae96',BEAST:'#d99f7a',OPRAH:'#734629',HART:'#5c3722'}[n],b=o.b||0,q=o.eye||{};
 if(n=='TAYLOR')pp(poly([[-250,-250],[-120,-350],[60,-360],[230,-280],[310,-60],[330,220],[300,470],[210,520],[-210,520],[-310,460],[-335,200],[-315,-70]]),'#e9bf5a',{sh:14,k});
 if(n=='OPRAH')for(const[x,y,r]of[[-230,-180,150],[-90,-300,160],[90,-305,165],[235,-180,150],[-290,0,130],[292,0,130],[-280,170,115],[284,170,115]])pp(ell(x,y,r,r,18,r|0,.05),'#2e1a14',{e:0,sh:12,k});
 for(const e of[-1,1])pp(ell(e*262,10,44,72,16,e+3),dk,{e:4,sh:8,k});
 const J={ROCK:[[-215,-250],[-110,-325],[110,-325],[215,-250],[262,-60],[262,120],[215,270],[110,338],[-110,338],[-215,270],[-262,120],[-262,-60]],TAYLOR:[[-190,-240],[-90,-300],[90,-300],[190,-240],[238,-50],[228,110],[150,262],[45,326],[-45,326],[-150,262],[-228,110],[-238,-50]]}[n]||[[-200,-245],[-100,-312],[100,-312],[200,-245],[250,-60],[244,110],[180,262],[70,328],[-70,328],[-180,262],[-244,110],[-250,-60]];
 pp(poly(J),s,{sh:16,k});
 if(n=='ROCK'){k.fillStyle='rgba(255,255,255,.22)';k.fill(ell(-90,-245,70,30,16));}
 if(n=='HART'||n=='BEAST'){const h=n=='HART'?'#1d1210':'#7a4b2c';pp(poly([[-250,30],[-225,30],[-196,150],[-120,150],[-70,120],[70,120],[120,150],[196,150],[225,30],[250,30],[246,150],[184,282],[72,346],[-72,346],[-184,282],[-246,150]]),h,{e:0,sh:7,k});pp(ell(0,190,n=='HART'?108:100,64,18),s,{e:0,sh:3,k})}
 // eyes
 eye(-112,-20,{ic:n=='TAYLOR'?'#3f86c9':n=='BEAST'?'#6b7a3a':'#3a2115',...q},k);eye(112,-20,{ic:n=='TAYLOR'?'#3f86c9':n=='BEAST'?'#6b7a3a':'#3a2115',...q},k);
 if(n=='TAYLOR'||n=='OPRAH')for(const e of[-1,1]){k.strokeStyle='#1a0f12';k.lineWidth=13;k.lineCap='round';k.beginPath();k.moveTo(e*52,-54);k.quadraticCurveTo(e*115,-92,e*172,-46);k.lineTo(e*200,-70);k.stroke()}
 const bc={ROCK:'#22140f',TAYLOR:'#b98a3c',BEAST:'#5e381f',OPRAH:'#22120d',HART:'#160d0b'}[n],bw=n=='ROCK'?82:n=='TAYLOR'?66:74,bh=n=='ROCK'?25:n=='TAYLOR'?12:18;brow(-114,-112,-.05,bw,bh,bc,k);if(!o.noR)k.save(),k.scale(-1,1),brow(-114,-112-b,-.05+.0016*b,bw,bh,bc,k),k.restore();
 pp(poly([[-20,-10],[18,-10],[44,72],[28,92],[-28,92],[-46,72]]),dk,{e:0,sh:7,k});
 const m=o.m??1;if(n=='TAYLOR')teeth(0,176,92,56,'#8f1420',k,'#d4182c');else if(n=='HART')teeth(0,150,98,104,'#5a1016',k);else if(n=='OPRAH')teeth(0,166,112,72,'#6b131a',k,'#a83240');else if(m>.5)teeth(0,172,n=='ROCK'?124:88,n=='ROCK'?68:58,'#5a1016',k);else{k.strokeStyle='#4a2015';k.lineWidth=16;k.lineCap='round';k.beginPath();k.moveTo(-70,200);k.quadraticCurveTo(0,o.sad?168:214,70,200);k.stroke()}
 // hair in front
 if(n=='TAYLOR'){pp(poly([[-236,-60],[-250,-230],[-130,-338],[40,-352],[200,-290],[250,-170],[240,-60],[196,-150],[150,-128],[100,-150],[50,-124],[0,-150],[-52,-122],[-104,-150],[-150,-124],[-196,-150]]),'#f3cf6b',{e:4,sh:10,k})}
 if(n=='BEAST'){pp(poly([[-256,-40],[-268,-210],[-190,-330],[-40,-392],[130,-388],[250,-290],[268,-170],[250,-40],[214,-170],[120,-222],[-30,-206],[-150,-240],[-214,-160]]),'#7a4b2c',{e:4,sh:11,k});for(const[x,y,r]of[[-120,-290,-.5],[20,-318,-.3],[140,-300,.1]])at(x,y,r,1,()=>pp(poly([[-60,22],[0,-24],[70,-6],[10,8]]),'#94603a',{e:0,sh:4,k}),k)}
 if(n=='HART')pp(poly([[-246,-60],[-240,-220],[-150,-330],[0,-356],[150,-330],[240,-220],[246,-60],[212,-170],[120,-214],[-120,-214],[-212,-170]]),'#1d1210',{e:0,sh:8,k});
 if(n=='OPRAH'){for(const[x,y,r]of[[-170,-262,96],[-30,-304,100],[120,-284,98],[214,-180,70],[-228,-160,64]])pp(ell(x,y,r,r*.8,16,r|0,.05),'#3b231a',{e:0,sh:9,k});for(const e of[-1,1])pp(ell(e*272,128,26,40,14),'#e3b13a',{e:0,sh:6,k})}};
const NAMES=['TAYLOR','HART','OPRAH','BEAST','ROCK'],CARD={ROCK:'#f26a4b',TAYLOR:'#f59ac0',BEAST:'#4cc3e8',OPRAH:'#a67be0',HART:'#f7c843'};let CARDS={};
const FW=860,FH=1080,CUT=[0,430,650,FH];
const mkCards=()=>{for(const n of NAMES){const k=mk(FW,FH),x=k.getContext('2d');x.fillStyle=CARD[n];x.fillRect(0,0,FW,FH);x.globalCompositeOperation='multiply';x.globalAlpha=.6;x.fillStyle=grain;x.fillRect(0,0,FW,FH);x.globalCompositeOperation='source-over';x.globalAlpha=1;x.save();x.translate(FW/2,FH/2+30);if(n!='OPRAH')pp(rect(-105,280,210,260),SK[n],{e:0,sh:8,k:x});x.scale(1.12,1.12);face(n,{},x);x.restore();CARDS[n]=k}};
// strip i of the flip-book: from face a to face b, u = how far the page has turned
const strip=(i,a,b,u,x0,y0)=>{const y=CUT[i],h=CUT[i+1]-y,g=14*i;const part=(n,s,sh)=>{c.save();c.translate(x0,y0+y+g);c.shadowColor='rgba(20,8,10,.5)';c.shadowBlur=sh;c.shadowOffsetY=sh*.5;c.fillStyle='#fffaf0';c.save();c.scale(1,s);c.fillRect(-10,-6,FW+20,h+12);c.shadowColor='transparent';c.drawImage(CARDS[n],0,y,FW,h,0,0,FW,h);if(s<1){c.fillStyle=`rgba(20,8,10,${.45*(1-s)})`;c.fillRect(0,0,FW,h)}c.restore();c.restore()};part(b,1,16);if(u<1)part(a,Math.max(.03,1-u),26)};
// ---- backgrounds
const sun=(cx,cy,a,b,n,r0)=>{for(let i=0;i<n;i++){const q=i/n*TAU+r0,w=TAU/n/2;c.fillStyle=i%2?a:b;c.beginPath();c.moveTo(cx,cy);c.arc(cx,cy,1700,q,q+w*2.02);c.fill()}c.save();c.globalCompositeOperation='multiply';c.globalAlpha=.6;c.fillStyle=grain;c.fillRect(0,0,W,H);c.restore()};
const flat=(col)=>{c.fillStyle=col;c.fillRect(0,0,W,H);c.save();c.globalCompositeOperation='multiply';c.globalAlpha=.7;c.fillStyle=grain;c.fillRect(0,0,W,H);c.restore()};
// ---- captions: every word is its own strip of paper
const say=(txt,t0,t,y,hot=1)=>{const L=txt.split('/').map(l=>l.trim().split(' '));let n=0;const tot=txt.replace('/',' ').split(/\s+/).length;L.forEach((ws,j)=>{c.font='92px Lucky';const w=ws.map(s=>c.measureText(s).width+44),T=w.reduce((a,b)=>a+b+10,-10),k=Math.min(1,960/T);let x=-T/2;ws.forEach((s,i)=>{const q=n++,r=rng(q*7+txt.length),d=t-t0-q*.06,a=(r()-.5)*.09,yy=(r()-.5)*14;if(d>=0)at(W/2+(x+w[i]/2)*k,y+j*132*k+yy,a+(d<.09?.12:0),k*(d<.09?1.25:1),()=>{const h=q>=tot-hot;pp(rect(-w[i]/2,-60,w[i],116,q+3,6),h?'#ffd83d':'#fffaf0',{e:0,sh:10});c.fillStyle='#1c1214';c.textAlign='center';c.textBaseline='middle';c.fillText(s,0,8)});x+=w[i]+10})})};
const star=(x,y,R,r,n,col,rot,o)=>at(x,y,rot,1,()=>pp(poly([...Array(n*2)].map((_,i)=>{const a=i/n*Math.PI,q=i%2?r:R;return[sin(a)*q,-cos(a)*q]})),col,o));
// his body in your pyjamas: far too small for him
const body=(arm=0,t=0)=>{pp(rect(-120,250,240,240,3),SK.ROCK,{e:0,sh:8});pp(poly([[-160,380],[160,380],[420,470],[520,640],[500,1000],[-500,1000],[-520,640],[-420,470]]),SK.ROCK,{sh:16});
 pp(poly([[-250,420],[-120,392],[0,470],[120,392],[250,420],[300,560],[290,820],[-290,820],[-300,560]]),'#7fb4ee',{sh:12});c.save();c.clip(poly([[-250,420],[-120,392],[0,470],[120,392],[250,420],[300,560],[290,820],[-290,820],[-300,560]]));for(let i=-4;i<5;i++){c.fillStyle='#fffaf0';c.fillRect(i*72-7,380,14,480)}c.restore();for(const y of[540,650,760])pp(ell(0,y,17,17,12),'#fffaf0',{e:0,sh:5});
 // seams that gave up
 for(const s of[-1,1])pp(poly([[s*300,520],[s*240,560],[s*300,590],[s*232,630],[s*300,670]]),SK.ROCK,{e:3,sh:0});
 // tattoo
 c.save();c.strokeStyle='#4b2c1f';c.lineWidth=15;c.lineCap='round';for(let i=0;i<3;i++){c.beginPath();c.arc(420,620,44+i*36,2.4,4.6);c.stroke()}c.restore()};
const arm=(sx,sy,ex,ey,hx,hy)=>{const seg=(a,b,x,y,w)=>{const d=Math.atan2(y-b,x-a),L=Math.hypot(x-a,y-b);at(a,b,d,1,()=>pp(poly([[-w,-w*.8],[L*.4,-w*1.15],[L+w*.6,-w*.75],[L+w*.6,w*.75],[L*.4,w*1.15],[-w,w*.8]]),SK.ROCK,{sh:14}))};seg(sx,sy,ex,ey,92);seg(ex,ey,hx,hy,72);pp(ell(hx,hy,88,80,14,4),SK.ROCK,{sh:14});pin(sx,sy,20);pin(ex,ey,20)};
window.init=async()=>{const f=new FontFace('Lucky','url(fonts/luckiest-guy-latin-400-normal.woff2)');await f.load();document.fonts.add(f);cv=mk(W,H);c=cv.getContext('2d');
 const g=mk(512,512),x=g.getContext('2d'),r=rng(4),d=x.createImageData(512,512);for(let i=0;i<512*512;i++){const v=236+r()*19-(r()>.985?26:0);d.data.set([v,v,v-3,255],i*4)}x.putImageData(d,0,0);x.lineWidth=1.3;for(let i=0;i<260;i++){x.strokeStyle=r()>.5?'rgba(120,100,90,.22)':'rgba(255,255,255,.6)';const a=r()*512,b=r()*512,q=r()*TAU;x.beginPath();x.moveTo(a,b);x.quadraticCurveTo(a+cos(q)*14,b+sin(q)*14,a+cos(q+.7)*28,b+sin(q+.7)*28);x.stroke()}grain=c.createPattern(g,'repeat');c.fillStyle=grain;mkCards()};
const [A,A1,A2,A3,A4,A5,A6]=VO.map(v=>v[0]);
window.frame=t0=>{const t=Math.floor(t0*12+1e-6)/12,n=Math.round(t*12),w=s=>(rng(n*13+s)()-.5);c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 if(t<A3+.72){ // ---- hook: three strips stop one after another
  const hit=t>=A3;sun(540,820,hit?'#ff5b45':'#2f7fd6',hit?'#ffd23c':'#4a98ea',18,t*.25);
  const z=hit?1+.12*cl(1-(t-A3)*5):1;c.save();c.translate(540,830);c.scale(z,z);c.rotate(-.02+w(1)*.012);pp(rect(-478,-620,956,1210,5,8),'#5b3a2a',{sh:30});c.translate(-FW/2,-560);
  [A1,A2,A3].forEach((s,i)=>{const stop=s+.02;if(t>=stop)strip(i,'BEAST','ROCK',cl((t-stop)*12),0,0);else{const a=NAMES[(n>>1)+i*2+1&3],b=NAMES[((n>>1)+i*2+2)&3];strip(i,a,b,(n%2)*.55,0,0)}});
  c.restore();c.save();c.translate(540,830);c.scale(z,z);c.rotate(-.02);for(let i=0;i<9;i++){const x=-376+i*94;c.strokeStyle='#d9dde6';c.lineWidth=13;c.lineCap='round';c.shadowColor='rgba(0,0,0,.4)';c.shadowBlur=8;c.beginPath();c.moveTo(x,-528);c.bezierCurveTo(x-22,-640,x+22,-660,x+4,-600);c.stroke()}c.restore();
  if(hit){star(850,300,190,130,14,'#fffaf0',t*.6,{sh:16});at(850,300,.14,1,()=>{c.fillStyle='#e0282e';c.font='74px Lucky';c.textAlign='center';c.textBaseline='middle';c.fillText("THAT'S",0,-30);c.fillText('YOU!',0,46)})}
  if(t<A1)say('YOU JUST WOKE UP / AS A CELEBRITY',.02,t,1530);else if(!hit)say("AND IT'S...",t<A2?A1:A2,t,1560);else say('THE ROCK?!',A3,t,1560,2)}
 else{ // ---- the mirror
  flat('#7ed0c6');for(let y=0;y<8;y++)for(let x=0;x<6;x++){c.strokeStyle='rgba(255,255,255,.5)';c.lineWidth=7;c.strokeRect(x*190-30,y*190-20,190,190)}
  const up=ss(A5+.15,A5+.55,t)*62,fly=ss(A6+.05,A6+1.5,t),q=t>=A6;const z=lerp(1,1.1,ss(A4,A6,t)),sh=q?w(3)*16:0;c.save();c.translate(540+sh,900);c.scale(z,z);c.translate(-540,-900);
  // mirror
  star(150,330,92,40,6,'#fff3b0',t*.3,{sh:8});pp(poly([[110,170],[970,170],[1010,260],[1010,1250],[70,1250],[70,260]]),'#e3a53a',{sh:26});c.save();const gl=poly([[165,240],[915,240],[945,300],[945,1190],[135,1190],[135,300]]);pp(gl,'#d5eef5',{e:0,sh:0});c.clip(gl);c.fillStyle='rgba(255,255,255,.5)';c.fill(poly([[180,1190],[560,240],[680,240],[300,1190]]));
  at(540,720+w(2)*5,w(4)*.012,1,()=>{body();at(0,0,(q?w(6)*.05:0),1.02,()=>face('ROCK',{b:up,noR:q?1:0,m:q?0:t>A5?.0:1,sad:q,eye:q?{h:66,lx:.5,ly:-1*fly-.1}:{h:t>A5?50:54,lx:t<A5&&t>A4+.4?(n%4<2?-.5:.5):0}}))});c.restore();
  pp(rect(40,1255,1000,64,8,6),'#fffaf0',{sh:18});pp(rect(120,1130,64,130,3),'#ff7aa8',{sh:10});at(178,1090,.2,1,()=>pp(rect(-10,-90,20,170),'#4cc3e8',{sh:6}));pp(rect(840,1150,110,110,4),'#f7c843',{sh:10});
  // the eyebrow leaves
  if(q){const y=720-112*1.02-62-fly*330,x=540+116;for(let i=0;i<4;i++){const yy=lerp(600,y,i/4)-10;c.strokeStyle='rgba(28,18,20,.55)';c.lineWidth=9;c.setLineDash([20,18]);if(fly>.15&&i==0){c.beginPath();c.moveTo(x,540);c.lineTo(x,y+46);c.stroke()}c.setLineDash([])}at(x,y,.12+w(8)*.16,1.05+.35*fly,()=>{c.scale(-1,1);brow(0,0,-.1,86,27,'#22140f',c)});
   // hands trying to pull it down
   const g=ss(A6+.35,A6+.6,t),j=w(5)*18;if(g>0){arm(180-(1-g)*300,1330,150,1010,lerp(150,x-120,g),lerp(1200,y+96,g)+j);arm(930+(1-g)*300,1330,960,1000,lerp(960,x+110,g),lerp(1200,y+96,g)+j)}}
  c.restore();
  if(t<A5)say('YOU LOOK IN / THE MIRROR',A4,t,1500);else if(!q)say('YOUR EYEBROW / GOES UP',A5,t,1500,2);else say("AND IT WON'T / COME DOWN!",A6,t,1500,2)}
 return cv.toDataURL('image/jpeg',.94).split(',')[1]};
