// Dark Fables style samples. frame(style,t) draws one deterministic frame.
const W=1080,H=1920,DUR=10; let x;
const PAL={
A:{sky:['#0f1030','#2b2857','#57457f'],moon:'#f6e7bd',far:'#2b2a57',tree:'#1a1b3c',tree2:'#24254f',hill:'#3a3d70',hillD:'#30325f',snow:'#4a4f86',snowD:'#3d4174',step:'#292c55',wall:'#5b3b4c',wallD:'#472c3b',roof:'#a9b0de',roofD:'#7d84ba',door:'#33202c',win:'#ffc765',frame:'#2c1b26',wolf:'#444d6b',wolfD:'#343b55',wolfL:'#8892b0',lamb:'#f7eedc',lambD:'#dccbb8',face:'#46333d',ear:'#c98a86',line:'#f9f0dc',eye:'#ff4636',bell:'#ffc23c',nose:'#171523',mouth:'#7c1f2a',room:'#3a2634',roomD:'#2a1a26',floor:'#2f1e2b',hay:'#b98a48',hayD:'#8a6234',out:'#1b1d42',ring:'#f6e7bd'},
B:{sky:['#16305f','#1f427c','#2c5a9c','#4378b8'],moon:'#fff0c4',far:'#6f9bcb',tree:'#1f5a5f',tree2:'#2f7a78',hill:'#a9c8e8',hillD:'#8db3da',snow:'#eef4fb',snowD:'#d3e2f3',step:'#8aa9cd',wall:'#d8674a',wallD:'#bd5239',roof:'#ffffff',roofD:'#9c3b2b',door:'#7a2c22',win:'#ffd467',frame:'#fff4de',wolf:'#36405c',wolfD:'#272f47',wolfL:'#94a2c4',lamb:'#ffffff',lambD:'#e6e2ee',face:'#54414d',ear:'#f0a49c',line:null,eye:'#ff4a36',bell:'#ffb92e',nose:'#141826',mouth:'#c33a35',room:'#c4704e',roomD:'#a9583b',floor:'#8f4630',hay:'#f0bd5c',hayD:'#d99c3c',out:'#1f427c',ring:'#fff0c4'},
C:{sky:['#1b0308','#6d0b12','#d63a20','#ff8a3c'],moon:'#ffe6b8',far:'#a5211a',tree:'#35080a',tree2:'#7d1712',hill:'#64120f',hillD:'#64120f',snow:'#190405',snowD:'#190405',step:'#2c0608',wall:'#0b0203',wallD:'#0b0203',roof:'#0b0203',roofD:'#0b0203',door:'#2a0709',win:'#ffc25a',frame:'#0b0203',wolf:'#060102',wolfD:'#060102',wolfL:'#060102',lamb:'#f8ead2',lambD:'#f8ead2',face:'#0b0203',ear:'#0b0203',line:null,eye:'#fff2cf',bell:'#ffb53a',nose:'#060102',mouth:'#060102',room:'#2c0709',roomD:'#1c0405',floor:'#0d0203',hay:'#4a0e10',hayD:'#3a0a0c',out:'#e04a26',ring:'#ffe6b8'}};
let S='A',p=PAL.A,zoom=1;
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),lerp=(a,b,k)=>a+(b-a)*k;
const sm=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*t*(t*(6*t-15)+10)};
const rnd=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
const D=Math.PI/180;
// ---- primitives
function curve(pts,closed=true,tens=1){const q=new Path2D(),n=pts.length;q.moveTo(...pts[0]);
 for(let i=0;i<(closed?n:n-1);i++){const g=j=>closed?pts[(j+n)%n]:pts[cl(j,0,n-1)];const a=g(i-1),b=g(i),c=g(i+1),d=g(i+2),k=tens/6;
  q.bezierCurveTo(b[0]+(c[0]-a[0])*k,b[1]+(c[1]-a[1])*k,c[0]-(d[0]-b[0])*k,c[1]-(d[1]-b[1])*k,c[0],c[1])}
 if(closed)q.closePath();return q}
const poly=pts=>{const q=new Path2D();pts.forEach((a,i)=>i?q.lineTo(...a):q.moveTo(...a));q.closePath();return q};
// creature curves: soft in A, faceted scissors-cut in B, shaggy in C
const T=()=>S=='B'?.35:1;
function body(pts){if(S!='C')return curve(pts,true,T());
 const o=[];const n=pts.length;for(let i=0;i<n;i++){const a=pts[i],b=pts[(i+1)%n],L=Math.hypot(b[0]-a[0],b[1]-a[1]),m=Math.max(1,Math.round(L/13));
  for(let j=0;j<m;j++){const k=j/m,nx=(b[1]-a[1])/L,ny=-(b[0]-a[0])/L,h=a[2]===0?0:(j%2?3+11*Math.pow(rnd(i*9+j),2):-1)*(Math.max(a[1],b[1])>-34?.18:1),dn=j%2?h*.9:0;o.push([lerp(a[0],b[0],k)+nx*h-dn*.25,lerp(a[1],b[1],k)+ny*h+dn])}}return poly(o)}
const ell=(cx,cy,rx,ry,r=0)=>{const q=new Path2D();q.ellipse(cx,cy,rx,ry,r,0,7);return q};
const box=(a,b,w,h,r=0)=>{const q=new Path2D();q.roundRect(a,b,w,h,r);return q};
function cloud(cx,cy,rx,ry,n,b,ph=0){const q=new Path2D(),pt=i=>{const a=ph+i/n*2*Math.PI;return[cx+Math.cos(a)*rx,cy+Math.sin(a)*ry]};q.moveTo(...pt(0));
 for(let i=0;i<n;i++){const a=pt(i),c=pt(i+1),mx=(a[0]+c[0])/2-cx,my=(a[1]+c[1])/2-cy,L=Math.hypot(mx,my),ox=mx/L*b*1.5,oy=my/L*b*1.5;q.bezierCurveTo(a[0]+ox,a[1]+oy,c[0]+ox,c[1]+oy,c[0],c[1])}q.closePath();return q}
// d = paper height (shadow, style B), ln = outlined character part
function sh(q,f,{d=0,ln=0,lw=3.6}={}){x.save();if(S=='B'&&d){x.shadowColor='rgba(8,18,48,.42)';x.shadowBlur=d*2.4*zoom;x.shadowOffsetX=d*.45*zoom;x.shadowOffsetY=d*zoom}
 x.fillStyle=f;x.fill(q);x.restore();
 if(S=='B'&&d){x.save();x.clip(q);x.strokeStyle='rgba(255,255,255,.30)';x.lineWidth=3;x.translate(1,1.5);x.stroke(q);x.restore()}
 if(S=='A'&&ln){x.strokeStyle=p.line;x.lineWidth=lw;x.lineJoin='round';x.stroke(q)}}
function inside(q,fn){x.save();x.clip(q);fn();x.restore()}
function line(pts,col,w,t=1){x.strokeStyle=col;x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.stroke(curve(pts,false,t))}
function glow(cx,cy,r,col,a){const g=x.createRadialGradient(cx,cy,0,cx,cy,r);g.addColorStop(0,col+Math.round(a*255).toString(16).padStart(2,'0'));g.addColorStop(1,col+'00');x.fillStyle=g;x.fillRect(cx-r,cy-r,2*r,2*r)}
function at(X,Y,s,r,fn,sx=1){x.save();x.translate(X,Y);x.rotate(r);x.scale(s*sx,s);const z=zoom;zoom*=s;fn();zoom=z;x.restore()}
let C={x:540,y:960,z:1};
function layer(k,fn){x.save();const z=1+(C.z-1)*k;zoom=z;x.translate(540,960);x.scale(z,z);x.translate(-lerp(540,C.x,k),-lerp(960,C.y,k));fn();x.restore();zoom=1}
// ---- wolf, facing right, feet at 0,0
function wolf(X,Y,s,o={}){const {head=0,jaw=0,eye=1,tail=0,br=0,flip=1,glowE=0,smile=1}=o;
 const c=S=='C',ys=c?1.16:1,xs=c?.92:1;
 at(X,Y,s,0,()=>{
  if(!c){x.save();x.globalAlpha=S=='A'?.35:.18;x.fillStyle='#070818';x.fill(ell(-20,2,170,15));x.restore()}
  x.save();x.scale(xs,ys);
  at(-104,-22,1,-tail*.22,()=>{const q=body([[8,-26],[-40,-22],[-92,-40-tail*22],[-140,-78-tail*46],[-128,-26-tail*28],[-84,8],[-20,20]]);sh(q,p.wolf,{ln:1,d:5});
   if(!c)inside(q,()=>{x.fillStyle=p.wolfL;x.fill(poly([[-106,-90],[-118,-34],[-98,10],[-190,20],[-190,-120]]))})});
  // far leg
  sh(body([[52,-120],[84,-110],[92,-40],[116,-12],[114,0],[70,0],[64,-40]]),p.wolfD,{ln:1,d:3});
  const B=br*4,b=body([[-34,-268],[36,-286],[92,-232-B],[108,-170-B],[92,-100],[52,-46],[0,-14],[-62,0],[-116,-6],[-134,-58],[-112,-130],[-78,-206]]);
  sh(b,p.wolf,{ln:1,d:6});
  if(!c)inside(b,()=>{x.fillStyle=p.wolfL;x.fill(S=='A'?curve([[70,-290],[62,-236],[76,-214],[58,-184],[72,-164],[54,-132],[62,-100],[40,-60],[140,-60],[150,-290]]):poly([[60,-290],[58,-220],[76,-196],[54,-168],[68,-140],[46,-108],[52,-60],[140,-60],[150,-290]]));
   x.fillStyle=p.wolfD;x.fill(S=='A'?curve([[-60,-290],[-20,-250],[-52,-214],[-50,-176],[-84,-150],[-88,-104],[-118,-84],[-170,-60],[-170,-300]]):poly([[-60,-290],[-16,-250],[-56,-200],[-90,-120],[-150,-60],[-170,-300]]))});
  // near leg
  const L=body([[24,-150],[66,-152],[74,-90],[66,-34],[92,-14],[92,0],[40,0],[32,-40],[20,-96]]);sh(L,p.wolf,{ln:1,d:4});
  const Hq=body([[-30,-96],[6,-62],[0,-24],[34,-14],[36,0],[-96,0],[-124,-34],[-108,-82],[-70,-106]]);sh(Hq,p.wolf,{ln:1,d:5});if(c)sh(poly([[-90,-90],[80,-90],[82,0],[-90,0]]),p.wolf);
  if(S=='A'){line([[66,-8],[66,-1]],p.line,2.6);line([[78,-8],[78,-1]],p.line,2.6);line([[10,-9],[10,-1]],p.line,2.6);line([[22,-9],[22,-1]],p.line,2.6)}
  x.restore();
  at(30*xs,-262*ys-B*.6,1,(c&&head<-20?head*.86:head)*D,()=>{
   sh(body([[-6,-64],[6,-128,0],[34,-70]]),p.wolfD,{ln:1,d:3});                    // far ear
   at(58,-8,1,jaw*D,()=>{const j=curve([[-20,-8],[80,-8],[84,2],[50,12],[0,18],[-24,14]],true,T());
    if(jaw>2&&!c){sh(poly([[-16,-12],[74,-10],[84,-10+0],[70,-30],[-10,-34]]),p.mouth)}
    sh(j,c?p.wolf:p.wolfL,{ln:1,d:3});
    if(jaw>6&&!c){x.fillStyle='#fff8e6';x.fill(poly([[62,-6],[70,-22],[76,-6]]));x.fill(poly([[40,-7],[46,-18],[53,-7]]))}});
   const h=body([[-42,-8],[-34,-52],[0,-80],[38,-80],[70,-58,0],[110,-50,0],[146,-44,0],[158,-34,0],[150,-20,0],[110,-10,0],[62,-2],[40,28],[14,20],[-6,44],[-26,22],[-52,30]]);
   sh(h,p.wolf,{ln:1,d:5});
   if(!c)inside(h,()=>{x.fillStyle=p.wolfL;x.fill(S=='A'?curve([[170,-34],[110,-34],[76,-34],[56,-22],[34,-26],[20,-4],[-2,2],[-4,22],[-30,24],[-20,70],[170,70]]):poly([[170,-34],[72,-34],[30,-16],[-4,10],[-30,60],[170,70]]))});
   sh(body([[-32,-56],[-30,-134,0],[14,-76]]),p.wolf,{ln:1,d:3});
   if(!c)sh(curve([[-22,-66],[-22,-112],[2,-76]],true,.4),p.ear);
   if(!c)sh(ell(150,-38,12,10,.2),p.nose);
   if(!c&&jaw<4)line([[142,-20],[108,-12],[74,-12],[56,-18-smile*10]],p.nose,4.5);
   if(jaw>6&&!c){x.fillStyle='#fff8e6';x.fill(poly([[120,-13],[126,4],[133,-16]]));x.fill(poly([[98,-10],[103,3],[109,-11]]))}
   // eye
   if(eye>.12){const e=new Path2D();e.moveTo(42,-58);e.quadraticCurveTo(58,-60*1,76,-44);e.quadraticCurveTo(58,-36,42,-58);
    if(glowE||c)glow(60,-49,c?60+50*glowE:70,c?'#ffb060':p.eye,c?.35+.4*glowE:.65*glowE);
    x.save();x.translate(60,-49);x.scale(1,eye);x.translate(-60,49);x.fillStyle=p.eye;x.fill(e);
    if(!c){x.save();x.clip(e);x.fillStyle=p.nose;x.fill(ell(62,-49,6.5,9));x.restore();x.fillStyle='#fff';x.fill(ell(65,-52,2.4,2.4))}else{x.fillStyle=p.wolf;x.fill(ell(61,-49,2.6,7))}
    x.restore();if(!c)line([[36,-68],[56,-66],[80,-50]],p.nose,5)}
   else if(!c)line([[42,-52],[60,-44],[76,-46]],p.nose,4.5)
  })},flip)}
// ---- lamb
function eyeL(ex,ey,r,open,lx=0,ly=0){if(open<.15){line([[ex-r,ey],[ex,ey+r*.55],[ex+r,ey]],S=='C'?p.lamb:'#f7eedc',3.6);return}
 x.fillStyle='#fffaf0';x.fill(ell(ex,ey,r,r*1.12*open));x.fillStyle='#1d141c';x.fill(ell(ex+lx,ey+ly,r*.66,r*.76*open));x.fillStyle='#fff';x.fill(ell(ex+lx+r*.2,ey+ly-r*.28,r*.24,r*.24))}
function bell(a,b,sw){at(a,b,1,sw,()=>{const q=new Path2D('M-4 2Q-13 5 -13 17Q-13 26 -18 30L18 30Q13 26 13 17Q13 5 4 2Z');sh(q,p.bell,{ln:1,d:2,lw:2.6});x.fillStyle=S=='C'?p.bell:'#7a4a10';x.fill(ell(0,33,5,5))})}
function lambSide(X,Y,s,o={}){const {head=0,hop=0,open=1,sw=0,flip=1}=o;at(X,Y,s,0,()=>{
 if(S!='C'){x.save();x.globalAlpha=S=='A'?.35:.18;x.fillStyle='#070818';x.fill(ell(0,2,92,11));x.restore()}
 x.translate(0,-hop);
 for(const[a,f]of[[-38,1],[44,1],[-58,0],[26,0]])sh(box(a-8,-52,17,52,5),f?(S=='A'?'#33242d':S=='B'?'#40303a':p.face):p.face,{ln:1,d:2,lw:3});
 sh(cloud(-88,-104,17,15,6,6),p.lamb,{ln:1,d:3});
 const b=cloud(-6,-96,78,50,11,13,.2);sh(b,p.lamb,{ln:1,d:5});
 if(S!='C')inside(b,()=>{x.fillStyle=p.lambD;x.fill(cloud(-14,-32,96,34,9,10,.3))});
 if(S=='A'){line([[-50,-112],[-40,-122],[-28,-114],[-34,-104]],p.lambD,4);line([[-6,-96],[4,-106],[16,-98],[10,-88]],p.lambD,4)}
 at(58,-136,1,head*D,()=>{
  sh(ell(-20,-12,25,11,.45),p.face,{ln:1,d:2});if(S!='C')sh(ell(-21,-11,15,5.5,.45),p.ear);
  sh(curve([[-20,-34],[14,-44],[36,-18],[52,12],[46,32],[26,36],[2,20],[-18,2]],true,1),p.face,{ln:1,d:4});
  eyeL(22,-8,10.5,open,2,-3);if(S!='C'){x.fillStyle='#231820';x.fill(ell(46,16,4.5,3.5));line([[45,27],[36,27],[30,22]],'#231820',3)}
  sh(cloud(0,-38,26,15,7,8),p.lamb,{ln:1,d:3})});
 bell(62,-108,sw)},flip)}
function lambHead(o){const {open=1,lx=0,ly=0,worry=0,mouth=0}=o;
 for(const k of[-1,1]){at(k*36,-8,1,k*(.42+worry*.25),()=>{sh(ell(k*26,0,32,14),p.face,{ln:1,d:2});if(S!='C')sh(ell(k*28,1,20,7),p.ear)})}
 sh(curve([[0,-50],[34,-36],[40,0],[27,36],[0,50],[-27,36],[-40,0],[-34,-36]]),p.face,{ln:1,d:4});
 for(const k of[-1,1]){eyeL(k*18,-2,12.5,open,lx,ly);if(worry&&open>.2)line([[k*30,-19],[k*10,-27]],S=='C'?p.lamb:'#f7eedc',3.5)}
 if(S!='C'){x.fillStyle='#231820';x.fill(curve([[-7,24],[7,24],[0,31]],true,.6))}
 if(mouth)line([[-9,40],[-4,36],[0,40],[4,36],[9,40]],S=='C'?p.lamb:'#1b1017',3);
 sh(cloud(0,-46,34,17,8,9),p.lamb,{ln:1,d:3})}
function lambFront(X,Y,s,o={}){at(X,Y,s,0,()=>{
 x.save();x.globalAlpha=.3;x.fillStyle='#05050f';x.fill(ell(0,2,96,12));x.restore();
 for(const k of[-1,1])sh(box(k*30-10,-48,20,48,5),p.face,{ln:1,d:2,lw:3});
 const b=cloud(0,-92,72,52,11,13,.3);sh(b,p.lamb,{ln:1,d:5});if(S!='C')inside(b,()=>{x.fillStyle=p.lambD;x.fill(cloud(0,-26,90,34,9,10))});
 at(0,-150,1,(o.tilt||0)*D,()=>lambHead(o));bell(0,-98,o.sw||0)})}
// ---- set pieces
function pine(X,Y,h,f){const w=h*.3,q=new Path2D();q.moveTo(X,Y-h);const n=S=='B'?3:5;for(const k of[1,-1]){const P=[];for(let i=1;i<=n;i++){const yy=Y-h+h*.94*i/n,ww=w*(.28+.72*i/n);P.push([X+k*ww,yy]);if(i<n)P.push([X+k*ww*.5,yy-h*.025])}if(k<0)P.reverse();P.forEach(a=>q.lineTo(...a))}q.closePath();sh(q,f,{d:5});
 if(S=='B'||S=='A'){x.fillStyle=S=='B'?'rgba(255,255,255,.9)':'rgba(169,176,222,.35)';x.fill(poly([[X,Y-h],[X+w*.24,Y-h*.8],[X+w*.06,Y-h*.83],[X-w*.05,Y-h*.79],[X-w*.24,Y-h*.8]]))}}
function sky(){const n=p.sky;if(S=='B'){x.fillStyle=n[0];x.fillRect(0,0,W,H);return}
 const g=x.createLinearGradient(0,0,0,S=='C'?1300:1200);n.forEach((c,i)=>g.addColorStop(i/(n.length-1),c));x.fillStyle=g;x.fillRect(0,0,W,H)}
function stars(t,a=1){if(S=='C')return;for(let i=0;i<70;i++){const s=1.2+rnd(i)*2.4;x.globalAlpha=a*(.35+.5*Math.abs(Math.sin(t*1.3+i*2)));x.fillStyle='#fff6dc';if(S=='B'&&i%4==0){at(rnd(i+90)*1080,rnd(i+200)*1000,1,.4,()=>sh(poly([[0,-11],[3,-3],[11,0],[3,3],[0,11],[-3,3],[-11,0],[-3,-3]]),'#ffe9ad',{d:2}))}else x.fill(ell(rnd(i+90)*1300-110,rnd(i+200)*1150-50,s,s))}x.globalAlpha=1}
function moon(X,Y,r){if(S=='B'){[[2.7,1],[2.05,2],[1.5,3]].forEach(([k,i])=>sh(ell(X,Y,r*k,r*k),p.sky[i],{d:9}));sh(ell(X,Y,r,r),p.moon,{d:12});for(const[a,b,c]of[[-.35,-.25,.2],[.3,.2,.26],[-.1,.5,.13],[.35,-.45,.1]])sh(ell(X+a*r,Y+b*r,c*r,c*r),'#f0dca2');return}
 if(S=='A'){for(const[k,a]of[[1.95,.07],[1.45,.1]]){x.fillStyle=`rgba(246,231,189,${a})`;x.fill(ell(X,Y,r*k,r*k))}}else{glow(X,Y,r*3.2,'#ffb45a',.55)}
 x.fillStyle=p.moon;x.fill(ell(X,Y,r,r));if(S=='A')for(const[a,b,c]of[[-.35,-.25,.2],[.3,.2,.26],[-.1,.5,.13],[.35,-.45,.1]]){x.fillStyle='#e6d3a2';x.fill(ell(X+a*r,Y+b*r,c*r,c*r))}}
const HILL=[[-600,1250],[-300,1130],[40,985],[330,830],[560,640],[690,545],[770,520],[850,545],[980,660],[1180,800],[1500,930],[1900,1500],[-600,1500]];
const hillP=()=>{const q=new Path2D(curve(HILL.slice(0,11),false));q.lineTo(1900,3000);q.lineTo(-600,3000);q.closePath();return q};
const TR=[[330,1318],[400,1262],[520,1212],[640,1150],[690,1070],[630,985],[560,900],[590,815],[670,745],[720,670],[730,600],[745,548]];
function track(k){for(let i=0;i<TR.length-1;i++)for(let j=0;j<4;j++){const u=(i+j/4)/(TR.length-1);if(u>k)return;const a=TR[i],b=TR[i+1],A=Math.atan2(b[1]-a[1],b[0]-a[0]),z=lerp(1,.62,u),sd=((i*4+j)%2?1:-1)*9*z;
  at(lerp(a[0],b[0],j/4)-Math.sin(A)*sd,lerp(a[1],b[1],j/4)+Math.cos(A)*sd*.8,z,A+Math.PI/2,()=>{x.fillStyle=p.step;x.fill(ell(0,2,6,6.5));for(const q of[-6,0,6])x.fill(ell(q,-7+Math.abs(q)*.4,2.4,3.6))})}}
function hut(t,inWin){
 const gl=S=='B'?.35:.5;
 sh(box(355,905,46,110),p.wallD,{d:4});sh(box(348,893,60,20,8),p.roof,{d:4});
 for(let i=0;i<5;i++){const k=(t*.35+i/5)%1;x.globalAlpha=(1-k)*.35;x.fillStyle=S=='C'?'#1b0308':'#dfe4ff';x.fill(ell(378+Math.sin(k*5+i)*16+k*50,885-k*190,10+k*30,9+k*26))}x.globalAlpha=1;
 sh(box(70,1070,350,246),p.wall,{d:9});
 if(S!='C'){for(let i=0;i<5;i++){x.fillStyle=p.wallD;x.fillRect(70,1118+i*42,350,4)}x.fillStyle='rgba(10,8,30,.25)';x.fillRect(70,1070,350,42)}
 if(S!='C')glow(170,1190,260,'#ffc765',gl);else glow(170,1190,150,'#ff8a3c',.3);
 const w=box(118,1138,108,104,4);sh(box(108,1128,128,124,6),p.frame,{d:5});sh(w,p.win);inside(w,()=>{if(S=='A'){x.fillStyle='rgba(255,240,190,.5)';x.fill(poly([[118,1138],[170,1138],[118,1220]]))}if(inWin)inWin()});
 sh(box(168,1138,7,104),p.frame);sh(box(100,1246,144,13,4),S=='C'?p.frame:p.roof,{d:3});
 const d=new Path2D();d.moveTo(296,1316);d.lineTo(296,1192);d.arc(343,1192,47,Math.PI,0);d.lineTo(390,1316);d.closePath();sh(d,p.door,{d:-0});if(S!='C'){x.strokeStyle=p.frame;x.lineWidth=7;x.stroke(d);x.fillStyle=p.bell;x.fill(ell(374,1256,5.5,5.5))}
 sh(poly([[18,1098],[245,900],[472,1098]]),p.roofD,{d:8});
 sh(curve([[2,1096],[110,980],[245,872],[380,980],[488,1096],[470,1112],[440,1090],[410,1104],[372,1072],[330,1080],[245,1000],[170,1076],[130,1070],[96,1104],[52,1090],[22,1112]],true,.75),p.roof,{d:6})}
function exterior(t,o={}){const m=o.moon||[770,300,165];
 layer(.25,()=>{x.save();x.scale(1.2,1.2);x.translate(-90,-90);sky();x.restore();stars(t)});
 layer(o.mk??1,()=>moon(...m));
 layer(.75,()=>{sh(poly([[-500,1500],[-300,900],[-140,1010],[60,800],[190,930],[300,860],[520,1060],[900,1000],[1150,760],[1300,900],[1500,820],[1700,1500]]),p.far,{d:7});if(S=='C'){glow(100,1050,700,'#ff8a3c',.35)}});
 layer(.88,()=>{for(let i=0;i<16;i++)pine(-260+i*105+rnd(i)*40,1120+rnd(i+5)*40,230+rnd(i+9)*130,p.tree2)});
 layer(1,()=>{const h=hillP();sh(h,p.hill,{d:12});
  if(S!='C')inside(h,()=>{x.fillStyle=p.hillD;x.fill(curve([[770,520],[800,640],[740,760],[830,900],[780,1060],[900,1250],[1900,1400],[1500,700],[900,480]]));if(S=='A'){x.fillStyle='rgba(246,231,189,.10)';x.fill(curve([[330,830],[560,640],[690,545],[770,520],[700,600],[560,720],[340,900],[40,1040],[40,985]]))}});
  if(o.track)track(o.track);
  for(const[a,b,c]of[[-60,1080,250],[40,1120,180],[900,860,170],[985,960,260],[1090,1040,330],[860,1010,140],[-170,1130,320],[1230,1060,300]])pine(a,b,c,p.tree);
  if(o.peak)o.peak();
  const g=new Path2D(curve([[-600,1270],[-200,1262],[150,1285],[420,1290],[700,1262],[1000,1240],[1300,1262],[1700,1240]],false));g.lineTo(1700,3000);g.lineTo(-600,3000);g.closePath();sh(g,p.snow,{d:12});
  if(S!='C')inside(g,()=>{x.fillStyle=p.snowD;x.fill(curve([[-600,1400],[-100,1420],[300,1385],[700,1410],[1100,1370],[1700,1400],[1700,2600],[-600,2600]]))});
  if(S!='B')glow(230,1330,300,'#ffc765',S=='C'?.16:.22);
  if(o.track)track(Math.min(o.track,.16));
  hut(t,o.inWin);if(o.chars)o.chars()});
 layer(1.25,()=>{for(const[a,b,c]of[[-40,1960,470],[1120,1990,560],[110,2040,330]])pine(a,b,c,S=='A'?'#101129':S=='B'?'#17484f':'#0a0102')})}
function flakes(t,n=80){for(let i=0;i<n;i++){const v=60+rnd(i)*110,r=(S=='C'?1.5:2)+rnd(i+3)*(S=='B'?7:4.5),X=(rnd(i+7)*1200+Math.sin(t*.9+i)*34+t*(S=='C'?60:-22)+1200)%1200-60,Y=S=='C'?1980-((rnd(i+50)*2000+t*v*1.2)%2000):(rnd(i+50)*2000+t*v*1.5)%2000-40;
  x.globalAlpha=.3+.6*rnd(i+8);x.fillStyle=S=='C'?'#ffb45a':'#ffffff';x.fill(ell(X,Y,r,r))}x.globalAlpha=1}
function rings(X,Y,t0,t,n,max,a0=-7,a1=7){for(let i=0;i<n;i++){const k=(t-t0-i*.2)/.95;if(k<=0||k>=1)continue;x.save();x.globalAlpha=(1-k)*.8;x.strokeStyle=p.ring;x.lineWidth=lerp(9,3,k)/Math.max(1,zoom*.7);x.lineCap='round';const r=30+k*max;for(const[u,v]of(a0==-7?[[-.9,.3]]:[[a0,a1]])){x.beginPath();x.arc(X,Y,r,u,v);x.stroke()}x.restore()}}
function room(t){const q=box(590,610,330,390,S=='C'?0:10);
 layer(1,()=>{x.fillStyle=p.room;x.fillRect(-300,-300,1700,2600);
  for(let i=0;i<13;i++){const X=-190+i*125;if(S=='B')sh(box(X,-300,122,1580),i%2?p.room:'#cc7955',{d:4});else{x.fillStyle=p.roomD;x.fillRect(X,-300,6,1580);if(S=='A'){x.globalAlpha=.6;x.fill(ell(X+50+rnd(i)*30,300+rnd(i+4)*800,9,16));x.globalAlpha=1}}}
  sh(box(-300,300,1700,54),p.roomD,{d:9});
  sh(box(566,586,378,438,12),S=='B'?'#8f4630':S=='A'?'#5b3b4c':'#0b0203',{d:9});sh(q,p.out);
  inside(q,()=>{if(S=='C'){const g=x.createLinearGradient(0,610,0,1000);g.addColorStop(0,'#7d0f14');g.addColorStop(1,'#ff7a35');x.fillStyle=g;x.fill(q)}
   moon(690,715,48);for(let i=0;i<6;i++)pine(585+i*66,1030,180+rnd(i+3)*110,S=='B'?p.tree2:p.tree2);
   sh(curve([[560,1010],[660,955],[790,945],[960,985],[960,1100],[560,1100]]),S=='C'?'#190405':p.hill,{d:6});
   // the monster: a dark shape with eyes
   const k=sm(2.28,2.55,t),bl=(t>3.05&&t<3.15)?.1:1;if(k>0){x.save();x.translate(0,(1-k)*170);
    sh(body([[718,1050],[726,890],[742,850],[752,776,0],[782,826],[812,826],[842,776,0],[852,850],[868,890],[880,1050]]),S=='B'?p.wolfD:'#07060f',{d:8});
    for(const s of[-1,1]){const X=797+s*25,Y=868;glow(X,Y,46,S=='C'?'#ffb060':p.eye,.6);x.save();x.translate(X,Y);x.scale(s,bl);x.fillStyle=p.eye;x.fill(poly([[-13,4],[14,-9],[11,6],[0,9]]));x.fillStyle='#0a0508';x.fill(ell(1,1,2.6,6));x.restore()}x.restore()}});
  const fc=S=='B'?'#8f4630':S=='A'?'#5b3b4c':'#0b0203';sh(box(748,610,14,390),fc,{d:3});sh(box(590,790,330,14),fc,{d:3});sh(box(550,1008,410,28,6),fc,{d:7});
  sh(box(-300,1210,1700,1400),p.floor,{d:-0});if(S!='C')for(let i=0;i<6;i++){x.fillStyle='rgba(0,0,0,.16)';x.fillRect(-300,1262+i*i*22+i*40,1700,5)}
  x.save();x.globalCompositeOperation='screen';x.globalAlpha=S=='B'?.13:.2;x.fillStyle=S=='C'?'#ff6a30':'#9fb0ff';x.fill(poly([[600,1230],[910,1230],[760,1480],[330,1480]]));x.restore();
  // hay bed
  sh(cloud(390,1330,270,46,15,10),p.hayD,{d:7});for(let i=0;i<60;i++){const a=130+rnd(i)*520,b=1300+rnd(i+30)*70;line([[a,b],[a+(rnd(i+60)-.5)*80,b-14-rnd(i+80)*22]],i%2?p.hay:p.hayD,5)}
  const on=sm(2.3,2.6,t),j=Math.sin(t*74)*2.4*on,hd=sm(2.84,3.1,t);
  lambFront(395+j,1335+hd*10,1.75-.06*hd,{worry:1,open:t>3.62&&t<3.72?.1:1.08,lx:lerp(0,4.5,on),ly:-2,mouth:1,sw:j*.09,tilt:-3+4*hd});
  rings(755,800,2.84,t,6,820,1.7,3.5)})}
function caption(t,ws){let i=-1;ws.forEach((w,j)=>{if(!j||t>=w[1]-.03)i=j});if(i<0)return;const w=ws[i],a=i?cl((t-w[1]+.03)/.09):1,key=w[2]||/^(monster|gone)$/.test(w[0]),s=w[0].toUpperCase(),Y=1455;x.save();x.textAlign='center';x.textBaseline='middle';
 if(S=='A'){x.globalAlpha=.4+.6*a;x.font='800 68px Mont';x.shadowColor='rgba(5,5,20,.85)';x.shadowBlur=16;x.shadowOffsetY=4;x.fillStyle=key?'#ff5a46':'#fff';x.fillText(s,540,Y)}
 if(S=='B'){x.font='700 72px Fred';const w2=x.measureText(s).width/2+42,k=lerp(.9,1,sm(0,1,a));x.translate(540,Y);x.rotate((i%2?1:-1)*.012);x.scale(k,k);zoom=1;sh(poly([[-w2,-54],[w2-4,-58],[w2,54],[-w2+5,57]]),key?'#e8432f':'#fffaf0',{d:9});x.fillStyle=key?'#fff':'#273150';x.fillText(s,0,4)}
 if(S=='C'){x.globalAlpha=.4+.6*a;x.font='112px Bebas';x.letterSpacing='6px';x.shadowColor='rgba(0,0,0,.8)';x.shadowBlur=20;x.fillStyle=key?'#ff4527':'#fbeed6';x.fillText(s,543,Y)}
 x.restore()}
let grain;function mkGrain(){grain=document.createElement('canvas');grain.width=W;grain.height=H;const g=grain.getContext('2d'),d=g.createImageData(W,H);let s=7;for(let i=0;i<W*H;i++){s=(s*1103515245+12345)&0x7fffffff;const v=(s>>16)&255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=255}g.putImageData(d,0,0);
 g.globalAlpha=.5;g.filter='blur(1.1px)';g.drawImage(grain,0,0)}
function frame(st,t,ws){S=st;p=PAL[S];x=document.getElementById('c').getContext('2d');if(!grain)mkGrain();x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;
 const br=Math.sin(t*2.6),sway=.5+.5*Math.sin(t*2.2),bk=a=>Math.abs(t-a)<.07?.05:1;
 if(t<2.0){const z=sm(-.8,2.4,t);C={x:lerp(690,672,z),y:lerp(1130,1150,z),z:lerp(1.32,1.58,z)};const n=sm(.35,1.15,t),lk=sm(1.3,1.7,t);
  exterior(t,{chars(){wolf(610,1338,1,{head:lerp(-8,20,n),tail:sway,br,eye:bk(.5),smile:.4+lk,glowE:lk*.9});const h=Math.abs(Math.sin(cl((t-1.62)/.36)*Math.PI))*26;lambSide(892,1345,1,{flip:-1,head:lerp(6,-17,sm(.2,.8,t)),hop:h,open:bk(.95),sw:Math.sin(t*7)*.16})}})}
 else if(t<4.15){const z=sm(1.6,4.6,t),q=sm(2.84,2.95,t)*(1-sm(3.4,3.9,t));C={x:lerp(520,560,z)+Math.sin(t*61)*4*q,y:lerp(985,1010,z)+Math.cos(t*53)*4*q,z:lerp(1.1,1.24,z)};room(t)}
 else if(t<6.2){const u=(t-4.15)/2.05,z=sm(-.3,1.3,u);C={x:lerp(400,425,z),y:lerp(1085,1105,z),z:lerp(1.26,1.4,z)};const m=(u*3.0+.18)%1;
  exterior(t*3,{mk:.3,moon:[lerp(-160,900,m),lerp(330,560,Math.pow(2*m-1,2)),92],inWin(){at(198,1208,.62,0,()=>lambHead({open:0}))},chars(){wolf(600,1338,.98,{head:-6+Math.sin(t*1.9)*5,tail:sway,br,eye:bk(5.05),smile:1})}});
  x.fillStyle=S=='C'?'#ff7a35':'#ffd9a0';x.globalAlpha=.13*Math.pow(Math.max(0,1-Math.min(m,1-m)*7),2);x.fillRect(0,0,W,H);x.globalAlpha=1}
 else{const k=sm(6.85,8.25,t),e=sm(8.2,10.4,t);C={x:lerp(268,772,k),y:lerp(1120+8*sm(6.2,7,t),402,k),z:lerp(2.05,2.3,k)-.75*Math.sin(k*Math.PI)+e*.12};
  const up=sm(7.75,8.3,t)*(1-sm(9.12,9.5,t)),tw=sm(9.2,9.55,t);
  exterior(t,{track:1,inWin(){at(198,1208+Math.sin(t*2)*1.5,.64,0,()=>lambHead({open:0}))},peak(){wolf(752,529,.6,{head:-46*up+10*tw,jaw:26*up,tail:sway*.6,br,eye:up>.4?0:1,glowE:tw,smile:1.2})}});
  if(k>.6){const r0=p.ring;p.ring=S=='C'?'#8a1a10':S=='B'?'#e8432f':'#8b4a6b';layer(1,()=>rings(812,325,8.28,t,4,210,-1.35,.25));p.ring=r0}
  if(t<7.4)for(let i=0;i<3;i++){const z=((t-6.2)*.55+i/3)%1;layer(1,()=>{x.globalAlpha=Math.sin(z*Math.PI)*(1-sm(6.85,7.2,t));x.fillStyle=S=='C'?p.lamb:S=='B'?'#fff':p.line;x.font=`800 ${20+z*16}px Mont`;x.fillText('z',236+z*46,1140-z*80);x.globalAlpha=1})}}
 if(!(t>=2&&t<4.15))flakes(t);
 // finish
 if(S=='A'||S=='C'){const g=x.createRadialGradient(540,940,520,540,960,1240);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,S=='A'?'rgba(5,5,22,.72)':'rgba(8,0,2,.8)');x.fillStyle=g;x.fillRect(0,0,W,H);const b=x.createLinearGradient(0,1330,0,1920);b.addColorStop(0,'rgba(0,0,0,0)');b.addColorStop(1,'rgba(5,3,18,.6)');x.fillStyle=b;x.fillRect(0,1330,W,590)}
 x.save();x.globalCompositeOperation='overlay';x.globalAlpha=S=='B'?.2:S=='C'?.13:.05;x.drawImage(grain,0,0);x.restore();
 caption(t,ws)}
