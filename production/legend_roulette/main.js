// main.js : sets, shots, captions. window.init() once, then window.frame(t) returns a jpeg (base64)
import * as T from 'three';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {G,V,add,inst,mat,rng,rabbitGeo,rabbitMat} from './kit.js';import {REEL,NAPOLEON,YOU} from './cast.js';
const W=1080,HH=1920,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},out=x=>1-(1-cl(x))**3,TAU=Math.PI*2;
// ---- timing (seconds) ----
const K={fake:2.72,slip:2.98,stop:3.26,name:3.35,close:4.0,field:4.62,wait:6.62,horde:7.12,shout:8.34,run:9.0,end:10.4};
const RED='#ff4438',CYAN='#45c8ff';
const CAPS=[[.1,'YOU JUST','WON'],[.48,'A','DAY'],[.64,'WITH A','LEGEND!'],[1.4,'AND',"IT'S..."],[2.35,'',"IT'S..."],[K.name,'','NAPOLEON?!',1.25],[K.close-.04],[4.65,'NINE','A.M.'],[5.19,'HE TAKES','YOU'],[5.69,'RABBIT','HUNTING.'],[6.52],[6.75,'','WAIT.'],[7.17,'WHY ARE','THEY'],[7.39,'RUNNING AT','US?!'],[8.3],[8.4,'','RETREAT!',1.3],[9.35]];
let R,S,cam,cv,cx,sm,sx,reel,field,pods=[],nap,you,rab,N=230,rs,key,hemi,rim,logo,front;
const ctex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const plane=(p,w,h,tex,x,y,z,o={})=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:true,toneMapped:false,depthWrite:false,...o}));m.position.set(x,y,z);p.add(m);return m};
const ADD={blending:T.AdditiveBlending};
const SP=1.86,NP=REEL.length;
function buildReel(){reel=new T.Group();S.add(reel);
 const wall=ctex(512,512,(c,w,h)=>{c.fillStyle='#4a0a10';c.fillRect(0,0,w,h);for(let y=0;y<8;y++)for(let x=0;x<8;x++)for(let i=0;i<4;i++){c.fillStyle=i%2?'#5d1016':'#360609';(x+y)%2?c.fillRect(x*64+i*16,y*64,15,63):c.fillRect(x*64,y*64+i*16,63,15)}const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'rgba(255,90,70,.45)');g.addColorStop(.5,'rgba(0,0,0,.05)');g.addColorStop(1,'rgba(255,60,50,.35)');c.fillStyle=g;c.fillRect(0,0,w,h)});
 const strip=ctex(64,8,(c,w,h)=>{const g=c.createLinearGradient(0,0,w,0);g.addColorStop(0,'rgba(255,40,30,0)');g.addColorStop(.4,'rgba(255,60,45,.55)');g.addColorStop(.5,'rgba(255,170,150,1)');g.addColorStop(.6,'rgba(255,60,45,.55)');g.addColorStop(1,'rgba(255,40,30,0)');c.fillStyle=g;c.fillRect(0,0,w,h)});
 const cone=ctex(256,512,(c,w,h)=>{c.filter='blur(14px)';const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'rgba(255,215,200,.5)');g.addColorStop(1,'rgba(255,120,100,0)');c.fillStyle=g;c.beginPath();c.moveTo(90,10);c.lineTo(166,10);c.lineTo(236,h-10);c.lineTo(20,h-10);c.fill()});
 const pool=ctex(256,128,(c,w,h)=>{c.translate(w/2,h/2);c.scale(1,.5);const g=c.createRadialGradient(0,0,0,0,0,w/2);g.addColorStop(0,'rgba(255,190,170,.95)');g.addColorStop(.6,'rgba(255,90,70,.6)');g.addColorStop(1,'rgba(255,50,40,0)');c.fillStyle=g;c.fillRect(-w,-h,2*w,2*h)});
 REEL.forEach(([nm,mk],i)=>{const g=new T.Group();reel.add(g);
  const w=plane(g,SP,3.1,wall,0,1.5,-.95,{transparent:false,depthWrite:true});
  for(const s of[-1,1]){plane(g,.13,2.95,strip,s*.73,1.5,-.6,ADD);plane(g,.07,3.06,strip,s*(SP/2-.005),1.5,.55,ADD);add(g,G.box(.035,3.06,.05,.01),'#7a1418',s*(SP/2),1.5,.5,{cast:false})}
  const bar=plane(g,.09,SP,strip,0,3.02,.55,ADD);bar.rotation.z=Math.PI/2;
  add(g,G.box(SP,.5,1.7,.02),'#1b0305',0,-.27,-.1,{rough:.6,cast:false});
  add(g,new T.CylinderGeometry(.34,.34,.03,40),new T.MeshBasicMaterial({color:'#fff6ee',toneMapped:false}),0,2.9,-.1,{cast:false}).scale.z=.5;
  plane(g,1.35,2.8,cone,0,1.45,-.35,{...ADD,opacity:.55});const pl=plane(g,1.5,1.1,pool,0,-.005,.05,ADD);pl.rotation.x=-Math.PI/2;
  // hanging studio mic
  const m=new T.Group();g.add(m);m.position.set(.6,2.12,-.25);add(m,G.cap(.012,.5),'#1b1014',0,.5,0);add(m,G.cyl(.085,.085,.2),'#d8413a',0,.12,0,{metal:1});add(m,G.cyl(.095,.095,.17),'#cfc6c4',0,-.07,0,{metal:1});for(let k=0;k<4;k++)add(m,G.ring(.096,.008),'#7d7372',0,-.13+k*.04,0,{r:[Math.PI/2,0,0]});
  const mkP=win=>ctex(640,150,(c,w,h)=>{c.fillStyle='#160205';c.fillRect(0,0,w,h);c.strokeStyle=win?'#ffd23c':'#b3262a';c.lineWidth=win?9:7;c.strokeRect(5,5,w-10,h-10);c.fillStyle=win?'#ffd23c':'#fff';c.textAlign='center';c.textBaseline='middle';let s=74;do c.font=`900 ${s-=2}px Arch`;while(c.measureText(nm).width>w-70);c.fillText(nm,w/2,h/2+4)});
  const pm=plane(g,1.7,.4,mkP(false),0,3.36,.6),pw=plane(g,1.7,.4,mkP(true),0,3.36,.61);pw.visible=false;
  const ch=mk();g.add(ch.root);ch.root.scale.setScalar(.84);pods.push({g,ch,pm,pw,i})});
 // glowing floor arc, hazard band
 const arc=ctex(1024,128,(c,w,h)=>{for(const[l,a,b]of[[40,.18,14],[18,.4,7],[6,1,1]]){c.filter=`blur(${b}px)`;c.strokeStyle=b==1?'rgba(255,240,232,1)':`rgba(255,80,60,${a+.2})`;c.lineWidth=l;c.beginPath();for(let k=-1;k<3;k++){c.moveTo(k*512,34);c.quadraticCurveTo(k*512+256,100,k*512+512,34)}c.stroke()}});arc.wrapS=T.RepeatWrapping;arc.repeat.x=5;front=plane(reel,SP*10,.62,arc,0,-.16,.85,ADD);
 const haz=ctex(256,32,(c,w,h)=>{c.fillStyle='#0c0103';c.fillRect(0,0,w,h);c.fillStyle='#3d0d10';for(let i=-1;i<9;i++){c.beginPath();c.moveTo(i*32,h);c.lineTo(i*32+16,h);c.lineTo(i*32+32,0);c.lineTo(i*32+16,0);c.fill()}});haz.wrapS=T.RepeatWrapping;haz.repeat.x=12;reel.userData.haz=plane(reel,SP*10,.13,haz,0,-.5,.8,{transparent:false});}
// ---- the field ----
function buildField(){field=new T.Group();S.add(field);const r=rng(11);
 const gm=mat('#6f9a4a',{rough:.95,clear:0});const g=new T.Mesh(new T.PlaneGeometry(160,120),gm);g.rotation.x=-Math.PI/2;g.position.z=-20;g.receiveShadow=true;field.add(g);
 // mown stripes + path
 for(let i=0;i<14;i++){const m=add(field,new T.PlaneGeometry(160,2.6),'#7aa552',0,.004,8-i*5.2,{r:[-Math.PI/2,0,0],rough:.95,clear:0,cast:false})}
 for(const[x,z,a,b,c]of[[-22,-52,24,9,'#5a8a45'],[20,-56,26,12,'#527f42'],[0,-66,34,15,'#487540'],[-44,-44,18,8,'#527f42'],[44,-42,18,7,'#5a8a45']]){const m=new T.SphereGeometry(1,48,24);m.scale(a,b,12);add(field,m,c,x,-1,z,{rough:.95,clear:0,cast:false})}
 // little chateau on the hill
 const h=new T.Group();field.add(h);h.position.set(-7,6.3,-52);h.scale.setScalar(1.5);add(h,G.box(6,3,2.5,.1),'#e6c99b',0,1.5,0);add(h,new T.CylinderGeometry(.01,1.3,2,4),'#3b3452',0,4,0,{r:[0,Math.PI/4,0],s:[2.6,1,1.2]});for(const s of[-1,1]){add(h,G.cyl(.9,.9,4.4),'#dcbd8d',s*3.2,2.2,.2);add(h,new T.ConeGeometry(1.15,2,32),'#3b3452',s*3.2,5.4,.2)}for(let i=0;i<5;i++)add(h,G.box(.5,.9,.1,.03),'#4c5f7d',-2+i,1.7,1.28);
 for(let i=0;i<26;i++){const s=i%2?1:-1,x=s*(6+r()*13),z=-3-r()*36,k=1+r()*.8,t=new T.Group();field.add(t);t.position.set(x,0,z);t.scale.setScalar(k);t.rotation.y=r()*6;add(t,G.cyl(.16,.22,1.4),'#7a4e34',0,.7,0,{rough:.8});const c=['#3f7f3d','#4c8c41','#376f3b'][i%3];for(const[a,b,d,e]of[[0,2.1,0,.95],[.6,1.75,.2,.65],[-.6,1.8,-.1,.7],[.1,2.75,.05,.65]])add(t,G.ball(e,e*.9,e),c,a,b,d,{rough:.8,clear:.1})}
 const fl=inst(field,G.ball(.05,.04,.05),new T.MeshLambertMaterial(),260),M=new T.Matrix4(),C=new T.Color();for(let i=0;i<260;i++){M.setPosition((r()-.5)*22,.04,6-r()*26);fl.setMatrixAt(i,M);fl.setColorAt(i,C.set(['#ffffff','#ffd94f','#ff9fb4'][i%3]))}
 nap=NAPOLEON();you=YOU();field.add(nap.root,you.root);
 // butterfly net held by Napoleon
 const n=new T.Group();nap.up.add(n);nap.net=n;add(n,G.cap(.03,1.7),'#9a6a3c',0,.45,0);add(n,G.ring(.3,.03),'#d9a441',0,1.62,0,{metal:1});const bag=new T.Mesh(new T.SphereGeometry(.29,20,12,0,TAU,0,Math.PI/2),new T.MeshBasicMaterial({color:'#fff',wireframe:true,transparent:true,opacity:.6}));bag.rotation.x=-Math.PI/2;bag.scale.y=1.7;bag.position.y=1.62;n.add(bag);
 rab=inst(field,rabbitGeo(),rabbitMat(),N);const cols=['#ffffff','#fff4e4','#d8b48c','#c9c4cc','#f3dcc0'];rs=[];for(let i=0;i<N;i++){const row=(i/12)|0;rs.push({x:((i%12)-5.5)*1.02+(r()-.5)*.7,z:-row*1.25-(r()*.9),ph:r(),sp:2.4+r()*.9,s:.85+r()*.4});rab.setColorAt(i,C.set(cols[(r()*5)|0]))}}
const mx=new T.Matrix4(),qt=new T.Quaternion(),eu=new T.Euler();
function setRab(i,x,y,z,s,yaw,pitch=0,sq=1){qt.setFromEuler(eu.set(pitch,yaw,0,'YXZ'));mx.compose(V(x,y,z),qt,V(s/Math.sqrt(sq),s*sq,s/Math.sqrt(sq)));rab.setMatrixAt(i,mx)}
function horde(t,zf,keep=()=>true){for(let i=0;i<N;i++){const q=rs[i],u=(t*q.sp+q.ph)%1,h=Math.sin(u*Math.PI);let x=q.x,z=zf+q.z;if(!keep(x,z))x+=100;setRab(i,x,h*.5,z,q.s,Math.sin(q.ph*9)*.12,(.5-u)*.6,.86+.26*h)}rab.instanceMatrix.needsUpdate=true}
function buildLogo(){logo=document.createElement('canvas');logo.width=900;logo.height=400;const c=logo.getContext('2d');c.textAlign='center';c.lineJoin='round';
 const word=(t,f,y,sk,st,sz)=>{c.save();c.translate(450,y);c.transform(1,sk,-.2,1,0,0);c.font=f;for(const[w,col,dy]of[[34,'#1c0003',8],[22,'#b3131a',3],[10,'#fff',0]]){c.strokeStyle=col;c.lineWidth=w;c.strokeText(t,0,dy)}const g=c.createLinearGradient(0,-sz*.75,0,sz*.05);st.forEach(([p,q])=>g.addColorStop(p,q));c.fillStyle=g;c.fillText(t,0,0);c.restore()};
 word('Roulette','900 10px Arch',0,0,[[0,'#fff'],[1,'#fff']],1);c.clearRect(0,0,900,400);
 word('ROULETTE','900 118px Arch',318,0,[[0,'#ffd9d0'],[.45,'#ff6a55'],[.5,'#e01f22'],[1,'#ff7a5c']],118);
 word('Legend','150px Pac',188,-.09,[[0,'#ffffff'],[.45,'#e9dada'],[.52,'#b89a9c'],[1,'#ffffff']],150)}
window.init=async()=>{for(const[n,f]of[['Anton','Anton-Regular'],['Arch','Archivo'],['Pac','Pacifico-Regular']]){const a=new FontFace(n,`url(fonts/${f}.ttf)`,n=='Arch'?{weight:'100 900',stretch:'62% 125%'}:{});await a.load();document.fonts.add(a)}
 R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,HH);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NeutralToneMapping;
 S=new T.Scene();const pm=new T.PMREMGenerator(R);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;cam=new T.PerspectiveCamera(28,W/HH,.1,200);
 key=new T.DirectionalLight('#fff',2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0006;key.shadow.normalBias=.03;key.shadow.radius=5;S.add(key,key.target);hemi=new T.HemisphereLight('#fff','#888',1);S.add(hemi);rim=new T.DirectionalLight('#fff',1);S.add(rim,rim.target);
 buildReel();buildField();buildLogo();cv=document.createElement('canvas');cv.width=W;cv.height=HH;cx=cv.getContext('2d');sm=document.createElement('canvas');sm.width=W/6;sm.height=HH/6;sx=sm.getContext('2d');
 S.userData.red=ctex(8,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);[[0,'#2b0206'],[.18,'#8d0f16'],[.34,'#5d0a10'],[.82,'#3a0508'],[.88,'#150103'],[1,'#080001']].forEach(a=>g.addColorStop(...a));c.fillStyle=g;c.fillRect(0,0,w,h)});
 S.userData.sky=ctex(8,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);[[0,'#6fb4cf'],[.35,'#a9d3d4'],[.6,'#efe3c0'],[1,'#f3dcae']].forEach(a=>g.addColorStop(...a));c.fillStyle=g;c.fillRect(0,0,w,h)})};
function scroll(t){const v=6,d=1.6,D=2.4;let s=t<d?v*t:v*d+D*(1-(1-cl((t-d)/(K.fake-d)))**2.4);s=s-(v*d+D)+NP+4-.02;if(t>K.slip){const u=cl((t-K.slip)/(K.stop-K.slip)),b=1+2.2*(u-1)**3+1.2*(u-1)**2;s=lerp(NP+4-.02,NP+3,b)}return s}
export const _scroll=scroll;window.scrollAt=scroll;
const blink=t=>((t+.35)%2.3)<.11?1:0;
const runPose=(t,f=3.1,a=1)=>{const p=t*f*TAU,F=o=>{const s=Math.sin(p+o),c=Math.cos(p+o);return[0,Math.max(0,c)*.42*a,s*.48*a,Math.max(0,-s)*.9*a]};const l=F(0),r=F(Math.PI);return{bob:.05+Math.abs(Math.sin(p))*.13,fL:[.19,...l.slice(1)],fR:[-.19,...r.slice(1)],tilt:Math.sin(p)*.06}};
window.frame=t=>{const D={rays:0,flash:0,logo:0,tri:0};let shake=0;reel.visible=t<K.field;field.visible=!reel.visible;
 if(reel.visible){S.background=S.userData.red;S.fog=null;S.environmentIntensity=.5;key.color.set('#fff1ea');key.intensity=1.9;key.position.set(1.5,6,8);key.target.position.set(0,1.4,0);Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.5,far:20});hemi.color.set('#ffd2c8');hemi.groundColor.set('#a01818');hemi.intensity=.75;rim.color.set('#ff2a20');rim.intensity=2.2;rim.position.set(-4,3,-3);
  const s=scroll(t),won=t>=K.stop,z=out((t-K.name)/.6);
  for(const p of pods){let o=((p.i-s)%NP+NP*1.5)%NP-NP/2;p.g.position.x=o*SP;p.g.visible=Math.abs(o)<2.2&&(t<K.close||p.i==3);p.pw.visible=won&&p.i==3;p.pm.visible=!p.pw.visible;p.pw.material.opacity=1-ss(K.name+.12,K.name+.3,t);p.pm.material.opacity=t>K.name?p.pw.material.opacity:1;
   const b=Math.sin(t*5+p.i)*.012;if(!(p.i==3&&t>K.name-.05))p.ch.pose({bob:b,look:[p.i%2?.5:-.5,0],brow:p.i%3==0?.5:p.i%3==1?0:.25,mouth:p.i%2?'flat':'smile',blink:p.i==4?blink(t+.8):0,head:[0,Math.sin(t*2+p.i)*.08,0]})}
  front.position.x=reel.userData.haz.position.x=-((s*SP)%(SP*2));front.material.opacity=.85+.15*Math.sin(t*22);
  const N0=pods[3].ch;if(t>K.name-.05){const a=out((t-K.name)/.25),c=t>K.close;N0.pose({bob:Math.sin(a*Math.PI)*.12+Math.sin(t*6)*.01,head:c?[.02,-.16,.13]:[0,.12*a,-.05*a],look:c?[.35,.05]:[.3,0],blink:c&&t>K.close+.12?[0,1]:0,brow:.45,browUp:.35,mouth:c?'smile':'open',open:.8,hL:[.12,.3,.3],pL:[1,-.4,.3],hR:[-.52,.12,.12],pR:[-1,-.1,-.4]})}
  if(t<K.close){const d=lerp(13.2,10.4,z)-Math.max(0,t-K.name)*1.0;cam.position.set(0,1.81-.12*z,d);cam.lookAt(0,1.81-.12*z,0);cam.fov=28;D.rays=z*.8;D.tri=1-z}else{const u=(t-K.close)/(K.field-K.close);cam.fov=28;cam.position.set(.1,1.9,6.5-.45*u);cam.lookAt(0,1.98,0);D.rays=1;D.stars=u}
  D.logo=1;D.flash=cl(1-(t-K.close)/.13)*(t>=K.close-.06?.8:0)}
 else{S.background=S.userData.sky;S.environmentIntensity=.3;S.fog??=new T.Fog('#e9ddb8',26,105);key.color.set('#fff0d4');key.intensity=2.7;hemi.color.set('#cfe6f5');hemi.groundColor.set('#7d8a55');hemi.intensity=.8;rim.color.set('#ffd9a0');rim.intensity=1.1;
  nap.net.visible=t<K.wait;let kx=0,kz=0;
  if(t<K.wait){const u=(t-K.field)/(K.wait-K.field),a=ss(5.62,5.85,t);cam.fov=30;cam.position.set(lerp(.9,.35,out(u)),1.35,lerp(12.2,11.2,out(u)));cam.lookAt(-.12,1.02,0);
   const b=Math.sin(t*4.2)*.015;nap.root.position.set(-.86,0,0);nap.root.rotation.y=.28;nap.root.scale.setScalar(.95);you.root.position.set(.86,0,-.05);you.root.rotation.y=-.25;you.root.scale.setScalar(1);
   const talk=0;nap.pose({bob:b,head:[lerp(-.05,.16,a),lerp(.35,.05,a),0],look:[lerp(.7,.35,a),lerp(0,-.7,a)],brow:.45,mouth:'smile',hR:[-.62,.42+b,.3],pR:[-1,-.6,-.2],hL:[lerp(.5,.62,a),lerp(.1,.38,a),lerp(.1,.55,a)],blink:blink(t+1.4)});nap.net.position.set(-.62,.42,.36);nap.net.rotation.set(.1,0,.12);
   you.pose({bob:-b,head:[lerp(0,.12,a),lerp(-.4,-.12,a),lerp(.06,0,a)],look:[lerp(-.8,-.45,a),lerp(.1,-.75,a)],browUp:.5,brow:-.2,mouth:'flat',blink:blink(t+1.1)});
   for(let i=0;i<N;i++)setRab(i,200,0,0,1,0);const h=out((t-5.35)/.5),hp=t<5.85?Math.abs(Math.sin((t-5.35)/.5*TAU))*.35*(t>5.35):0;setRab(0,lerp(2.6,.0,h),hp,1.35,.82,lerp(-1.5,.25*Math.sin(t*3),ss(5.7,5.95,t)),0,1+.03*Math.sin(t*14));if(t<5.35)setRab(0,200,0,0,1,0);rab.instanceMatrix.needsUpdate=true;kz=0}
  else if(t<K.horde){const u=(t-K.wait)/(K.horde-K.wait);cam.fov=28;you.root.position.set(0,0,0);you.root.rotation.y=.1;you.root.scale.setScalar(1);nap.root.position.set(-1.7,0,-.9);nap.root.rotation.y=.2;cam.position.set(.1,2.0,5.3-.5*ss(0,1,u));cam.lookAt(0,1.72,0);
   you.pose({head:[0,.05,.05],look:[Math.sin(t*50)*.05+.1,.05],wide:1.06,pupil:.72,browUp:1.1,brow:-.6,mouth:'open',open:.38+.3*Math.abs(Math.sin(u*Math.PI*1.2))});nap.pose({head:[0,.1,0],look:[.1,.1],pupil:.8,brow:-.4,browUp:.8,mouth:'flat'});horde(0,-300)}
  else if(t<K.shout){const u=(t-K.horde)/(K.shout-K.horde);cam.fov=34;const zf=lerp(-9,-1.6,u);shake=.012+.03*u;cam.position.set(0,2.75,8-.5*u);cam.lookAt(0,1.75,-3);
   nap.root.position.set(-1.3,0,.1);nap.root.rotation.y=Math.PI-.12;you.root.position.set(1.3,0,.2);you.root.rotation.y=Math.PI+.1;nap.root.scale.setScalar(.95);const j=Math.sin(t*46)*.012;
   nap.pose({bob:j,hR:[-.62,.3,.1],hL:[.62,.3,.1],head:[0,-.12,0]});const w=ss(.1,.35,u);you.pose({bob:-j,head:[0,lerp(.55,.05,ss(.5,.8,u)),0],look:[.6,0],hL:[.55,lerp(.1,.5,w),.25],hR:[-.7,lerp(.1,.72,w),.4],mouth:'open',open:.7});horde(t,zf)}
  else if(t<K.run){const u=(t-K.shout)/(K.run-K.shout),e=out(u*4);cam.fov=30;cam.position.set(.12,1.95,lerp(6.6,5.7,e)-.2*u);cam.lookAt(0,1.85,0);shake=.02*(1-u);nap.root.position.set(0,0,0);nap.root.rotation.y=.08;nap.root.scale.setScalar(.95);you.root.position.set(1.45,0,-1.1);you.root.rotation.y=-.2;
   const o=t<9.05?ss(8.38,8.46,t)*(.75+.25*Math.sin(t*38)):.3;nap.pose({bob:.03*Math.sin(t*40),head:[-.14*e,0,.06*Math.sin(t*22)],look:[0,.05],wide:1.08,pupil:.65,browUp:1.3,brow:-.5,mouth:'open',open:1.25*o+.1,hL:[.72,1.2,.25],hR:[-.72,1.15+.05*Math.sin(t*30),.25],pL:[1,-.2,-.2],pR:[-1,-.2,-.2]});nap.H.userData.hat.position.y=.33+.12*Math.abs(Math.sin(u*Math.PI*2))*(1-u*.4);
   you.pose({look:[-.6,0],browUp:1,brow:-.5,mouth:'open',open:.6,pupil:.75,head:[0,-.3,0]});horde(t,-9+u*2.2)}
  else{const q=t-K.run,z=q*6.2;kz=z;cam.fov=33;cam.position.set(Math.sin(q*2)*.25,1.5,z+8.9+q*.2);cam.lookAt(0,1.4,z);shake=.018;
   nap.root.position.set(-.74,0,z+q*.2);nap.root.rotation.y=.08;you.root.position.set(.85,0,z+q*.1);you.root.rotation.y=-.06;
   nap.pose({...runPose(t,3.3),lean:.16,head:[-.12,0,.07*Math.sin(t*20)],look:[.1,.1],pupil:.7,wide:1.06,browUp:1.2,brow:-.5,mouth:'open',open:1,hL:[.75,1.18+.08*Math.sin(t*21),.1],hR:[-.75,1.18-.08*Math.sin(t*21),.1],pL:[1,-.2,-.2],pR:[-1,-.2,-.2]});nap.H.userData.hat.position.y=.35+.11*Math.abs(Math.sin(t*3.3*TAU));nap.H.userData.hat.rotation.z=.05*Math.sin(t*20);
   const p=t*3*TAU;you.pose({...runPose(t+.1,3),lean:.14,head:[-.05,lerp(-.1,-.55,ss(.45,.75,q)),0],look:[lerp(0,-.8,ss(.4,.7,q)),0],pupil:.78,browUp:.9,brow:-.45,mouth:'open',open:.75,hL:[.5,.38,.12-.38*Math.sin(p)],hR:[-.5,.38,.12+.38*Math.sin(p)],pL:[.4,-.6,-.8],pR:[-.4,-.6,-.8]});horde(t,z-1.6+q*.35)}
  nap.net.visible=t<K.wait;if(t<K.shout){nap.H.userData.hat.position.y=.33;nap.H.userData.hat.rotation.z=0}
  key.position.set(kx+7,9,kz+7);key.target.position.set(kx,0,kz-3);Object.assign(key.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:.5,far:40});rim.position.set(-6,5,kz-8);rim.target.position.set(0,1,kz)}
 cam.position.x+=Math.sin(t*61)*shake;cam.position.y+=Math.sin(t*47+1)*shake;cam.updateProjectionMatrix();key.shadow.camera.updateProjectionMatrix();R.render(S,cam);
 // ---- 2D finish ----
 cx.globalAlpha=1;cx.globalCompositeOperation='source-over';cx.drawImage(R.domElement,0,0);
 sx.filter=reel.visible?'brightness(.95) contrast(1.5) blur(6px)':'brightness(.8) contrast(1.4) blur(7px)';sx.drawImage(cv,0,0,sm.width,sm.height);cx.globalCompositeOperation='screen';cx.globalAlpha=reel.visible?.42:.1;cx.imageSmoothingQuality='high';cx.drawImage(sm,0,0,W,HH);cx.globalAlpha=1;cx.globalCompositeOperation='source-over';
 if(D.rays){const r=rng((t*20)|0);cx.save();cx.translate(W/2,900);cx.globalCompositeOperation='screen';for(let i=0;i<54;i++){const a=r()*TAU,r0=560+r()*260,w=.002+r()*.006;cx.fillStyle=`rgba(255,${90+r()*90|0},${70+r()*60|0},${D.rays*(.3+r()*.5)})`;cx.beginPath();cx.moveTo(Math.cos(a)*r0,Math.sin(a)*r0*1.25);cx.lineTo(Math.cos(a-w)*1500,Math.sin(a-w)*1500);cx.lineTo(Math.cos(a+w)*1500,Math.sin(a+w)*1500);cx.fill()}cx.restore()}
 if(D.logo){cx.drawImage(logo,W/2-370,78,740,329)}
 if(D.tri>0){cx.globalAlpha=D.tri;cx.fillStyle='#ffd23c';cx.strokeStyle='#1c0003';cx.lineWidth=8;for(const[y,s]of[[410,1],[1628,-1]]){cx.beginPath();cx.moveTo(W/2-34,y-15*s);cx.lineTo(W/2+34,y-15*s);cx.lineTo(W/2,y+17*s);cx.closePath();cx.stroke();cx.fill()}cx.globalAlpha=1}
 if(D.stars!=null)for(const[x,y,s,d]of[[150,900,60,0],[925,840,74,.12],[215,1130,42,.25],[900,1120,48,.35]]){const k=out((D.stars-d)/.2)*(.8+.2*Math.sin(t*18+x));if(k<=0)continue;cx.fillStyle='#fff3c4';cx.shadowColor='#ffb43c';cx.shadowBlur=26;cx.beginPath();for(let i=0;i<8;i++){const a=i/8*TAU,r=(i%2?.17:1)*s*k;cx.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}cx.fill();cx.shadowBlur=0}
 if(D.flash>0){cx.fillStyle=`rgba(255,245,240,${D.flash})`;cx.fillRect(0,0,W,HH)}
 const chip=t-K.field;if(chip>=0&&t<K.field+1.5){const k=out(chip/.18);cx.save();cx.translate(lerp(-260,150,k),270);cx.transform(1,0,-.14,1,0,0);cx.fillStyle='#0b2d63';cx.fillRect(6,8,220,88);cx.fillStyle='#1668d8';cx.fillRect(0,0,220,88);cx.fillStyle='#fff';cx.font='52px Anton';cx.textAlign='center';cx.textBaseline='middle';cx.fillText('9:00 AM',110,48);cx.restore()}
 let c;for(const q of CAPS)if(t>=q[0])c=q;if(c&&c.length>1){const hk=t<K.field,p=.92+.08*out((t-c[0])/.08);let s=112*(c[3]||1);cx.save();cx.translate(W/2,hk?1340:1500);cx.transform(p,0,-.2*p,p,0,0);cx.lineJoin='round';cx.textBaseline='middle';cx.textAlign='left';const a=c[1]?c[1]+' ':'';let w;do{cx.font=`${s-=2}px Anton`;w=cx.measureText(a+c[2]).width}while(w>860);const x=-w/2,b=cx.measureText(a).width;cx.strokeStyle='#0a0a14';cx.lineWidth=s*.27;cx.strokeText(a+c[2],x+3,7);cx.strokeText(a+c[2],x,0);cx.fillStyle='#fff';cx.fillText(a,x,0);cx.fillStyle=hk?RED:CYAN;cx.fillText(c[2],x+b,0);cx.restore()}
 return cv.toDataURL('image/jpeg',.94).split(',')[1]};
