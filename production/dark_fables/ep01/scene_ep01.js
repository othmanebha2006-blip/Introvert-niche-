// EP01 The Owl's Door. Uses the drawing kit in ../scene.js (styles A and C).
Object.assign(PAL.A,{owl:'#4a4263',owlD:'#363050',owlL:'#8d80ad',disc:'#a99cc4',iris:'#ff4636',beak:'#f0b65a',bark:'#3b2a3c',barkD:'#2b1e2e',barkL:'#574059',den:'#50354a',denD:'#3d2739',denL:'#6b4a5c',cave:'#1d1322',dfloor:'#3a2535',mark:'#f9f0dc',mice:['#a99aa8','#c9ad8e','#8d8196','#d8c6ae','#b58a74','#b9b4c4'],hero:'#fff6e2',scarf:'#ffc23c',belly:'rgba(255,246,226,.35)',pink:'#d98f8a',lock:'#3d3a63',lockD:'#2d2a4e',lockL:'#504c7c',sfloor:'#242141',coats:['#5a4a78','#3f5a80','#7a4a5c','#486a68','#6a5a48'],skin:'#d9c3b0',ghost:'#cfe0ff'});
Object.assign(PAL.C,{owl:'#060102',owlD:'#060102',owlL:'#060102',disc:'#14040a',iris:'#ffb23a',beak:'#7a2110',bark:'#0d0204',barkD:'#0d0204',barkL:'#220609',den:'#7a1a10',denD:'#641309',denL:'#982714',cave:'#0a0203',dfloor:'#150304',mark:'#ffd9a0',mice:['#ecd2aa','#e2c49a','#dcbb90','#efd9b6','#e6caa0','#d8b588'],hero:'#fff6e2',scarf:'#ffb01f',belly:'rgba(0,0,0,0)',pink:'#c9604a',lock:'#a5281a',lockD:'#861c12',lockL:'#bb3a24',sfloor:'#170405',coats:['#0a0203','#0a0203','#0a0203','#0a0203','#0a0203'],skin:'#0a0203',ghost:'#ffd9a0'});
let LN,END;const c3=()=>S=='C';
const ws0=(l,i=0)=>LN[l][i][1], wd=(l,w)=>LN[l].find(a=>a[0].toLowerCase()==w)[1];
const bump=(t,a,b)=>{const u=(t-a)/(b-a);return u>0&&u<1?Math.sin(u*Math.PI):0};
const back=(a,b,t)=>{let u=cl((t-a)/(b-a))-1;return 1+2.2*u*u*u+1.2*u*u};
// ------------------------------------------------ owl
function owlEye(ex,ey,r,o){const {open=1,lx=0,ly=0,g=.35}=o;
 glow(ex,ey,r*2.6,p.iris,g);
 if(!c3()){x.fillStyle=p.owlD;x.fill(ell(ex,ey,r*1.16,r*1.16))}
 x.save();x.clip(ell(ex,ey,r,r*Math.max(.03,open)));x.fillStyle=c3()?p.iris:'#fff3d6';x.fill(ell(ex,ey,r,r));
 if(!c3()){x.fillStyle=p.iris;x.fill(ell(ex+lx*r*.25,ey+ly*r*.25,r*.82,r*.82))}else{x.fillStyle='#ffe2a0';x.fill(ell(ex,ey,r*.8,r*.8))}
 x.fillStyle='#0a0508';x.fill(ell(ex+lx*r*.36,ey+ly*r*.36,r*.46,r*.5));x.fillStyle='#fff';x.fill(ell(ex+lx*r*.36+r*.18,ey+ly*r*.36-r*.2,r*.13,r*.13));x.restore()}
function owlHead(o){const {blink=1}=o;
 const h=body([[-150,-28],[-172,-120],[-168,-222,0],[-98,-182],[0,-196],[98,-182],[168,-222,0],[172,-120],[150,-28],[84,44],[0,64],[-84,44]]);sh(h,p.owl,{ln:1,lw:4.4});
 if(!c3()){inside(h,()=>{x.fillStyle=p.owlD;x.fill(poly([[-190,-240],[-90,-190],[0,-60],[90,-190],[190,-240],[190,-300],[-190,-300]]))});
  for(const k of[-1,1]){x.fillStyle=p.disc;x.fill(ell(k*74,-66,84,88,k*.2));x.fillStyle=p.owlL;for(let i=0;i<9;i++){const a=i/9*6.28;x.fill(ell(k*74+Math.cos(a)*72,-66+Math.sin(a)*74,9,4,a))}}}
 for(const k of[-1,1])owlEye(k*70,-72,46,{...o,open:blink});
 // brows make it cruel
 for(const k of[-1,1]){x.fillStyle=c3()?p.owl:p.owlD;x.fill(poly([[k*8,-66],[k*20,-104],[k*140,-150],[k*150,-128],[k*66,-106]]))}
 sh(curve([[0,-66],[22,-34],[0,16],[-22,-34]],true,.7),p.beak,{ln:1,lw:3})}
function owl(X,Y,s,o={}){const {tilt=0,hy=0,br=0,flap=null,claws=1}=o;at(X,Y,s,(o.rot||0)*D,()=>{
 if(flap===null){if(!c3()){x.save();x.globalAlpha=.4;x.fillStyle='#070818';x.fill(ell(0,4,200,18));x.restore()}}
 else for(const k of[-1,1]){x.save();x.scale(k,1);x.translate(120,-360);x.rotate(-flap*.5);x.scale(1,1-.25*flap);
  const w=body([[-30,-30],[190,-150],[430,-120],[540,10],[470,20],[450,90],[370,60],[330,140],[250,96],[190,170],[110,120],[20,190],[-40,120]]);sh(w,p.owl,{ln:1,lw:4});if(!c3())inside(w,()=>{x.fillStyle=p.owlD;x.fill(curve([[-40,60],[180,20],[420,0],[560,0],[560,220],[-60,240]]))});x.restore()}
 const b=body([[-140,-430],[-186,-290-br*3],[-178,-150],[-110,-34],[0,-12],[110,-34],[178,-150],[186,-290-br*3],[140,-430],[0,-480]]);sh(b,p.owl,{ln:1,lw:4.4});
 if(!c3())inside(b,()=>{x.fillStyle=p.owlL;x.fill(curve([[0,-470],[98,-380],[112,-220],[70,-70],[0,-30],[-70,-70],[-112,-220],[-98,-380]]));x.strokeStyle=p.owlD;x.lineWidth=5;x.lineCap='round';for(let r=0;r<6;r++)for(let i=-3;i<=3;i++){const a=i*30+(r%2)*15,c=-350+r*48;x.stroke(poly2([[a-8,c-7],[a,c+3],[a+8,c-7]]))}});
 if(flap===null)for(const k of[-1,1]){x.save();x.scale(k,1);const w=body([[128,-420],[196,-300],[204,-150],[150,-30,0],[128,-120],[112,-280]]);sh(w,p.owlD,{ln:1,lw:4});if(!c3())for(let i=0;i<3;i++)line([[150+i*8,-270+i*62],[172+i*3,-236+i*62],[190-i*4,-262+i*62]],p.owlL,3.5);x.restore()}
 if(claws)for(const k of[-1,1])for(let i=-1;i<2;i++)sh(curve([[k*62+i*24-11,-30],[k*62+i*24+11,-30],[k*62+i*28+9,2],[k*62+i*30,14],[k*62+i*28-9,2]],true,.8),p.beak,{ln:1,lw:2.6});
 at(0,-432+hy-br*2,1,tilt*D,()=>owlHead(o))})}
const poly2=pts=>{const q=new Path2D();pts.forEach((a,i)=>i?q.lineTo(...a):q.moveTo(...a));return q};
// ------------------------------------------------ mouse, upright, faces right
function mouse(X,Y,s,o={}){const {col=p.mice[0],flip=1,walk=0,arm=null,open=1,lx=0,ly=0,scarf=0,droop=0,hop=0,tail=0,tilt=0,smile=0,prop=null,scruff=0,a=1,lie=0}=o;const wb=Math.abs(Math.sin(walk))*7;x.save();x.globalAlpha*=a;at(X,Y,s,0,()=>{
 if(a==1){x.save();x.globalAlpha=.3;x.fillStyle='#05030a';x.fill(ell(0,2,48,7));x.restore()}
 x.translate(0,-hop-wb);
 if(lie){x.translate(0,-lie*4);x.transform(1,0,0,1-.28*lie,0,0)}
 x.save();x.strokeStyle=c3()?col:p.line;x.lineCap='round';const tp=[[-30,-14],[-62,-6],[-88,-20-tail*10],[-108,-14-tail*26],[-124,-30-tail*30]];if(!c3()){line(tp,p.line,11);line(tp,p.pink,5)}else line(tp,col,6);x.restore();
 for(const k of[1,-1])sh(ell(k*9+Math.sin(walk+(k>0?0:3.1))*13,-3+wb-Math.max(0,Math.cos(walk+(k>0?0:3.1)))*(walk?8:0),19,7),p.pink,{ln:1,lw:2.6});
 const b=curve([[-14,-96],[18,-92],[36,-52],[34,-16],[8,-4],[-26,-8],[-40,-34],[-32,-70]]);sh(b,col,{ln:1});
 if(!c3())inside(b,()=>{x.fillStyle=p.belly;x.fill(ell(26,-40,26,40))});
 const A=(ox,ang)=>{const L=38;at(ox,-72,1,ang,()=>sh(curve([[-4,-6],[L*.6,-6],[L,-5],[L+6,0],[L,5],[L*.5,6],[-4,6]],true,.8),col,{ln:1,lw:3}))};
 if(prop)prop();
 if(arm!==null)A(16,arm);else A(14,1.15);
 if(scarf){sh(curve([[-20,-98],[8,-88],[30,-92],[32,-78],[6,-72],[-24,-82]]),p.scarf,{ln:1,lw:3});at(-20,-86,1,.25+Math.sin(tail*3)*.12,()=>sh(curve([[-8,-4],[8,-2],[4,40],[-14,36]],true,.6),p.scarf,{ln:1,lw:3}))}
 at(6,-100,1,tilt*D,()=>{
  const ear=(ex,ey)=>at(ex,ey,1,-droop*1.5,()=>{sh(ell(-4,-20,21,23),col,{ln:1});x.fillStyle=p.pink;x.fill(ell(-3,-18,12,14))});
  ear(18,-34);
  sh(curve([[-26,-20],[-14,-44],[16,-48],[44,-26],[64,-10],[62,0],[34,8],[4,12],[-18,4]]),col,{ln:1});
  ear(-12,-34);
  if(scruff)for(let i=0;i<4;i++)line([[-4+i*7,-44],[-10+i*9,-62-(i%2)*8]],col,5);
  x.fillStyle=c3()?'#2a0708':p.pink;x.fill(ell(64,-6,6.5,5.5));
  if(open<.15)line([[14,-18],[22,-13],[31,-17]],'#1d141c',4);else{x.fillStyle='#1d141c';x.fill(ell(23,-18,9,10.5*open));x.fillStyle='#fff';x.fill(ell(25+lx*3,-22+ly*3,3.4,3.4));if(droop){x.fillStyle=col;x.fillRect(12,-32,24,11)}}
  if(smile)line([[36,2],[46,4],[54,-1]],'#1d141c',3);else line([[38,3],[52,1]],'#1d141c',2.6);
  x.globalAlpha*=.6;line([[50,-4],[74,-14]],c3()?'#2a0708':p.line,1.8);line([[50,-1],[76,-3]],c3()?'#2a0708':p.line,1.8)})},flip);x.restore()}
// front view (group shots, close-ups)
function mouseF(X,Y,s,o={}){const {col=p.mice[0],open=1,lx=0,ly=0,scarf=0,hop=0,tilt=0,smile=0,sad=0,point=0,red=0,a=1}=o;x.save();x.globalAlpha*=a;at(X,Y,s,0,()=>{x.save();x.globalAlpha*=.3;x.fillStyle='#05030a';x.fill(ell(0,2,48,7));x.restore();x.translate(0,-hop);
 for(const k of[-1,1])sh(ell(k*18,-4,17,8),p.pink,{ln:1,lw:2.6});
 const b=curve([[0,-98],[30,-74],[40,-34],[26,-6],[0,-2],[-26,-6],[-40,-34],[-30,-74]]);sh(b,col,{ln:1});if(!c3())inside(b,()=>{x.fillStyle=p.belly;x.fill(ell(0,-34,24,34))});
 if(point)at(point*24,-66,1,point>0?-.15:Math.PI+.15,()=>sh(curve([[-4,-6],[24,-6],[42,-4],[44,3],[24,7],[-4,6]],true,.8),col,{ln:1,lw:3}));
 for(const k of(point?[-point]:[-1,1]))sh(ell(k*20,-52,7,15,k*.4),col,{ln:1,lw:3});
 if(scarf){sh(curve([[-30,-92],[0,-82],[30,-92],[32,-76],[0,-66],[-32,-76]]),p.scarf,{ln:1,lw:3});at(16,-76,1,-.1,()=>sh(curve([[-9,0],[9,0],[11,38],[-7,40]],true,.6),p.scarf,{ln:1,lw:3}))}
 at(0,-96,1,tilt*D,()=>{for(const k of[-1,1]){sh(ell(k*36,-52,25,26),col,{ln:1});x.fillStyle=p.pink;x.fill(ell(k*36,-50,15,16))}
  sh(curve([[0,-60],[32,-48],[42,-20],[24,6],[0,18],[-24,6],[-42,-20],[-32,-48]]),col,{ln:1});
  for(const k of[-1,1]){if(open<.15)line([[k*18-8,-22],[k*18,-17],[k*18+8,-22]],'#1d141c',4);else{if(red)glow(k*18,-22,30,p.iris,.55*red);x.fillStyle=red>.5?'#5a0d10':'#1d141c';x.fill(ell(k*18,-22,10,12*open));x.fillStyle=red>.5?(c3()?'#fff':p.iris):'#fff';x.fill(ell(k*18+3+lx*4,-26+ly*4,3.8,3.8))}
   if(sad)line([[k*28,-39],[k*11,-45]],'#1d141c',3);if(red>.4)line([[k*30,-44],[k*8,-35]],'#1d141c',4)}
  x.fillStyle=c3()?'#2a0708':p.pink;x.fill(ell(0,-2,7,5));if(smile)line([[-9,6],[0,11],[9,6]],'#1d141c',3);else line([[-7,9],[7,9]],'#1d141c',2.6)})});x.restore()}
function sleeper(X,Y,s,col,t,flip=1){const b=Math.sin(t*2+X)*2.5;at(X,Y,s,0,()=>{x.save();x.globalAlpha=.3;x.fillStyle='#05030a';x.fill(ell(0,2,66,8));x.restore();
 line([[-46,-14],[-66,-4],[-30,2],[30,3]],c3()?col:p.line,c3()?6:10);if(!c3())line([[-46,-14],[-66,-4],[-30,2],[30,3]],p.pink,5);
 sh(curve([[-56,-22],[-40,-54-b],[0,-62-b],[38,-44],[50,-14],[30,0],[-40,0]]),col,{ln:1});
 at(34,-20,1,.18,()=>{sh(curve([[-26,-6],[-12,-30],[14,-30],[36,-10],[44,2],[24,12],[-10,14]]),col,{ln:1});sh(ell(-12,-32,16,17),col,{ln:1});x.fillStyle=p.pink;x.fill(ell(-11,-31,9,10));line([[8,-8],[15,-3],[23,-7]],'#1d141c',3.6);x.fillStyle=p.pink;x.fill(ell(43,2,5,4.5))})},flip)}
const zz=(X,Y,t)=>{for(let i=0;i<3;i++){const z=(t*.5+i/3)%1;x.globalAlpha=Math.sin(z*Math.PI);x.fillStyle=p.hero;x.font=`800 ${20+z*18}px Mont`;x.fillText('z',X+z*44,Y-z*90);x.globalAlpha=1}};
const acorn=(X,Y,s,r=0)=>at(X,Y,s,r,()=>{sh(curve([[-15,0],[15,0],[13,20],[0,34],[-13,20]]),c3()?'#ffb01f':'#c98a4a',{ln:1,lw:3});sh(curve([[-20,2],[-16,-12],[0,-18],[16,-12],[20,2],[0,6]]),c3()?'#7a2110':'#7a4e34',{ln:1,lw:3});line([[0,-17],[3,-27]],c3()?'#7a2110':'#7a4e34',5)});
// ------------------------------------------------ sets
const DX=835,DY=1196,DR=130;
function scratch(X,Y,k,h=84){if(k<=0)return;x.strokeStyle=p.mark;x.lineCap='round';x.lineWidth=8;const q=poly2([[X+6,Y],[X-4,Y+h*k]]);x.globalAlpha=.92;x.stroke(q);x.globalAlpha=1}
// inside the hollow tree. o.door(): what is seen through the hole, o.marks: list of 0..1
function den(t,o={}){const {marks=[],light=1,owlNear=0}=o;
 layer(.92,()=>{x.fillStyle=p.den;x.fillRect(-400,-400,1900,2900);
  for(let i=0;i<15;i++){const X=-260+i*112+rnd(i)*30;line([[X,-300],[X+26*Math.sin(i),250],[X-20*Math.sin(i*2),700],[X+14,1340]],i%3?p.denD:p.denL,i%3?9:6)}
  for(const[a,b,c]of[[250,560,40],[700,420,54],[470,820,30]]){for(let r=3;r>0;r--){x.fillStyle=r%2?p.denD:p.den;x.fill(ell(a,b,c*r*.42,c*r*.62,.1))}}
  // shelf with acorns
  sh(box(70,905,240,18,6),c3()?p.barkL:'#8a6450',{ln:1,lw:2.6});for(let i=0;i<4;i++)acorn(105+i*54,876,.95,i%2*.15);
  // hanging lantern
  const lw=Math.sin(t*1.4)*.05;at(300,300,1,lw,()=>{line([[0,-700],[0,250]],p.cave,6);glow(0,310,520*light,c3()?'#ff8a3c':'#ffc765',.5*light);sh(curve([[-34,262],[0,240],[34,262],[40,300],[0,372],[-40,300]]),c3()?'#ffd58a':'#ffd98c',{ln:1});sh(curve([[-46,268],[-30,236],[0,226],[30,236],[46,268],[0,276]]),p.barkL,{ln:1})})});
 layer(1,()=>{
  // the hole
  sh(ell(DX,DY,DR+26,DR+26),p.barkL);sh(ell(DX,DY,DR+10,DR+10),p.barkD);const h=ell(DX,DY,DR,DR);
  inside(h,()=>{x.save();x.fillStyle=c3()?'#c93a1c':'#2b2f63';x.fill(h);if(c3())glow(DX,DY+90,240,'#ff8a3c',.8);if(!o.noMoon){x.fillStyle=p.moon;x.fill(ell(DX+46,DY-48,34,34))}pine(DX-80,DY+150,150,p.tree2);pine(DX+90,DY+150,120,p.tree2);x.restore();if(o.door)o.door()});
  if(!c3()){x.strokeStyle=p.line;x.lineWidth=3.4;x.stroke(h)}
  x.fillStyle=p.dfloor;x.beginPath();x.moveTo(-400,1322);x.quadraticCurveTo(540,1306,1500,1324);x.lineTo(1500,2600);x.lineTo(-400,2600);x.fill();
  if(!c3())for(let i=0;i<5;i++)line([[-300,1372+i*i*20+i*20],[500,1366+i*i*20+i*20],[1400,1376+i*i*20+i*20]],p.cave,3);
  // moonlight on the floor
  x.save();x.globalCompositeOperation='screen';x.globalAlpha=(c3()?.3:.22)*(1-owlNear);x.fillStyle=c3()?'#ff6a30':'#9fb0ff';x.fill(poly([[745,1322],[925,1322],[760,1500],[420,1500]]));x.restore();
  marks.forEach((k,i)=>scratch(500+(i%7)*34-(i>20?0:0),1000+Math.floor(i/7)*-108,k));
  if(o.chars)o.chars()});
 layer(1.18,()=>{x.fillStyle=p.cave;const q=new Path2D();q.rect(-900,-900,2900,3800);q.addPath(curve([[60,1750],[20,1300],[-10,900],[60,480],[250,190],[540,110],[830,190],[1010,470],[1090,900],[1075,1300],[1030,1750],[540,1840]]));x.fill(q,'evenodd')});
 if(light<1){x.fillStyle=`rgba(4,2,10,${.75*(1-light)})`;x.fillRect(0,0,W,H)}}
function ext(t,o={}){
 layer(.2,()=>{x.save();x.scale(1.2,1.2);x.translate(-90,-90);sky();x.restore();stars(t)});
 const m=o.moon||[330,690,215];layer(.55,()=>moon(...m));
 layer(.7,()=>{sh(poly([[-500,1500],[-300,1000],[-140,1080],[60,930],[190,1040],[340,980],[560,1100],[900,1020],[1300,980],[1700,1500]]),p.far)});
 layer(.85,()=>{for(let i=0;i<17;i++)pine(-300+i*92+rnd(i)*40,1300,250+rnd(i+9)*190,p.tree2)});
 layer(1,()=>{const g=new Path2D(curve([[-700,1312],[-200,1300],[200,1318],[600,1310],[1000,1300],[1800,1316]],false));g.lineTo(1800,3200);g.lineTo(-700,3200);g.closePath();sh(g,p.snow);if(!c3())inside(g,()=>{x.fillStyle=p.snowD;x.fill(curve([[-700,1450],[-100,1470],[300,1430],[700,1455],[1100,1420],[1800,1450],[1800,2900],[-700,2900]]))});
  if(o.behind)o.behind();
  // the tree
  line([[720,560],[560,430],[380,400],[190,300]],p.bark,44);line([[480,410],[400,300],[380,190]],p.bark,22);line([[300,356],[190,400],[80,390]],p.bark,18);
  const tr=curve([[690,-900],[684,-300],[676,200],[690,640],[664,980],[612,1190],[500,1330],[640,1326],[760,1346],[900,1336],[1100,1352],[1420,1340],[1300,1100],[1260,600],[1280,-900]]);sh(tr,p.bark);
  if(!c3())inside(tr,()=>{x.fillStyle=p.barkD;x.fill(curve([[960,-900],[930,0],[980,500],[950,900],[1010,1400],[1500,1400],[1500,-900]]));for(let i=0;i<9;i++)line([[724+i*50,-300],[710+i*54,200+rnd(i)*200],[730+i*52,700],[690+i*60,1080-rnd(i)*200]],i%2?p.barkL:p.barkD,6)});else for(let i=0;i<6;i++)line([[740+i*60,100],[724+i*62,500],[740+i*60,900-i*30]],p.barkL,5);
  glow(EX,EY,230,'#ffc765',c3()?.4:.45);
  sh(ell(EX,EY,102,102),p.barkL);const h=ell(EX,EY,82,82);sh(h,c3()?'#ffb347':'#ffc765');inside(h,()=>{x.fillStyle=c3()?'#e06a20':'#b56a3c';x.fillRect(EX-100,EY+60,200,60);if(o.door)o.door()});
  glow(EX-40,1345,220,'#ffc765',.2);
  if(o.chars)o.chars()})}
const EX=800,EY=1236;
const CROWD=[[90,.98,0,1],[180,1.06,1,1],[280,.94,2,1],[372,1.02,3,1]];
function crowd(t,o={}){const {n=4,point=0,flip=1,open=1,dx=0,smile=0,lookDown=0}=o;for(let i=0;i<n;i++){const[X,s,c]=CROWD[i];mouse(X+dx,1326+(i%2)*14,s*1.12,{col:p.mice[c],flip,arm:point?lerp(1.15,-.12-.1*(i%2),cl(point*1.4-i*.1)):null,tail:Math.sin(t*2+i),hop:Math.max(0,Math.sin(t*9+i*1.9))*5*(o.hop||0),open:bk2(t,i)*open,smile,tilt:lookDown*16+Math.sin(t*1.7+i)*2})}}
const bk2=(t,i)=>((t*.37+i*.31)%1)<.03?.1:1;
// ------------------------------------------------ school
function person(X,Y,s,o={}){const {col=p.coats[0],skin=p.skin,laugh=0,dir=0,arm=null,scarf=0,hair=0,mouth=0,t=0,sad=0,i=0,stare=0,girl=0}=o;const lb=laugh*Math.abs(Math.sin(t*9+i*1.3))*10;at(X,Y,s,0,()=>{
 x.save();x.globalAlpha*=.35;x.fillStyle='#05030a';x.fill(ell(0,3,80,10));x.restore();
 const light=skin==p.hero,ink=(c3()&&!light)?'#ffd9a0':'#1d141c',dk=light?col:(c3()?p.coats[0]:'#211d3a');
 for(const k of[-1,1]){sh(box(k*24-17,-190,34,184,8),dk,{ln:1});sh(ell(k*26+k*5,-7,25,11),dk,{ln:1})}
 x.translate(0,-lb);
 const A=(k,ang)=>at(k*50,-372,1,ang,()=>{sh(curve([[-15,-4],[13,-8],[18,70],[14,146],[-12,146],[-18,70]],true,.8),col,{ln:1});sh(ell(1,156,14,16),skin,{ln:1})});
 A(-1,arm&&arm[0]!=null?arm[0]:.12);
 sh(curve([[-40,-396],[40,-396],[62,-350],[62,-170],[0,-160],[-62,-170],[-62,-350]],true,.8),col,{ln:1});
 if(!c3())line([[0,-376],[0,-172]],'rgba(0,0,0,.25)',4);
 A(1,arm&&arm[1]!=null?arm[1]:-.12);
 at(0,-398,1,(laugh?Math.sin(t*4.5+i)*7:0)*D+sad*.16,()=>{sh(box(-14,-14,28,30,8),skin,{ln:1});
  sh(ell(0,-58,50,56),skin,{ln:1});const hc=c3()?(light?p.hero:'#0a0203'):['#2a2036','#5a3a32','#3a3448','#7a5236','#241c30'][hair%5];
  if(!(c3()&&light))sh(hair%2?curve([[-54,-50],[-52,-104],[0,-126],[52,-104],[54,-50],[30,-84],[-10,-90],[-36,-78]]):curve([[-56,-20],[-58,-90],[-20,-124],[30,-120],[58,-84],[56,-30],[40,-72],[0,-92],[-38,-76]]),hc,{ln:1});
  if(scarf)sh(curve([[-40,-10],[0,2],[40,-10],[46,14],[0,28],[-46,14]]),p.scarf,{ln:1});
  const f=dir*15;
  if(laugh){for(const k of[-1,1])line([[f+k*18-9,-56],[f+k*18,-66],[f+k*18+9,-56]],ink,5);x.fillStyle=ink;x.fill(curve([[f-20,-40],[f+20,-40],[f+10,-20],[f-10,-20]],true,.8))}
  else{for(const k of[-1,1]){x.fillStyle=ink;x.fill(ell(f+k*18,-58,stare?6.5:5.5,stare?8:7));if(sad)line([[f+k*28,-72],[f+k*11,-79]],ink,4)}
   if(mouth){x.fillStyle=ink;x.fill(ell(f,-30,9,5+6*Math.abs(Math.sin(t*13))))}else line(sad?[[f-10,-26],[f,-32],[f+10,-26]]:[[f-9,-30],[f+9,-30]],ink,4)}});
 if(scarf)at(26,-388,1,-.12,()=>sh(curve([[-13,0],[13,0],[15,86],[-11,90]],true,.6),p.scarf,{ln:1}))})}
function school(t,o={}){layer(.95,()=>{x.fillStyle=p.lock;x.fillRect(-500,-500,2100,2500);x.fillStyle=p.lockD;x.fillRect(-500,-500,2100,860);
  // clock and window
  sh(ell(540,220,62,62),c3()?'#ffe6b8':'#f6e7bd');line([[540,220],[540,180]],'#1d141c',6);line([[540,220],[570,232]],'#1d141c',6);
  for(let i=0;i<13;i++){const X=-420+i*152;x.fillStyle=p.lockL;x.fill(box(X+6,372,140,920,8));x.fillStyle=p.lock;x.fill(box(X+14,380,124,904,6));x.fillStyle=p.lockD;for(let j=0;j<4;j++)x.fill(box(X+42,430+j*24,68,9,4));x.fill(box(X+112,820,12,60,6))}
  x.save();x.globalCompositeOperation='screen';x.globalAlpha=.16;x.fillStyle=c3()?'#ffb060':'#aab4ff';x.fill(poly([[80,-200],[420,-200],[900,1300],[440,1300]]));x.restore();
  if(o.wall)o.wall()});
 layer(1,()=>{x.fillStyle=p.sfloor;x.fillRect(-500,1290,2100,1800);x.fillStyle=p.lockD;x.fillRect(-500,1284,2100,12);if(o.chars)o.chars()})}
const spot=(X,Y,r,a)=>{const g=x.createRadialGradient(X,Y,r*.55,X,Y,r*1.25);g.addColorStop(0,'rgba(5,2,14,0)');g.addColorStop(1,`rgba(5,2,14,${a})`);x.save();x.setTransform(1,0,0,1,0,0);x.fillStyle=g;x.fillRect(0,0,W,H);x.restore()};
const bubble=(X,Y,s,fn,a=1)=>{if(a<=0)return;at(X,Y,s*a,0,()=>{const q=curve([[-120,-10],[-96,-74],[0,-96],[96,-74],[120,-10],[92,48],[20,66],[-14,112],[-22,64],[-96,46]],true,.9);sh(q,c3()?'#ffe9c4':'#fff6e2',{ln:0});if(!c3()){x.strokeStyle='#1d141c';x.lineWidth=4;x.stroke(q)}fn()})};
const cross=(s=1)=>{line([[-38*s,-50*s],[38*s,26*s]],'#e5342a',17*s);line([[38*s,-50*s],[-38*s,26*s]],'#e5342a',17*s)};
const cam=(x0,y0,z0,x1,y1,z1,k)=>{C={x:lerp(x0,x1,k),y:lerp(y0,y1,k),z:lerp(z0,z1,k)}};
// ------------------------------------------------ the film
const SHOTS=[
[0,(t,a,b)=>{cam(520,1010,1.02,500,1030,1.17,sm(a-1,b+.6,t));const q=sm(1.2,2.0,t);ext(t,{door(){for(let i=0;i<3;i++)mouseF(EX-46+i*46,EY+92+(i%2)*10,.56,{col:i==1?p.hero:p.mice[i],scarf:i==1,open:bk2(t,i),lx:-1,hop:Math.max(0,Math.sin(t*3+i*2))*3,sad:1})},chars(){owl(318,1350,1.0,{tilt:-3+q*13,lx:lerp(0,.95,q),ly:lerp(.1,.7,q),blink:Math.abs(t-.75)<.07?.05:1,br:Math.sin(t*2),g:.45})}})}],
[1,(t,a,b)=>{const k=(t-a)/(b-a);cam(560,1080,1.3,470,1060,1.42,sm(a-.5,b+.3,t));ext(t,{door(){mouseF(EX-34,EY+94,.56,{col:p.mice[0],sad:1});mouseF(EX+30,EY+98,.56,{col:p.mice[3],sad:1})},chars(){owl(280,1350,1,{lx:.7,ly:.95,tilt:10,hy:20*sm(a,b,t),g:.6});mouse(lerp(760,560,cl(k*1.05)),1352,.72,{col:p.mice[1],flip:-1,walk:t*11,tilt:10})}});x.fillStyle=`rgba(3,1,8,${.9*sm(b-.28,b,t)})`;x.fillRect(0,0,W,H)}],
[2,(t,a,b)=>{cam(420,1130,1.35,400,1140,1.45,sm(a-.6,b+.4,t));den(t,{light:.72,chars(){sleeper(190,1330,1.35,p.mice[0],t);sleeper(330,1340,1.4,p.mice[3],t,-1);sleeper(505,1332,1.3,p.mice[2],t);zz(260,1220,t)}})}],
[3,(t,a,b)=>{const pt=sm(wd(3,'chose')-.1,wd(3,'chose')+.35,t);cam(440,1120,1.2,470,1130,1.32,sm(a-.4,b+.4,t));den(t,{chars(){crowd(t,{point:pt,hop:pt});mouse(630,1334,1.2,{col:p.mice[4],flip:-1,tilt:-8*pt,open:1.1,hop:bump(t,wd(3,'stole')-.25,wd(3,'stole')+.1)*26,prop(){acorn(40,-66,1.15,.3)}})}})}],
[4,(t,a,b)=>{const k=sm(a+.1,b-.15,t);cam(640,1130,1.35,670,1120,1.42,sm(a-.4,b+.4,t));den(t,{marks:[sm(b-.62,b-.35,t)],door(){owl(DX-8,DY+250,.62,{lx:-.4,ly:.7,claws:0})},chars(){for(let i=0;i<3;i++)mouse(300+i*92,1330+(i%2)*12,1.12,{col:p.mice[i],arm:-.1,smile:1,tilt:Math.sin(t*8+i)*4});mouse(lerp(610,860,k),1334,1.15,{col:p.mice[4],walk:t*11,tilt:12,a:1-sm(b-.35,b-.1,t)*.999})}})}],
[5,(t,a,b)=>{const pt=sm(wd(5,'chose')-.1,wd(5,'chose')+.35,t);cam(470,1130,1.28,490,1140,1.4,sm(a-.4,b+.4,t));den(t*1,{marks:[1],light:.93,chars(){crowd(t,{point:pt});mouse(650,1336,1.16,{col:c3()?'#c9b07a':'#a9b58c',flip:-1,droop:1,open:.6,tilt:16+Math.sin(t*2)*3,lie:.35,hop:bump(t,wd(5,'sick')-.1,wd(5,'sick')+.12)*9})}})}],
[6,(t,a,b)=>{const k=sm(a-.1,b-.15,t);cam(660,1120,1.42,690,1110,1.5,sm(a-.4,b+.4,t));den(t,{marks:[1,sm(b-.62,b-.35,t)],light:.88,door(){owl(DX-8,DY+250,.62,{lx:-.4,ly:.7,claws:0,tilt:6})},chars(){for(let i=0;i<3;i++)mouse(330+i*92,1330+(i%2)*12,1.12,{col:p.mice[i],arm:i==2?-.1:null,tilt:3});mouse(lerp(640,850,k),1336,1.1,{col:c3()?'#c9b07a':'#a9b58c',droop:1,open:.5,tilt:18,walk:t*7,a:1-sm(b-.35,b-.1,t)*.999})}})}],
[7,(t,a,b)=>{const pt=sm(wd(7,'chose')-.1,wd(7,'chose')+.35,t);cam(480,1140,1.2,500,1150,1.34,sm(a-.4,b+.4,t));den(t,{marks:[1,1],light:.84,chars(){crowd(t,{point:pt,dx:-10});mouse(690,1334,1.2,{col:p.mice[5],scruff:1,flip:-1,open:1.1,tilt:-4+10*pt,tail:Math.sin(t*3),hop:0})}})}],
[8,(t,a,b)=>{const e=wd(8,'nobody');cam(540,1130,1.3,560,1120,1.42,sm(a-.4,b+.4,t));den(t,{marks:[1,1,sm(b-.75,b-.45,t)],light:.78,door(){if(t<e+.5)mouse(DX-10+(t-a)*36,DY+122,1.0,{col:p.mice[5],scruff:1,walk:t*8,tilt:14})},chars(){for(let i=0;i<4;i++)mouseF(170+i*125,1330+(i%2)*14,1.2,{col:i==1?p.hero:p.mice[[0,1,2,3][i]],scarf:i==1,open:bk2(t,i),lx:-.2,ly:sm(e-.2,e+.4,t)*2,tilt:(i%2?1:-1)*6*sm(e-.2,e+.4,t),sad:1})}})}],
[9,(t,a,b)=>{const n=sm(wd(9,'noticed')-.15,wd(9,'noticed')+.2,t);cam(470,1150,1.55,480,1185,2.1,sm(a,b+.5,t));den(t,{marks:[1,1,1],light:.85,chars(){mouse(150,1330,1.15,{col:p.mice[0],flip:1,tilt:10});mouse(790,1340,1.1,{col:p.mice[2],flip:-1,tilt:10});mouseF(480,1338,1.25,{col:p.hero,scarf:1,open:1+.25*n,lx:1.6*n,ly:-.2,tilt:lerp(-6,7,n),hop:bump(t,wd(9,'noticed')-.1,wd(9,'noticed')+.2)*12})}})}],
[10,(t,a,b)=>{cam(690,1130,1.3,740,1150,1.55,sm(a-.3,b+.3,t));den(t,{marks:[1,1,1],light:.85,noMoon:1,owlNear:.6,door(){owl(DX+Math.sin(t*1.3)*16,DY+430,1.0,{lx:Math.sin(t*2.2)*.9,ly:.3,tilt:Math.sin(t*1.6)*9,claws:0,blink:Math.abs(t-a-1)<.07?.05:1,g:.5})},chars(){mouse(500,1336,1.15,{col:p.hero,scarf:1,tail:Math.sin(t*2)})}})}],
[11,(t,a,b)=>{const u=(t-a)/(b-a);cam(500,1000,1.0,520,1020,1.1,u);ext(t*3,{moon:[lerp(40,620,u),lerp(520,430,Math.sin(u*Math.PI)),130],door(){mouseF(EX,EY+96,.62,{col:p.hero,scarf:1,lx:-1,open:1.1})},chars(){owl(318,1350,1,{lx:.95,ly:.7,tilt:8+Math.sin(t*1.5)*2,br:Math.sin(t*2),g:.5,blink:Math.abs(t-a-.9)<.07?.05:1})}})}],
[12,(t,a,b)=>{const s=wd(12,'small'),q=sm(a+.05,a+.6,t),n=bump(t,s-.1,s+.18);cam(770,1150,1.6,790,1160,1.95,sm(a-.3,b+.3,t));C.x+=Math.sin(t*70)*5*n;den(t,{marks:[1,1,1],light:.8,noMoon:1,owlNear:1,door(){x.fillStyle=p.owl;x.fillRect(DX-200,DY-200,400,400);at(DX+(1-q)*170-n*10,DY,1,0,()=>{if(!c3())for(let i=0;i<22;i++){const g=i/22*6.28;x.fillStyle=i%2?p.disc:p.owlL;x.fill(ell(Math.cos(g)*122,Math.sin(g)*122,40,15,g))}owlEye(0,0,88,{lx:Math.sin(t*3.2)*.9-.2,ly:.45,g:.7,open:Math.abs(t-a-1.05)<.07?.05:1})})},chars(){mouse(585,1338,1.05,{col:p.hero,scarf:1,open:1.1,tilt:-12,tail:Math.sin(t*4)})}})}],
[13,(t,a,b)=>{const r=wd(13,'reach'),e=sm(a+.1,a+.7,t)*(1-.35*sm(r+.35,b,t)),w=Math.sin(t*11)*.06;cam(640,1160,1.45,620,1170,1.6,sm(a-.3,b+.3,t));den(t,{marks:[1,1,1],light:.8,noMoon:1,owlNear:1,door(){x.fillStyle=p.owl;x.fillRect(DX-200,DY-200,400,400)},chars(){const L=lerp(40,300,e);at(DX+20,DY+30,1,Math.PI+w*.5,()=>{sh(body([[-60,-52],[60,-46],[L*.72,-30],[L*.76,30],[60,46],[-60,52]]),p.owl,{ln:1});const fc=c3()?p.owl:p.beak;sh(curve([[L*.5,-15],[L*.9,-14],[L*.9,14],[L*.5,15]],true,.6),fc,{ln:1});
  for(const k of[-1,0,1])at(L*.88,k*9,1,k*.5+Math.sin(t*13+k)*.13,()=>{sh(curve([[-6,-11],[44,-13],[58,0],[44,12],[-6,11]],true,.8),fc,{ln:1});sh(curve([[50,-8],[76,-6],[98,16],[72,8],[50,9]],true,.7),c3()?'#ffe9c4':'#1d141c',{ln:1,lw:2.6})})});
  mouse(395,1338,1.15,{col:p.hero,scarf:1,open:1.15,tilt:-6,tail:Math.sin(t*4)})}})}],
[14,(t,a,b)=>{cam(400,1130,1.3,420,1130,1.42,sm(a-.3,LN[16][0][1]+1.5,t));talk(t,0)}],
[17,(t,a,b)=>{const g=Math.sin((t-a)*5.2);cam(330,1190,1.75,350,1185,1.95,sm(a-.3,b+.3,t));den(t,{marks:[1,1,1],light:.8,chars(){for(let i=0;i<4;i++)mouseF(110+i*150,1332+(i%2)*14,1.32,{col:p.mice[i],lx:(i%2?-1:1)*2.2*Math.sign(g)*Math.min(1,Math.abs(g)*3),tilt:(i%2?-1:1)*7*g,open:bk2(t,i),sad:1})}})}],
[18,(t,a,b)=>{const k=sm(a+.5,a+1.5,t),gh=sm(wd(18,'killed')-.5,wd(18,'killed')+.4,t);cam(420,1140,1.4,545,1110,1.75,k);C.z+=.12*sm(a+1.5,b,t);den(t,{marks:[1,1,1],light:.72,chars(){for(let i=0;i<3;i++)glow(500+i*34,1042,60,p.mark,.35*gh);
  const go=[[400,{col:p.ghost,prop(){acorn(40,-66,1.1,.3)}}],[540,{col:p.ghost,droop:1,open:.6,tilt:12}],[680,{col:p.ghost,scruff:1}]];go.forEach(([X,o],i)=>{const u=sm(wd(18,'killed')-.5+i*.22,wd(18,'killed')+.3+i*.22,t);if(u>0)mouse(X,1322-Math.sin(t*2+i)*7,1.12,{...o,a:u*.5,flip:-1})});
  crowd(t,{n:3,dx:-60,open:1,lookDown:gh})}})}],
[19,(t,a,b)=>{const h=wd(19,'her'),tn=sm(wd(19,'chose')-.15,wd(19,'chose')+.3,t),z=sm(h-.05,h+.3,t);cam(470,1150,1.35,470,1170,1.62,sm(a,b+.4,t));C.z+=z*.14;den(t,{marks:[1,1,1],light:lerp(.75,.5,z),chars(){for(let i=0;i<5;i++){const X=[165,300,655,790,905][i];mouseF(X,1326+(i%2)*12,1.22,{col:p.mice[i],lx:(X<470?1:-1)*2*tn,open:1,tilt:(X<470?6:-6)*tn,point:tn>.4?(X<470?1:-1):0,red:z})}mouseF(478,1346,1.25,{col:p.hero,scarf:1,open:1.15,sad:1,lx:Math.sin(t*4),tilt:Math.sin(t*2)*3})}});if(z>0)spot(560,1250,560,.7*z)}],
[20,(t,a,b)=>{x.fillStyle=c3()?'#080102':'#05050f';x.fillRect(0,0,W,H);const e=LN[21][0][1],f=1-sm(b-.35,b,t);at(540,1130,1.0+.05*sm(a,b,t),0,()=>{x.globalAlpha=f;for(const k of[-1,1])owlEye(k*105,0,56,{open:Math.abs(t-a-1.25)<.08?.04:1,lx:0,ly:-.4*sm(e-.2,e+.2,t),g:.5});for(const k of[-1,1]){x.fillStyle=c3()?'#080102':'#05050f';x.fill(poly([[k*20,8],[k*30,-46],[k*175,-86],[k*180,-60],[k*95,-32]]))}x.globalAlpha=1})}],
[22,(t,a,b)=>{cam(540,980,1.0,540,1010,1.08,sm(a-.3,b+.5,t));school(t,{chars(){for(let i=0;i<5;i++){const X=((i*260+t*(i%2?-70:80)-a*(i%2?-70:80))%1400+1400)%1400-160;person(X,1345+(i%2)*16,.92,{col:p.coats[i],hair:i,i,dir:i%2?-1:1,arm:[Math.sin(t*5+i)*.3,-Math.sin(t*5+i)*.3]})}}})}],
[23,(t,a,b)=>{const l=sm(wd(23,'picks')-.1,wd(23,'laugh')-.3,t);cam(560,1010,1.05,560,1040,1.18,sm(a-.3,b+.5,t));laughers(t,l,0);spot(800,1000,560,.45*l)}],
[24,(t,a,b)=>{const s=wd(24,'because');cam(330,1000,1.35,310,1010,1.55,sm(a-.3,b+.4,t));laughers(t,1,1,s);spot(560,1000,470,.62)}],
[25,(t,a,b)=>{const c=wd(25,'this');cam(500,1000,1.15,520,1000,1.25,sm(a-.3,b+.4,t));school(t,{chars(){for(let i=0;i<3;i++)person(120+i*140,1335+(i%2)*14,.98,{col:p.coats[i],hair:i,i,t,dir:1,laugh:t<c-.1?1:0,stare:1});person(850,1345,.95,{col:c3()?p.hero:'#8a86a8',skin:c3()?p.hero:p.skin,sad:1,hair:3,dir:-1});person(lerp(730,610,sm(a-.2,a+.5,t)),1356,1.02,{col:c3()?p.hero:'#d9d4e6',skin:c3()?p.hero:p.skin,scarf:1,hair:1,dir:-1,mouth:t>c-.1&&t<b-.1,arm:[1.35*sm(c-.3,c,t),-1.25*sm(c-.2,c+.1,t)],t});bubble(585,722,1.15,()=>cross(1),back(c-.05,c+.25,t))}})}],
[26,(t,a,b)=>{cam(420,980,1.3,430,960,1.5,sm(a-.3,b+.3,t));school(t,{chars(){for(let i=0;i<3;i++)person(155+i*140,1335+(i%2)*14,.98,{col:p.coats[i],hair:i,i,t,dir:.9,stare:1});person(690,1356,1.0,{col:c3()?p.hero:'#d9d4e6',skin:c3()?p.hero:p.skin,scarf:1,hair:1,dir:-1,t,arm:[.3,-.3]})}});spot(560,960,700,.4)}],
[27,(t,a,b)=>{const k=sm(a+.7,wd(27,'cruel'),t);cam(420,960,1.08,420,900,1.12,sm(a,b,t));school(t,{wall(){x.save();x.globalAlpha=.9*k;const o0=p.owl,o1=p.owlD,o2=p.owlL,o3=p.disc,l=p.line,b0=p.beak;const sc=c3()?'#2c0607':'#15132e';p.owl=p.owlD=p.owlL=p.disc=p.line=p.beak=sc;for(const i of[0,2,1])owl([40,430,820][i],1290+(1-k)*260,1.12+(i==1?.22:0),{claws:0,g:.5,lx:.3,ly:.4,tilt:Math.sin(t*2+i)*3,blink:cl(k*2-1)});p.owl=o0;p.owlD=o1;p.owlL=o2;p.disc=o3;p.line=l;p.beak=b0;x.restore()},chars(){for(let i=0;i<4;i++)person(60+i*240,1345+(i%2)*14,.86,{col:p.coats[i],hair:i,i,t,dir:0,laugh:t<a+.9?1:0,sad:k>.5,stare:1})}});spot(540,820,900,.45*k)}],
[28,(t,a,b)=>{const m=wd(28,'them'),l=sm(wd(28,'laughs')-.25,wd(28,'laughs')+.1,t);cam(540,1000,1.05,540,1010,1.22,sm(a-.3,b+.3,t));C.z+=.12*sm(m-.05,m+.25,t);school(t,{chars(){for(let i=0;i<4;i++){const X=[70,235,850,1010][i],d=X<540?1:-1;person(X,1335+(i%2)*14,.98,{col:p.coats[i],hair:i,i,t,dir:d,laugh:l>.5?1:0,arm:d>0?[null,-1.45*l]:[1.45*l,null]})}person(540,1360,.98,{col:c3()?p.hero:'#d9d4e6',skin:c3()?p.hero:p.skin,scarf:1,hair:1,sad:1,t})}});spot(540,1000,520,.6*l)}],
[29,(t,a,b)=>{const u=sm(a+.2,LN[31][0][1]-.35,t),n=3+u*25;cam(560,1040,1.05,590,950,1.22,sm(a,b,t));den(t,{light:.7-.12*u,marks:Array.from({length:28},(_,i)=>cl(n-i)),door(){owl(DX-8,DY+250,.62,{lx:-.4,ly:.7,claws:0,tilt:Math.sin(t*3)*5})},chars(){const left=[.0,.22,.42,.6,.78];for(let i=0;i<5;i++){const g=sm(left[i],left[i]+.2,u);if(g<1)mouse(lerp(300+i*66,860,g),1330+(i%2)*14,1.12,{col:p.mice[(i+1)%6],walk:g>0?t*14:0,tilt:g>0?10:0,a:g>.8?cl((1-g)*5)*.99:1})}mouse(lerp(225,330,sm(.8,1,u)),1342,1.16,{col:p.mice[0],open:bk2(t,1),tilt:6})}})}],
[31,(t,a,b)=>{const s=sm(wd(31,'safe')-.4,wd(31,'safe'),t);cam(430,1090,1.12,420,1120,1.32,sm(a-.3,LN[33][0][1],t));den(t,{light:.72,marks:Array(28).fill(1),chars(){const l=sm(LN[32][0][1]+.2,LN[32][0][1]+.8,t);if(l<.5)mouse(330,1340,1.3,{col:p.mice[0],smile:s>.5,open:s>.6?.1:1,tilt:lerp(8,-8,s),tail:Math.sin(t*2)});else{sleeper(330,1340,1.4,p.mice[0],t);zz(400,1230,t)}}})}],
[33,(t,a,b)=>{const L=wd(33,'landed');if(t<L+.62){const k=sm(a-.1,L+.12,t),d=bump(t,L+.05,L+.4);cam(500,960,1.0,480,1000,1.12,k);C.y+=Math.sin(t*60)*7*d;ext(t,{door(){},chars(){owl(lerp(60,318,k),lerp(560,1350,k),lerp(.7,1.0,k),{flap:k<.96?Math.sin(t*13)*.9:null,lx:.8,ly:.6,g:.6,claws:1,rot:(1-k)*8})}})}
 else{const q=wd(33,'choose'),n=sm(L+.7,L+1.2,t),z=sm(q-.7,q+.1,t);cam(520,1130,1.2,560,1160,1.5,sm(L+.5,q+.4,t));den(t,{light:lerp(.75,.42,n),marks:Array(28).fill(1),noMoon:1,owlNear:1,door(){x.fillStyle=p.owl;x.fillRect(DX-200,DY-200,400,400);at(DX+(1-n)*200,DY,1,0,()=>owlEye(0,0,88,{lx:-.8,ly:.5,g:.9}))},chars(){if(t<q-.12)mouse(400,1340,1.3,{col:p.mice[0],open:1.2,tilt:-8,hop:bump(t,L+.75,L+1.0)*22});else mouseF(400,1340,1.3,{col:p.mice[0],open:1.25,sad:1})}});if(t>q+.42){x.fillStyle='#030104';x.fillRect(0,0,W,H);const o=1-sm(END-.22,END-.1,t);at(540,1000,1.1,0,()=>{for(const k of[-1,1])owlEye(k*105,0,56,{open:o,g:.5*o});for(const k of[-1,1]){x.fillStyle='#030104';x.fill(poly([[k*20,8],[k*30,-46],[k*175,-86],[k*180,-60],[k*95,-32]]))}})}}}],
];
function talk(t){const s=LN[15][0][1],q=LN[16][0][1],on=sm(ws0(14)+.1,ws0(14)+.5,t);den(t,{marks:[1,1,1],light:.9,chars(){for(let i=0;i<4;i++)mouse([60,150,240,325][i],1330+(i%2)*14,1.12,{col:p.mice[i],tilt:-14,open:bk2(t,i),tail:Math.sin(t*2+i)});
 at(585,1338,1,0,()=>{acorn(0,-46,2.2,1.57)});mouse(588,1338-lerp(0,44,on),1.22,{col:p.hero,scarf:1,flip:-1,arm:-.5-Math.sin(t*6)*.25,tail:Math.sin(t*3),tilt:-6+Math.sin(t*7)*3});
 bubble(420,1010,1.12,()=>{x.strokeStyle='#5a4a3a';x.lineWidth=9;x.stroke(ell(44,-14,36,36));at(-40,34,.2,0,()=>{const g=glow;owl(0,0,.75,{g:0,claws:0})});cross(.5+.0)},t<q-.12?back(s-.05,s+.25,t):1-sm(q-.12,q,t));
 bubble(420,1010,1.12,()=>{for(let i=0;i<3;i++){x.strokeStyle='#5a4a3a';x.lineWidth=10;x.lineCap='round';x.stroke(poly2([[-34+i*34,-54],[-38+i*34,26]]))}line([[-70,20],[70,-50]],'#e5342a',15)},back(q-.02,q+.28,t))}})}
function laughers(t,l,you,s=1e9){school(t,{chars(){const v=()=>person(860,1350,.95,{col:c3()?p.hero:'#8a86a8',skin:c3()?p.hero:p.skin,sad:1,hair:3,dir:-1,t});v();for(let i=0;i<4;i++){const y=you&&i==2;person([10,150,330,500][i]+(you?(i==3?-20:0):0),1335+(i%2)*14,y?1.04:.96,{col:y&&!c3()?'#4f79a8':p.coats[i],hair:i,i,t,dir:1,laugh:y?(t<s+.1?l>.5:0):l>.5,sad:y&&t>s+.1,arm:[null,(y&&t>s?-.1:-1.45*l)]})}}})}
let SH;function setup(w,end){LN=w;END=end;SH=SHOTS.map(([l,f],i)=>[Math.max(0,LN[l][0][1]-.07),SHOTS[i+1]?LN[SHOTS[i+1][0]][0][1]-.07:end,f,l]);W1=[];LN.forEach((l,i)=>l.forEach(a=>{if(i!=21)W1.push(a)}))}
let W1;
function frameEp(st,t){S=st;p=PAL[S];x=document.getElementById('c').getContext('2d');if(!grain)mkGrain();x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.shadowColor='transparent';x.fillStyle='#000';x.fillRect(0,0,W,H);
 const s=SH.find(a=>t<a[1])||SH[SH.length-1];s[2](t,s[0],s[1]);const isExt=[0,1,11].includes(s[3])||(s[3]==33&&t<wd(33,'landed')+.62);
 if(isExt)flakes(t);else if(s[3]!=20)for(let i=0;i<26;i++){x.globalAlpha=.25*Math.abs(Math.sin(t*.8+i));x.fillStyle=c3()?'#ffb45a':'#ffe9c0';x.fill(ell((rnd(i)*1080+Math.sin(t*.4+i)*50),(rnd(i+40)*1500+1500-t*16*(1+rnd(i+9)))%1500,2.2+rnd(i+3)*2,2.2+rnd(i+3)*2))}
 x.globalAlpha=1;
 const g=x.createRadialGradient(540,940,560,540,960,1240);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,c3()?'rgba(8,0,2,.75)':'rgba(5,5,22,.66)');x.fillStyle=g;x.fillRect(0,0,W,H);const b=x.createLinearGradient(0,1340,0,1920);b.addColorStop(0,'rgba(0,0,0,0)');b.addColorStop(1,'rgba(5,3,14,.6)');x.fillStyle=b;x.fillRect(0,1340,W,580);
 x.save();x.globalCompositeOperation='overlay';x.globalAlpha=c3()?.13:.05;x.drawImage(grain,0,0);x.restore();
 const e=LN[21];if(t>=e[0][1]-.04&&t<LN[22][0][1]-.07){x.save();x.textAlign='center';x.textBaseline='middle';x.shadowColor='rgba(0,0,0,.8)';x.shadowBlur=20;const f=1-sm(LN[22][0][1]-.4,LN[22][0][1]-.07,t);e.forEach((w,i)=>{const k=sm(w[1]-.04,w[1]+.2,t);if(k<=0)return;x.globalAlpha=k*f;x.font=c3()?'168px Bebas':'800 112px Mont';x.letterSpacing=c3()?'8px':'0px';x.fillStyle=c3()?'#fbeed6':'#fff';x.save();x.translate(540,660+i*(c3()?160:128));x.scale(1.12-.12*k,1.12-.12*k);x.fillText(w[0].toUpperCase(),0,0);x.restore()});x.restore()}
 else if(t<wd(33,'choose')+.75&&!(t>=e[0][1]-.04&&t<LN[22][0][1]-.03))caption(t,W1)}
