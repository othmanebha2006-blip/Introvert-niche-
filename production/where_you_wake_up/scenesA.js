// =============== A/B : GLOBE ===============
const SB=[88.9,21.9],GC=[540,1050],GR=425,ACC='#ffb03a';let LAND,BORD,INDIA,GSPR={};
function thin(ring,d){const o=[ring[0]];for(const p of ring){const q=o[o.length-1];if(Math.abs(p[0]-q[0])+Math.abs(p[1]-q[1])>d)o.push(p)}if(o.length<4)return null;o.push(ring[ring.length-1]);return o}
function mkGeo(){const O=WORLD.objects.countries,gs=O.geometries.filter(g=>g.id!=='010');const m=topojson.merge(WORLD,gs);
 LAND={type:'MultiPolygon',coordinates:m.coordinates.map(p=>p.map(r=>thin(r,.7)).filter(Boolean)).filter(p=>p.length)};
 BORD=topojson.mesh(WORLD,O,(a,b)=>a!==b);BORD={type:'MultiLineString',coordinates:BORD.coordinates.map(r=>thin(r,.5)||r)};INDIA=topojson.feature(WORLD,O.geometries.find(g=>+g.id===356))}
const proj=l=>d3.geoOrthographic().scale(GR).translate(GC).rotate([-SB[0]+l,-13,8]).clipAngle(90).precision(.6);
const PAL={A:{a:'#39e6d8',hi:'#c9fff6',land:'#0e4a50',sea0:'#0a3038',sea1:'#020a10',atm:'#1fb8b4'},B:{a:'#ff3b30',hi:'#ffb09a',land:'#3d0b10',sea0:'#24060b',sea1:'#080104',atm:'#ff2a22'}};
function globe(g,l,P,bord,full){const[x,y]=GC,R=GR;
 g.save();g.globalCompositeOperation='screen';g.fillStyle=rad(g,x,y,R*.95,R*1.45,0,P.atm+'b0',.12,P.atm+'60',.45,P.atm+'1c',1,P.atm+'00');g.fillRect(x-R*1.5,y-R*1.5,R*3,R*3);g.restore();
 g.fillStyle=rad(g,x-R*.35,y-R*.45,R*.1,R*1.35,0,P.sea0,1,P.sea1);g.beginPath();g.arc(x,y,R,0,TAU);g.fill();
 const p=proj(l),gp=d3.geoPath(p,g);g.save();g.beginPath();g.arc(x,y,R,0,TAU);g.clip();
 g.lineWidth=1.2;g.strokeStyle=P.a+'22';g.beginPath();gp(GRAT);g.stroke();
 const lp=new Path2D(gp.context(null)(LAND)||'');g.fillStyle=P.land;g.fill(lp);g.lineJoin='round';g.strokeStyle=P.a+'30';g.lineWidth=13;g.stroke(lp);g.strokeStyle=P.a+'70';g.lineWidth=6;g.stroke(lp);
 if(bord>0){g.globalAlpha=bord;g.strokeStyle=P.a+'80';g.lineWidth=1.6;g.stroke(new Path2D(gp(BORD)||''));g.globalAlpha=1}
 g.strokeStyle=P.hi;g.lineWidth=2.3;g.stroke(lp);
 if(full){const ip=new Path2D(gp(INDIA));g.strokeStyle='#ff7a2a';g.lineWidth=30;g.globalAlpha=.35;g.stroke(ip);g.lineWidth=16;g.stroke(ip);g.globalAlpha=1;g.fillStyle=rad(g,...p(SB),10,330,0,'#fff1c4',.25,'#ffb347',.8,'#ff6a2a');g.fill(ip);g.strokeStyle='#fff6e0';g.lineWidth=3.5;g.stroke(ip)}
 // terminator shade + lit limb
 g.fillStyle=rad(g,x-R*.4,y-R*.5,R*.5,R*1.75,0,'#00000000',.55,'#00000070',1,'#000000f0');g.fillRect(x-R,y-R,2*R,2*R);
 g.restore();g.save();g.beginPath();g.arc(x,y,R,0,TAU);g.clip();g.globalCompositeOperation='screen';g.fillStyle=rad(g,x+34,y+46,R*.9,R*1.14,0,P.a+'00',.5,P.a+'50',1,P.hi);g.fillRect(x-R,y-R,2*R,2*R);g.restore()}
let GRAT;
function space(n,c0,c1,c2,st){layer(n,g=>{g.fillStyle=grad(g,0,H,0,c0,.55,c1,1,c0);g.fillRect(0,0,W,H);g.globalCompositeOperation='screen';g.fillStyle=rad(g,540,1000,100,1100,0,c2,1,c2+'00');g.fillRect(0,0,W,H);const r=rng(11);for(let i=0;i<190;i++){const x=r()*W,y=r()*H,s=r();g.globalAlpha=.25+s*.7;g.fillStyle=st;g.beginPath();g.arc(x,y,.8+s*s*2.4,0,TAU);g.fill()}g.globalAlpha=1})}
// the blade: leaf-shaped knife, tip at 0,0, pointing down
function blade(g,x,y,rot,c,hi,s=1){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);
 const st=sh([[0,0,1],[24,-46],[37,-112],[33,-172],[21,-214,1],[-21,-214,1],[-33,-172],[-37,-112],[-24,-46]]),half=sh([[0,0,1],[24,-46],[37,-112],[33,-172],[21,-214,1],[0,-214,1]]);
 if(g.globalAlpha>.5)glow(g,0,-110,190,c,.5);g.fillStyle='#e9fffb';g.fill(st.p);g.fillStyle='#04090c';g.save();g.clip(st.p);g.fillStyle=c;g.fill(half.p);g.fillStyle='#05090dcc';g.fill(half.p);g.restore();stroke(g,[[0,-6],[0,-120],[0,-208]],[1,5,3],hi);
 const gd=sh([[-58,-222],[-50,-238],[0,-232],[50,-238],[58,-222],[40,-208],[0,-212],[-40,-208]]);const h=sh([[-15,-232],[-20,-270],[-15,-316],[-21,-346],[0,-366],[21,-346],[15,-316],[20,-270],[15,-232]]);
 sil(g,h,'#05080b',rim(5,3,hi,1));sil(g,gd,'#05080b',rim(4,4,hi,1));for(let i=0;i<4;i++)stroke(g,[[-17,-254-i*18],[0,-250-i*18],[17,-256-i*18]],[1,4,1],c);g.restore()}
function shotA(t){const z=1+t*.03;const u=cl(t/2.12),l=-(400*(1-u)**2.2)-0;put(X,'spA');
 cam(X,z,1,g=>{globe(g,l,PAL.A,io(ph(t,1.1,2))*.8);flies(g,t,31,16,'#39e6d8',[40,500,1040,1600],.7);
  const p=proj(0)(SB);let y=742+Math.sin(t*5)*9,rot=.05*Math.sin(t*7.3)+.025*Math.sin(t*17);const up=io(ph(t,1.62,1.98)),dn=in3(ph(t,1.98,2.235));y-=up*16;rot*=1-up;y=lerp(y,p[1],dn);
  if(dn>0&&dn<1)for(let i=1;i<7;i++){g.globalAlpha=.1;blade(g,540+(p[0]-540)*dn,y-i*26*dn,rot,'#39e6d8','#dffffa',.92)}g.globalAlpha=1;blade(g,540+(p[0]-540)*dn,y,rot,'#39e6d8','#dffffa',.92)},540,900);
 finish(t,.55,.45);text('Where do you wake up',540,212,88,700,'#fff');text('this time?',540,318,104,800,'#5ff5e6',{glowc:'rgba(30,220,205,.65)'})}
function shotB(t){const k=t-2.25,z=1.06+.10*out3(ph(k,0,.35))+k*.045,sk=Math.exp(-k*9)*22;put(X,'spB');X.save();X.translate(Math.sin(k*70)*sk,Math.cos(k*83)*sk);
 cam(X,z,1,g=>{put(g,'glB');const p=proj(0)(SB);
  g.save();g.beginPath();g.arc(...GC,GR,0,TAU);g.clip();for(let i=0;i<4;i++){const q=(k/1.15-i*.33);if(q<0)continue;const f=q%1.32;if(f>1)continue;g.globalAlpha=(1-f)**1.4;g.strokeStyle=i%2?'#ffd9a0':'#ff5a40';g.lineWidth=lerp(11,2,f);g.beginPath();g.ellipse(p[0],p[1],20+f*330,(20+f*330)*.94,0,0,TAU);g.stroke()}g.restore();
  glow(g,p[0],p[1],150+Math.sin(k*8)*14,'#ff9a4a',.75);
  const r=rng(9);for(let i=0;i<26;i++){const a=-Math.PI*r(),v=260+r()*520,q=k*1.5;if(q>1)break;glow(g,p[0]+Math.cos(a)*v*out3(q),p[1]+Math.sin(a)*v*out3(q)+q*q*240,(6+r()*12)*(1-q)+2,'#ffb060',1-q)}
  blade(g,p[0],p[1]+7,.16*Math.exp(-k*5)*Math.sin(k*48)+.05,'#ff5a3a','#ffe2cc')},540,980);X.restore();
 finish(t,.6,.5);const a=ph(t,2.42,2.62);if(a>0)text('INDIA',540,330,236,800,'#fff',{sc:lerp(.5,1,back(a,2.4)),a:cl(a*4),ls:10,glowc:'rgba(255,70,40,.75)'});const b=ph(t,2.98,3.16);if(b>0)text('The Sundarbans',540,446,92,700,'#ffb547',{sc:lerp(.8,1,back(b,2)),a:cl(b*3)});
 const fl=Math.exp(-k*9);if(fl>.02){X.globalCompositeOperation='screen';X.fillStyle=`rgb(${255*fl**.55|0},${245*fl**2|0},${225*fl**2.3|0})`;X.fillRect(0,0,W,H);X.globalCompositeOperation='source-over'}}
