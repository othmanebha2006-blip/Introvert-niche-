import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {W,H,K,cl,ss,io,back,mix,bounce} from './common.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z), PI=Math.PI;
let rs=7;const rnd=()=>{rs=(rs*16807)%2147483647;return rs/2147483647};
const C2=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);return c};
const T=(c,srgb=true,rx=1,ry=1)=>{const t=new THREE.CanvasTexture(c);if(srgb)t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t};

export function make3D(style){
const clay=style==='B';
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
R.toneMapping=clay?THREE.NeutralToneMapping:THREE.ACESFilmicToneMapping;R.toneMappingExposure=clay?.92:1.12;
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(32,W/H,.1,80);
// ---- environment light
{const e=new THREE.Scene();const add=(c,i,w,h,x,y,z)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 e.background=new THREE.Color(clay?'#cfc3b8':'#1b1a1d');
 if(clay){add('#fff4e0',5,8,6,-4,7,5);add('#ffd9c0',2,5,8,8,2,3);add('#c8e4ff',2,8,8,-8,1,0)}
 else{add('#ffe2b8',9,3,6,-5,5,4);add('#ffc98a',5,2,7,6,3,3);add('#7fc4c4',3,3,7,5,3,-5);add('#ffffff',5,5,1.2,0,8,1)}
 const p=new THREE.PMREMGenerator(R);S.environment=p.fromScene(e,.03).texture;S.environmentIntensity=clay?.45:.5}
// ---- textures
const noise=C2(512,512,(g,w,h)=>{const d=g.createImageData(w,h);for(let i=0;i<w*h;i++){const v=118+rnd()*20;d.data.set([v,v,v,255],i*4)}g.putImageData(d,0,0);
 if(clay){g.lineWidth=2.2;for(let k=0;k<26;k++){const x=rnd()*w,y=rnd()*h,a=rnd()*6;g.save();g.translate(x,y);g.rotate(a);for(let r=6;r<44;r+=6){g.strokeStyle=`rgba(${rnd()>.5?'60,60,60':'205,205,205'},.32)`;g.beginPath();g.ellipse(0,0,r,r*1.5,0,0,5);g.stroke()}g.restore()}
  for(let k=0;k<40;k++){const x=rnd()*w,y=rnd()*h,r=20+rnd()*50,q=g.createRadialGradient(x,y,0,x,y,r);const v=rnd()>.5?0:255;q.addColorStop(0,`rgba(${v},${v},${v},.22)`);q.addColorStop(1,`rgba(${v},${v},${v},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}}});
const weave=C2(256,256,(g,w,h)=>{g.fillStyle='#777';g.fillRect(0,0,w,h);for(let y=0;y<h;y+=4)for(let x=0;x<w;x+=4){const o=((x+y)/4)%2;g.fillStyle=o?`rgba(255,255,255,${.15+rnd()*.2})`:`rgba(0,0,0,${.15+rnd()*.2})`;g.fillRect(x,y,o?4:3,o?3:4)}});
const marble=(base,vein,n=16)=>C2(1024,1024,(g,w,h)=>{g.fillStyle=base;g.fillRect(0,0,w,h);for(let k=0;k<90;k++){const x=rnd()*w,y=rnd()*h,r=60+rnd()*200,q=g.createRadialGradient(x,y,0,x,y,r);const c=rnd()>.5?'255,255,255':'0,0,0';q.addColorStop(0,`rgba(${c},.05)`);q.addColorStop(1,`rgba(${c},0)`);g.fillStyle=q;g.fillRect(0,0,w,h)}
 for(let k=0;k<n;k++){let x=rnd()*w,y=-20,a=1.1+rnd()*.9;g.strokeStyle=vein;g.globalAlpha=.12+rnd()*.4;g.lineWidth=.6+rnd()*2.4;g.beginPath();g.moveTo(x,y);while(y<h+20){a+=(rnd()-.5)*.5;a=cl(a,.5,2.6);x+=Math.cos(a)*26;y+=Math.sin(a)*26;g.lineTo(x,y)}g.stroke()}g.globalAlpha=1});
const plaid=(b,c1,c2)=>C2(256,256,(g,w,h)=>{g.fillStyle=b;g.fillRect(0,0,w,h);for(const [p,s,c,a] of [[0,64,c1,.62],[128,64,c1,.62],[90,10,c2,.95],[218,10,c2,.95]]){g.fillStyle=c;g.globalAlpha=a;g.fillRect(p,0,s,h);g.fillRect(0,p,w,s)}g.globalAlpha=.12;g.strokeStyle='#000';for(let i=-256;i<256;i+=5){g.beginPath();g.moveTo(i,0);g.lineTo(i+256,256);g.stroke()}g.globalAlpha=1});
// ---- materials
const mat=(c,o={})=>{const m=new THREE.MeshPhysicalMaterial({color:c,roughness:.5,...o});if(clay){m.map=o.map||null;m.roughness=.72;m.metalness=0;m.clearcoat=.12;m.clearcoatRoughness=.6;m.bumpMap=T(noise,false,o.br||1,o.br||1);m.bumpScale=2.2}return m};
const cloth=(c,o={})=>mat(c,{roughness:.86,sheen:.5,sheenRoughness:.5,sheenColor:new THREE.Color(c).lerp(new THREE.Color('#fff'),.35),bumpMap:T(weave,false,14,14),bumpScale:.7,side:2,...o});
const P=clay?{skin:'#f2b48c',skin2:'#eeb091',toga:'#d6402f',tunic:'#fff3df',trim:'#ffc53a',cit:'#fff6e6',citS:'#7fb7e8',wall:'#f4c98a',floor:'#8fcf9a',riser:'#5fa877',hair:'#f07f2a',tile:'#3b6fd1',let:'#fff2c8',red:'#e8372c'}
 :{skin:'#efe6d6',skin2:'#efe6d6',toga:'#8e1420',tunic:'#e9dfcb',trim:'#d9a441',cit:'#e8dfcd',citS:'#d8c7a0',wall:'#2f6a68',floor:'#12302f',riser:'#0f2b2c',hair:'#b5521c',tile:'#0e3a3d',let:'#f0c766',red:'#c81a1a'};
const M={skin:mat(P.skin,{roughness:.28,clearcoat:.7,clearcoatRoughness:.2}),skin2:mat(P.skin2,{roughness:.28,clearcoat:.7,clearcoatRoughness:.2}),
 gold:mat(clay?P.trim:'#e0a63f',{roughness:.26,metalness:1}),steel:mat(clay?'#aab6c4':'#b9bec4',{roughness:.3,metalness:1}),dark:mat(clay?'#4a3730':'#1a1512',{roughness:.5}),
 toga:cloth(P.toga),tunic:cloth(P.tunic),cit:cloth(P.cit),citS:cloth(P.citS),leather:mat(clay?'#8a4b2c':'#5a2f1a',{roughness:.6}),hair:mat(P.hair,{roughness:.7,bumpMap:T(weave,false,6,1),bumpScale:2}),
 red:mat(P.red,{roughness:.35,clearcoat:.6}),wood:mat(clay?'#c98a4b':'#6b4426',{roughness:.6}),
 pants:cloth('#ffffff',{map:T(plaid(clay?'#2fa866':'#2f6b3f',clay?'#ffd23f':'#d2a12e',clay?'#e8372c':'#b3261e'),true,3,2.2)}),
 fur:mat(clay?'#a8653a':'#5b3a22',{roughness:1,bumpMap:T(noise,false,8,8),bumpScale:6}),
 stone:mat('#ffffff',{map:T(clay?C2(8,8,(g)=>{g.fillStyle=P.wall;g.fillRect(0,0,8,8)}):marble('#d9cdb6','#8a7350'),true),roughness:.55}),
 white:mat('#ffffff',{roughness:.3}),black:mat('#1c1412',{roughness:.25})};
const mesh=(g,m,p,sh=true)=>{const o=new THREE.Mesh(g,m);o.castShadow=o.receiveShadow=sh;if(p)p.add(o);return o};
const G=(p,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);p&&p.add(g);return g};
const lathe=(pts,seg=40)=>new THREE.LatheGeometry(new THREE.CatmullRomCurve3(pts.map(([r,y])=>V(r,y,0))).getPoints(36).map(p=>new THREE.Vector2(Math.max(p.x,.0005),p.y)),seg);
const box=(w,h,d,r=.02)=>new RoundedBoxGeometry(w,h,d,clay?5:3,clay?Math.min(r*2.6,Math.min(w,h,d)*.45):r);
const surf=(f,nu,nv,closed=true)=>{const pos=[],uv=[],ix=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const p=f(i/nu,j/nv);pos.push(...p);uv.push(i/nu,j/nv)}for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;ix.push(a,b,c,b,d,c)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();
 if(closed){const n=g.attributes.normal;for(let j=0;j<=nv;j++){const a=j*(nu+1),b=a+nu;const v=V(n.getX(a)+n.getX(b),n.getY(a)+n.getY(b),n.getZ(a)+n.getZ(b)).normalize();n.setXYZ(a,v.x,v.y,v.z);n.setXYZ(b,v.x,v.y,v.z)}}return g};
const tube=(pts,r,m,p)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q=>V(...q))),36,r,12),m,p);
const fat=clay?1.4:1;
// ---- figure
const limb=(p,L,r1,r2,m)=>{const g=lathe([[.001,.0],[r1*.8,-.012],[r1,-L*.18],[r1*1.02,-L*.35],[mix(r1,r2,.75),-L*.7],[r2,-L*.96],[.001,-L]].map(([r,y])=>[r*fat,y]));mesh(g,m,p);return p};
const ball=(p,r,m,y=0)=>{const b=mesh(new THREE.SphereGeometry(r,28,20),m,p);b.position.y=y;return b};
function hand(p,m,s){const g=G(p,0,0,0);const a=ball(g,.042*(clay?1.5:1),m,-.05);a.scale.set(.55,1.1,1);if(!clay)for(let i=0;i<4;i++){const f=mesh(new THREE.CapsuleGeometry(.0105,.062,5,10),m,g);f.position.set(0,-.115+Math.abs(i-1.4)*.006,-.028+i*.019);f.rotation.x=(i-1.5)*-.07;f.rotation.z=.12*s}const th=mesh(new THREE.CapsuleGeometry(clay?.022:.012,.045,5,10),m,g);th.position.set(0,-.05,.052*(clay?1.2:1));th.rotation.x=-.7;return g}
function skirt(m,o){const {y0=1.0,y1=.1,r0=.15,r1=.25,n=13,a=.05}=o;const ph=rnd()*6;return surf((u,v)=>{const t=u*2*PI,k=Math.pow(v,.8);let r=mix(r0,r1,k)*(clay?1.18:1);const f=Math.sin(n*t+ph+Math.sin(t*2)*.9)+.5*Math.sin((n*1.0-5)*t+ph*2);r+=r1*a*f*(.15+k)*(clay?.7:1);if(v>.985)r-=.008;const y=mix(0,y1-y0,v)+(clay?0:.012*Math.sin(3*t+1)*k);return[r*Math.cos(t),y,r*Math.sin(t)*.82]},220,48)}
function sash(p,m,edge){const A=V(-.15,1.07,0),B=V(.175,1.475,0),c=A.clone().add(B).multiplyScalar(.5),d=B.clone().sub(A),h=d.length()/2;d.normalize();const n=V(d.y,-d.x,0);const wd=.12;
 const f=(u,v,ex=0)=>{const t=u*2*PI,s=v*2-1;const out=d.clone().multiplyScalar(Math.cos(t)).add(V(0,0,Math.sin(t)));const base=c.clone().addScaledVector(d,Math.cos(t)*(h+.015)*(clay?1.12:1)).add(V(0,0,Math.sin(t)*.135*(clay?1.3:1)));const w=wd*(1+.35*Math.cos(t+2.6));const bul=.03*Math.sqrt(1-s*s*.96)+.0085*Math.cos(s*PI*4.5+Math.sin(t*2)*.8)*(1-s*s*.5)+ex;const q=base.addScaledVector(n,s*w).addScaledVector(out,bul);return[q.x,q.y,q.z]};
 mesh(surf((u,v)=>f(u,v),140,54),m,p);if(edge)for(const e of[.02,.98])mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([...Array(48)].map((_,i)=>V(...f(i/48,e,.004))),true),140,.0085,8,true),edge,p)}
function fig(o){const f={o};const root=f.root=G(null);const body=f.body=G(root);if(clay)body.scale.set(1.12,.86,1.12);const sk=o.skin||M.skin;
 const hips=f.hips=G(body,0,.95,0),tor=f.torso=G(hips);const T0=G(tor,0,-.95,0);f.T0=T0;
 // torso
 if(!o.onlyPants){const t=mesh(lathe([[.001,.93],[.13,.94],[.142,1.0],[.122,1.12],[.148,1.28],[.165,1.38],[.11,1.455],[.052,1.48],[.046,1.53],[.001,1.54]].map(([r,y])=>[r*(clay?1.12:1),y]),56),o.top||sk,T0);t.scale.z=.74;t.scale.x=1.12;}
 const head=f.head=G(T0,0,1.5,0);if(clay){head.scale.setScalar(1.8);head.position.y=1.44}
 if(!o.onlyPants){const hg=new THREE.SphereGeometry(1,64,48),a=hg.attributes.position;for(let i=0;i<a.count;i++){let x=a.getX(i),y=a.getY(i),z=a.getZ(i);const j=1-.30*Math.pow(cl(-y),1.3);x*=j;z*=j;if(!clay){if(z>0)z*=.93+.10*Math.exp(-(x*x*22+(y+.1)*(y+.1)*9))-.045*Math.exp(-(Math.pow(Math.abs(x)-.38,2)*30+Math.pow(y-.13,2)*40))}a.setXYZ(i,x*.098,y*.135+.13,z*.114+.008)}hg.computeVertexNormals();mesh(hg,sk,head);
  if(!clay){mesh(new THREE.TorusGeometry(.0475,.006,10,40),M.gold,head).rotation.x=PI/2;head.children.at(-1).position.y=.012}
  if(clay){f.eyes=[];for(const s of[-1,1]){const e=ball(head,.026,M.white);e.position.set(s*.037,.15,.103);const pu=ball(e,.0135,M.black);pu.position.set(0,0,.0165);f.eyes.push(e);const br=mesh(new THREE.CapsuleGeometry(.0075,.036,4,10),o.brow||M.dark,head);br.rotation.z=PI/2;br.position.set(s*.038,.192,.112);(f.brows=f.brows||[]).push(br);const er=ball(head,.024,sk);er.position.set(s*.098,.13,0)}const no=ball(head,.021,sk);no.position.set(0,.118,.122);no.scale.set(1,1.1,1);f.mouth=ball(head,.02,M.black);f.mouth.position.set(0,.076,.1);f.mouth.scale.set(1.3,.4,.4)}
  f.arms=[-1,1].map(s=>{const sh=G(T0,s*.192*(clay?1.05:1),1.405,0);ball(sh,.05*fat,o.top||sk);const up=limb(sh,.28,.045,.036,sk);if(o.sleeve){const g=mesh(surf((u,v)=>{const t=u*2*PI,r=(mix(.052,.085,v)+.006*v*Math.sin(t*7))*fat;return[r*Math.cos(t),.045-.2*v,r*Math.sin(t)]},60,14),o.sleeve,sh)}const el=G(sh,0,-.285,0);ball(el,.037*fat,sk);limb(el,.24,.036,.025,sk);const wr=G(el,0,-.245,0);if(!clay)ball(wr,.024,M.gold);hand(wr,sk,s);sh.rotation.z=s*.12;return{sh,el,wr,s}})}
 f.legs=[-1,1].map(s=>{const h=G(hips,s*.082,-.02,0);const kn=G(h,0,-.43,0);const ank=G(kn,0,-.41,0);
  if(!o.onlyPants){if(!o.pants){limb(h,.43,.075,.052,sk);ball(kn,.052*fat,sk);limb(kn,.41,.052,.032,sk)}const ft=mesh(box(.085*fat,.095,.21*(clay?1.2:1),.03),o.shoe||M.leather,ank);ft.position.set(0,-.043,.05)}
  if(o.pants){const th=mesh(surf((u,v)=>{const t=u*2*PI,r=(mix(.098,.093,v)+.02*Math.sin(v*PI)+.005*Math.sin(t*5+v*8))*(clay?1.2:1);return[r*Math.cos(t),.05-.5*v,r*Math.sin(t)]},56,22),M.pants,h);const sn=mesh(surf((u,v)=>{const t=u*2*PI,r=((v<.86?.094+.022*Math.sin(v*PI*1.05):mix(.092,.05,(v-.86)/.14))+.0045*Math.sin(t*6+v*7))*(clay?1.2:1);return[r*Math.cos(t),.03-.43*v,r*Math.sin(t)]},56,30),M.pants,kn);const cu=mesh(new THREE.TorusGeometry(.052*fat,.011*fat,10,30),M.leather,kn);cu.rotation.x=PI/2;cu.position.y=-.39}return{h,kn,ank,s}});
 if(o.pants){const pel=f.pel=mesh(surf((u,v)=>{const t=u*2*PI,r=mix(.142,.165,Math.sin(v*PI*.6))*(v>.8?mix(1,.75,(v-.8)/.2):1)*(clay?1.18:1);return[r*1.13*Math.cos(t),.09-.24*v,r*.76*Math.sin(t)]},60,18),M.pants,hips);const b=mesh(new THREE.TorusGeometry(.147*(clay?1.18:1),.015*fat,12,60),M.leather,hips);b.rotation.x=PI/2;b.scale.set(1.13,.8,1.25);b.position.y=.075;const bk=mesh(box(.055,.05,.02,.008),M.gold,hips);bk.position.set(0,.075,.122*(clay?1.2:1))}
 return f}
const laurel=(h)=>{for(const s of[-1,1])for(let i=0;i<9;i++){const a=s*(.16+i*.24),l=mesh(new THREE.SphereGeometry(.024,14,10),M.gold,h);l.scale.set(.5,1.15,.22);l.position.set(Math.sin(a)*.106,.205+.006*(i%2),Math.cos(a)*.12+.004);l.rotation.set(-.25,a,s*(1.05+.35*(i%2)),'YXZ')}const r=mesh(new THREE.TorusGeometry(.104,.006,8,50),M.gold,h);r.rotation.x=PI/2;r.position.y=.198;r.scale.y=1.12};
function roman(toga,edge,o={}){const f=fig({top:o.tunic||M.tunic,sleeve:o.tunic||M.tunic,...o});f.sk=mesh(skirt(toga,{y0:1.06,y1:.09,r0:.155,r1:.25}),toga,f.hips);f.sk.position.y=.11;
 mesh(surf((u,v)=>{const t=u*2*PI,x=Math.cos(t),top=1.27+.13*x,y=mix(1.0,top,v),r=(.15+.018*Math.sin(v*PI)+.005*Math.sin(v*22+x*4))*(clay?1.17:1);return[r*1.1*x,y,r*.8*Math.sin(t)]},80,40),toga,f.T0);sash(f.T0,toga,edge);return f}
// ---- cast
const emp=roman(M.toga,M.gold);laurel(emp.head);if(clay)for(let i=0;i<34;i++){const a=(i%17)/16*PI*1.35-PI*.675+PI,rr=i<17?.1:.085,b=ball(emp.head,.027,M.dark);b.position.set(Math.sin(a)*rr,(i<17?.17:.215)+.008*(i%3),Math.cos(a)*rr*1.12)}S.add(emp.root);
const barb=fig({pants:true,top:M.leather,skin:M.skin2,brow:M.hair});S.add(barb.root);
{const h=barb.head;const hh=mesh(new THREE.SphereGeometry(1,48,32,0,2*PI,0,PI*.52),M.hair,h);hh.scale.set(.108,.135,.122);hh.position.set(0,.142,-.004);hh.rotation.x=-.32;
 for(let i=0;i<13;i++){const a=PI*.5+.35+(i/12)*(PI*2-.7-PI)+0;const x=Math.cos(a-PI*0)*.095,z=-Math.abs(Math.sin(a))*.09;const s=i<7?-1:1;tube([[s*.09*(1-Math.abs(i%7)/9),.2,-.05-.008*(i%7)],[s*.112*(1-(i%7)/11),.08,-.055-.01*(i%7)],[s*.125*(1-(i%7)/10),-.06,-.035-.012*(i%7)]],.019,M.hair,h)}
 const mz=clay?.125:.118;for(const s of[-1,1]){tube([[0,.092,mz],[s*.032,.095,mz],[s*.06,.07,mz-.018],[s*.078,.005,mz-.022]],.0165,M.hair,h);tube([[s*.01,.09,mz],[s*.04,.082,mz],[s*.063,.04,mz-.014],[s*.07,-.02,mz-.012]],.011,M.hair,h)}
 const cp=mesh(surf((u,v)=>{const t=u*2*PI,r=(mix(.15,.255,Math.pow(v,.6))+.014*v*Math.sin(t*9))*(clay?1.15:1);return[r*1.15*Math.cos(t),1.455-.27*v+.03*Math.cos(2*t)*v,r*.78*Math.sin(t)]},90,20),M.fur,barb.T0);
 const tq=mesh(new THREE.TorusGeometry(.075*(clay?1.2:1),.013,12,50,PI*1.75),M.gold,barb.T0);tq.rotation.set(PI/2+.25,0,-PI*.375+PI*.0);tq.position.set(0,1.485,.012);
 const tu=mesh(skirt(M.citS,{y0:1.12,y1:.84,r0:.165,r1:.225,n:9}),clay?M.citS:M.leather,barb.T0);tu.position.y=1.12}
const cit=roman(M.cit,clay?M.citS:null,{pants:true,tunic:M.cit,brow:M.dark});S.add(cit.root);
{const h=cit.head;const hh=mesh(new THREE.SphereGeometry(1,48,32,0,2*PI,0,PI*.5),M.dark,h);hh.scale.set(.104,.128,.12);hh.position.set(0,.15,-.006);hh.rotation.x=-.28}
function soldier(){const f=fig({top:M.steel,sleeve:M.red,});const p=f.T0;for(let i=0;i<5;i++){const r=mesh(new THREE.TorusGeometry(.15*(clay?1.12:1)+(i==4?.012:0),.021,12,50),M.steel,p);r.rotation.x=PI/2;r.scale.set(1.08,.8,1.35);r.position.y=1.03+i*.062}
 for(const s of[-1,1])for(let i=0;i<3;i++){const q=mesh(new THREE.SphereGeometry(.088*(clay?1.2:1),24,12,0,2*PI,0,PI*.45),M.steel,p);q.position.set(s*(.19+.015*i),1.41-.035*i,0);q.rotation.z=-s*(.5+.15*i)}
 const k=mesh(skirt(M.red,{y0:1.02,y1:.6,r0:.15,r1:.215,n:12}),clay?M.red:M.toga,p);k.position.y=1.02;
 const h=f.head;const d=mesh(new THREE.SphereGeometry(1,48,30,0,2*PI,0,PI*.52),M.steel,h);d.scale.set(.115,.14,.13);d.position.set(0,.145,0);const br=mesh(new THREE.TorusGeometry(.113,.0095,10,50),M.gold,h);br.rotation.x=PI/2;br.scale.y=1.14;br.position.y=clay?.222:.15;if(clay)br.scale.set(.86,.98,1);
 for(const s of[-1,1]){const c=mesh(box(.016,.115,.075,.007),M.steel,h);c.position.set(s*.098,.09,.045);c.rotation.y=s*-.25}
 const cr=mesh(surf((u,v)=>{const a=mix(-.95,1.25,u),r=mix(.135,.215+.008*Math.sin(u*90),v);return[(v<.5?1:1)*0,Math.cos(a)*r+.145,-Math.sin(a)*r*.95]},90,6,false),M.red,h);cr.scale.x=1;for(const s of[-1,1]){const c=mesh(cr.geometry,M.red,h);c.position.x=s*.013}mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([...Array(20)].map((_,i)=>{const a=mix(-.95,1.25,i/19);return V(0,Math.cos(a)*.212+.145,-Math.sin(a)*.2)})),60,.019,10),M.red,h);
 S.add(f.root);
 const sp=f.spear=G(S);const sh=mesh(new THREE.CylinderGeometry(.014*fat,.014*fat,1.9,14),M.wood,sp);const tp=mesh(new THREE.ConeGeometry(.036*fat,.2,4),M.steel,sp);tp.position.y=1.04;tp.scale.z=.4;const rg=mesh(new THREE.CylinderGeometry(.022*fat,.022*fat,.06,14),M.gold,sp);rg.position.y=.93;return f}
const loose=fig({pants:true,onlyPants:true});loose.T0.visible=false;S.add(loose.root);
const s1=soldier(),s2=soldier();
// ---- set
const matF=mat('#ffffff',{map:clay?null:T(marble('#173c3b','#6fa39c',22),true,1,1),roughness:.22,clearcoat:.5,color:clay?P.floor:'#ffffff'});
const floor=mesh(box(16,.3,6,.03),matF,S);floor.position.set(4,-.15,-1.6);
{const r=mesh(box(16,3,.3,.03),mat(clay?P.riser:'#0d2626',{roughness:.4,clearcoat:.4}),S);r.position.set(4,-1.8,1.2);for(let i=-3;i<12;i++){const f=mesh(box(1.15,1.2,.06,.03),mat(clay?'#6dbb86':'#123634',{roughness:.4,clearcoat:.4}),S);f.position.set(i*1.3+.0,-1.0,1.36);if(!clay){const g=mesh(box(1.22,1.27,.03,.01),M.gold,S);g.position.set(i*1.3,-1.0,1.345)}}
 const e=mesh(box(16,.07,.1,.02),clay?M.tunic:M.gold,S);e.position.set(4,-.02,1.38)}
const wallM=mat('#ffffff',{color:clay?'#f7b267':'#ffffff',map:clay?null:T(marble('#255451','#0f2f2e',14),true,2,2),roughness:.6});
const back1=mesh(box(5.2,7,.2,.02),wallM,S);back1.position.set(-1.05,3,-1.9);
// niche (warm curtain / clay sunburst)
{const g=surf((u,v)=>{const x=mix(-1.25,1.25,u);return[x,mix(0,2.36,v),-1.74+.045*Math.sin(u*70)+.015*Math.sin(u*31)]},260,4,false);mesh(g,cloth(clay?'#ff8f5a':'#b8501d',{roughness:.7}),S);
 for(const s of[-1,1]){column(s*1.42,-1.45,2.4)}
 const li=mesh(box(3.4,.2,.75,.03),M.stone,S);li.position.set(0,2.52,-1.5);const l2=mesh(box(3.6,.1,.85,.02),M.stone,S);l2.position.set(0,3.74,-1.5);if(!clay)for(let i=0;i<24;i++){const d=mesh(box(.075,.09,.09,.01),M.stone,S);d.position.set(-1.6+i*.139,3.655,-1.1)}
 const bk=mesh(box(2.75,1.16,.3,.03),clay?M.stone:M.dark,S);bk.position.set(0,3.09,-1.62)}
function column(x,z,h,r=.15){const g=surf((u,v)=>{const t=u*2*PI,q=r*(1-.12*v)*(1-(clay?.03:.06)*Math.abs(Math.sin(t*(clay?5:9))));return[q*Math.cos(t),v*(h-.3)+.15,q*Math.sin(t)]},216,8);mesh(g,M.stone,S).position.set(x,0,z);for(const[y,w,hh]of[[.05,.44,.1],[.125,.37,.06],[h-.12,.36,.07],[h-.045,.46,.09]]){const b=mesh(box(w*r/.15,hh,w*r/.15,.02),M.stone,S);b.position.set(x,y,z)}}
// pedestal
const ped=G(S,.42,0,-.3);{const a=mesh(box(.86,.1,.7,.02),M.stone,ped);a.position.y=.05;const b=mesh(box(.72,.16,.56,.015),clay?mat('#ff6f91'):M.stone,ped);b.position.y=.17;const c=mesh(box(.84,.07,.68,.02),clay?M.tunic:M.gold,ped);c.position.y=.275}
// letter board
const LET={};const face=(ch)=>LET[ch]??=T(C2(256,300,(g,w,h)=>{g.fillStyle=P.tile;g.fillRect(0,0,w,h);if(!clay){const q=g.createRadialGradient(w/2,h/2,10,w/2,h/2,190);q.addColorStop(0,'#1d5a5c');q.addColorStop(1,'#0b2c2f');g.fillStyle=q;g.fillRect(0,0,w,h);g.strokeStyle='#c8963c';g.lineWidth=6;g.strokeRect(12,12,w-24,h-24)}
 g.textAlign='center';g.textBaseline='middle';if(ch===' '){g.translate(w/2,h/2);g.fillStyle=clay?'#ffc53a':'#c8963c';for(let i=0;i<8;i++){g.rotate(PI/4);g.beginPath();g.ellipse(0,-46,14,34,0,0,7);g.fill()}g.beginPath();g.arc(0,0,14,0,7);g.fill()}
 else{g.font=clay?'700 230px Fredoka':'900 215px Cinzel';const red=ch==='n'||ch==='o';g.fillStyle=red?'#ff5a4a':P.let;if(!clay){g.shadowColor='#000';g.shadowOffsetY=5;g.shadowBlur=6}g.fillText(ch.toUpperCase(),w/2,h/2+(clay?12:8))}}),true);
const tiles=[];for(let r=0;r<2;r++)for(let c=0;c<5;c++){const g=G(S,(c-2)*.5,3.36-r*.53,-1.3);mesh(box(.465,.5,.12,.02),clay?mat(P.tile):M.dark,g);const f=mesh(new THREE.PlaneGeometry(clay?.4:.44,clay?.43:.475),mat('#fff',{map:face(' '),roughness:.7,specularIntensity:.25,envMapIntensity:.3}),g);f.position.z=.0615;if(clay)f.material.map=face(' ');tiles.push({g,f,i:r*5+c})}
const SEQ=[[-9,'          '],[.98,'PANTS     '],[2.72,'BARBARIANS'],[5.22,' no  PANTS']];
// red X
const X=G(S,.42,0,.2);for(const s of[-1,1]){const b=mesh(box(.17,1.35,.09,.03),M.red,X);b.rotation.z=s*.72;if(s>0)b.position.z=.012}
// ---- zone 2: city gate
const Z=7;const sky=mesh(new THREE.PlaneGeometry(22,14),new THREE.MeshBasicMaterial({map:T(C2(64,1024,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);(clay?[[0,'#5cc0f0'],[.6,'#a9e2f7'],[1,'#fff1cf']]:[[0,'#0f3f55'],[.45,'#4d8f95'],[.68,'#f3b873'],[1,'#ffdf9f']]).forEach(([a,c])=>q.addColorStop(a,c));g.fillStyle=q;g.fillRect(0,0,w,h)})),toneMapped:false}),S,false);sky.position.set(8,4.2,-16);
for(let i=0;i<7;i++){const m=mesh(new THREE.SphereGeometry(1,40,20),mat(clay?['#7ccf80','#5fb96c'][i%2]:['#3c5a4a','#58705a','#2f4b45'][i%3],{roughness:1}),S,false);m.scale.set(3+rnd()*2,1.1+rnd()*.7,1.5);m.position.set(0+i*2.6,-.3,-11-rnd()*2)}
{const g=mesh(box(14,.2,14,.02),mat(clay?'#a6dc8f':'#8f7a4e',{roughness:1}),S);g.position.set(8,-.22,-9)}
const brick=T(C2(1024,1024,(g,w,h)=>{g.fillStyle=clay?'#c98f55':'#6d5c43';g.fillRect(0,0,w,h);const rh=128;for(let r=0;r<8;r++){let x=-(r%2)*90;while(x<w){const bw=170+((r*37+x*3)%60);const l=clay?68:58+rnd()*12;g.fillStyle=clay?`hsl(${34+rnd()*4},82%,${l+rnd()*5}%)`:`hsl(36,28%,${l}%)`;g.beginPath();g.roundRect(x+5,r*rh+5,bw-10,rh-10,clay?26:7);g.fill();if(!clay){g.fillStyle='rgba(0,0,0,.05)';for(let k=0;k<26;k++)g.fillRect(x+8+rnd()*(bw-24),r*rh+8+rnd()*(rh-24),4+rnd()*16,2+rnd()*8)}x+=bw}}}),true,.42,.42);
{const sh=new THREE.Shape();sh.moveTo(-3.55,0);sh.lineTo(-3.55,4.0);sh.lineTo(5,4.0);sh.lineTo(5,0);sh.lineTo(.85,0);sh.lineTo(.85,1.75);sh.absarc(0,1.75,.85,0,PI,false);sh.lineTo(-.85,0);sh.closePath();const w=mesh(new THREE.ExtrudeGeometry(sh,{depth:.7,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:3,curveSegments:40}),mat('#ffffff',{map:brick,roughness:.9,bumpMap:brick,bumpScale:3}),S);if(clay)w.material.bumpMap=brick;w.position.set(Z,0,-2.9);
 for(let i=0;i<9;i++){const m=mesh(box(.55,.5,.75,.03),w.material,S);m.position.set(Z-3.2+i*.95,4.2,-2.55)}
 for(let i=0;i<13;i++){const a=PI*i/12;const v=mesh(box(.3,.235,.1,.02),M.stone,S);v.position.set(Z+Math.cos(a)*1.0,1.75+Math.sin(a)*1.0,-2.14);v.rotation.z=a}
 const sg=mesh(box(1.7,.52,.12,.03),clay?mat(P.tile):M.stone,S);sg.position.set(Z,3.28,-2.13);const f=mesh(new THREE.PlaneGeometry(1.6,.44),mat('#fff',{map:T(C2(800,220,(g,w,h)=>{g.fillStyle=clay?P.tile:'#cbbd9f';g.fillRect(0,0,w,h);g.fillStyle=clay?P.let:'#7c1414';g.textAlign='center';g.textBaseline='middle';g.font=clay?'700 190px Fredoka':'900 170px Cinzel';g.fillText('ROME',w/2,h/2+10)}))}),S);f.position.set(Z,3.28,-2.066)}
const doors=[-1,1].map(s=>{const p=G(S,Z+s*.85,0,-2.55);const d=mesh(box(.85,2.62,.1,.02),M.wood,p);d.position.set(-s*.425,1.31,0);for(const y of[.4,1.2,2.0]){const b=mesh(box(.8,.09,.13,.02),M.gold,p);b.position.set(-s*.425,y,0)}return{p,s}});
// house
const house=G(S,Z+.76,0,.12);{const w=mesh(box(.62,.48,.5,.015),clay?mat('#fff3df'):M.stone,house);w.position.y=.29;const b=mesh(box(.74,.06,.62,.015),clay?M.citS:M.stone,house);b.position.y=.03;const rf=new THREE.Shape([[-.42,0],[.42,0],[0,.27]].map(p=>new THREE.Vector2(...p)));const rm=mat(clay?'#e8562f':'#a8431f',{roughness:.7});const r=mesh(new THREE.ExtrudeGeometry(rf,{depth:.6,bevelEnabled:true,bevelSize:.015,bevelThickness:.015}),rm,house);r.position.set(0,.545,-.3);for(const s of[-1,1])for(let i=0;i<8;i++){const c=mesh(new THREE.CapsuleGeometry(.022,.44,4,10),rm,house);c.position.set(s*.215,.7,-.27+i*.077);c.rotation.z=s*1.0}
 const d=mesh(box(.15,.28,.03,.01),clay?mat(P.tile):M.dark,house);d.position.set(0,.2,.255);for(const s of[-1,1]){const c=mesh(new THREE.CylinderGeometry(.03,.034,.46,20),M.stone,house);c.position.set(s*.25,.29,.29);const wi=mesh(box(.08,.09,.02,.01),clay?mat('#ffd23f'):M.gold,house);wi.position.set(s*.155,.37,.25)}
 const rp=mesh(new THREE.CylinderGeometry(.012,.012,8,8),clay?M.wood:M.gold,house);rp.position.y=4.8;const hk=mesh(new THREE.TorusGeometry(.05,.013,10,24),M.gold,house);hk.position.y=.85}
// giant sandalled foot
const foot=G(S);{const p=[];const sk=M.skin;const lg=mesh(lathe([[.001,.0],[.17,.02],[.155,.2],[.19,.6],[.27,1.2],[.25,1.8],[.3,2.6],[.001,2.62]]),sk,foot);
 const heel=mesh(new THREE.SphereGeometry(.18,30,20),sk,foot);heel.position.set(0,-.03,.02);const ft=mesh(new THREE.SphereGeometry(1,40,24),sk,foot);ft.scale.set(.185,.125,.42);ft.position.set(0,-.09,-.24);for(let i=0;i<5;i++){const t=mesh(new THREE.CapsuleGeometry(.05-.006*i,.07,8,14),sk,foot);t.rotation.x=PI/2;t.position.set(-.13+i*.066,-.13,-.64+.028*i)}const so=mesh(box(.42,.06,.98,.03),M.leather,foot);so.position.set(0,-.215,-.24);
 for(const[z,r,y]of[[-.42,.185,-.1],[-.2,.19,-.07]]){const b=mesh(new THREE.TorusGeometry(r,.028,10,40),M.leather,foot);b.position.set(0,y,z);b.scale.z=1.4}for(let i=0;i<4;i++){const b=mesh(new THREE.TorusGeometry(.165+.02*i,.022,10,40),M.leather,foot);b.rotation.x=PI/2+(i%2?.16:-.16);b.position.y=.12+i*.15}}
// ---- lights
const key=(x,tx,i,c)=>{const l=new THREE.SpotLight(c,i,0,.5,.6,1.6);l.position.set(x-2.6,6.2,5.2);l.target.position.set(tx,.9,-.6);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.camera.near=2;l.shadow.camera.far=14;l.shadow.bias=-.0004;l.shadow.normalBias=.012;l.shadow.radius=5;S.add(l,l.target);return l};
const k1=key(0,.1,clay?95:165,clay?'#fff3e2':'#ffe0b4'),k2=key(Z,Z,clay?95:170,clay?'#fff3e2':'#ffe0b4');
S.add(new THREE.HemisphereLight(clay?'#fff':'#bfe0e0',clay?'#ffd9b0':'#2a1c14',clay?.75:.35));
for(const x of[0,Z]){const r=new THREE.PointLight(clay?'#ffd0a0':'#5fc7c0',clay?3:9,7,1.6);r.position.set(x+1.9,2.6,-.9);S.add(r)}
const warm=new THREE.PointLight('#ff9a4a',clay?2:7,4,1.6);warm.position.set(0,1.6,-1.0);S.add(warm);
S.background=new THREE.Color(clay?'#ffe2b8':'#0a1717');
// ---- camera path (one unbroken move)
const CP=[[0,[.42,1.1,2.4],[.42,.85,-.3],.02],[.8,[.0,1.5,7.9],[.0,1.28,-.6],0],[1.9,[.03,1.5,7.5],[.03,1.32,-.6],0],[2.85,[.12,1.4,6.9],[.1,1.42,-.6],-.012],[4.0,[.08,1.5,7.5],[.05,1.36,-.6],0],[5.15,[.0,1.45,7.7],[.0,1.32,-.6],0],[5.9,[.05,1.45,7.2],[.05,1.32,-.6],0],[6.5,[Z-.1,1.3,7.2],[Z+.05,1.0,-.6],0],[7.4,[Z+.02,1.25,6.9],[Z+.1,1.02,-.6],0],[8.35,[Z+.1,1.3,7.1],[Z+.06,1.2,-.6],.01],[8.95,[Z-.05,1.45,7.4],[Z,1.2,-1],0],[9.5,[Z,1.65,6.3],[Z,1.5,-2],0],[10.6,[Z,1.6,5.6],[Z,1.5,-2],0]];
function camAt(t){let i=0;while(i<CP.length-2&&t>CP[i+1][0])i++;const a=CP[i],b=CP[i+1],k=(i===6?io:ss)(a[0],b[0],t);const f=(u,v)=>u.map((x,j)=>mix(x,v[j],k));const sh=(bounce(t,K.illegal+.02,16,8)+bounce(t,K.kick,16,8)+.8*bounce(t,K.slam,16,8))*.03;const p=f(a[1],b[1]),q=f(a[2],b[2]);cam.position.set(p[0]+sh,p[1]+sh*.7,p[2]);cam.up.set(Math.sin(mix(a[3],b[3],k)+sh*.15),1,0);cam.lookAt(q[0]+sh,q[1]+sh*.7,q[2])}
const place=(f,x,z,ry,y=0)=>{f.root.position.set(x,y,z);f.root.rotation.set(0,ry,0)};
const arm=(f,i,z,x,el,tw=0)=>{const a=f.arms[i];a.sh.rotation.set(x,tw,a.s*z);a.el.rotation.x=el};
const facec=(f,o)=>{if(!clay)return;const{by=0,br=0,m=[1.3,.4],lx=0,ly=0,e=1}=o;f.brows.forEach((b,i)=>{b.position.y=.192+by;b.rotation.z=PI/2+(i?1:-1)*br});f.mouth.scale.set(m[0],m[1],.4);f.eyes.forEach(v=>{v.scale.set(e,e,1);v.children[0].position.x=lx;v.children[0].position.y=ly})};
function draw(tt){const t=clay?Math.floor(tt*15+1e-6)/15:tt;camAt(tt);
 // board
 for(const q of tiles){let ch=' ',rot=0;for(const[t0,s]of SEQ){const a=t0+q.i*.028,k=cl((t-a)/.3);if(k<=0)continue;const prev=ch,nx=s[q.i];if(prev===nx&&k<1){ch=nx;continue}ch=k<.5?prev:nx;rot=k<1?(k<.5?k*PI:(k-1)*PI):0;if(k>=1)rot=0}q.f.material.map=face(ch);q.g.rotation.x=rot}
 // zone 1
 const idle=Math.sin(t*2.2)*.02;
 const lean=ss(.7,1.25,t)*(1-ss(2.5,2.9,t));const po=ss(4.2,4.7,t);
 place(emp,-.5,-.25,mix(.35,.75,lean)-po*.3);emp.torso.rotation.set(lean*.28,0,idle);emp.head.rotation.set(lean*.12+bounce(t,2.95,6,4)*.1,.35*lean+.45*ss(2.9,3.1,t)*(1-po)+.2*po,.0);
 const no=ss(3.0,3.3,t)*(1-ss(4.1,4.4,t));emp.head.rotation.y+=no*Math.sin((t-3)*13)*.22;
 const thumb=back(4.45,5.0,t);arm(emp,0,.16+.05*lean,-.25-.2*lean,-.9);arm(emp,1,mix(.14+.1*lean,.75,thumb)-.0,mix(-.5-.55*lean,-1.25,thumb)+.5*back(5.2,5.36,t)-.25*no,mix(-1.2+.5*lean,-.35,thumb));
 facec(emp,t<2.9?{by:.012*lean,br:.1,m:[.8,.8],lx:.006}:t<4.2?{by:.02,br:-.2,m:[1.2,1.2],lx:.007,e:1.15}:{by:-.006,br:.45,m:[1.5,t>5?.9:.35],lx:.002});
 // pants -> barbarian lands into them
 const drop=1-Math.pow(cl((t-2.55)/.37),2.2),land=bounce(t,K.barb,7,6);const has=t>2.55;const py=.31;
 const hop=has&&t>3.1&&t<4.1?Math.abs(Math.sin((t-3.1)*8.5))*.05:0;
 place(barb,.42,-.3,mix(-.12,.12,.5+.5*Math.sin(t*1.7)),py+hop);barb.T0.visible=has;barb.T0.position.y=-.95+(t<K.barb?drop*3:0);barb.body.scale.y=(clay?.86:1)*(1-land*.09);
 const spin=back(.0,.9,t);if(t<2.5)barb.root.rotation.y=(1-spin)*-2.2+.25*Math.sin(t*2);
 barb.legs.forEach(l=>{l.h.rotation.z=l.s*(.09);l.ank.visible=has&&t>=K.barb-.02||has});
 arm(barb,0,.55+hop*3,-.05,-1.5,.9);arm(barb,1,.55+hop*3,-.05,-1.5,-.9);if(barb.arms){const u=back(5.36,5.5,t);if(u>0){arm(barb,0,mix(.55,2.4,u),0,mix(-1.5,-.4,u));arm(barb,1,mix(.55,2.4,u),0,mix(-1.5,-.4,u))}}
 barb.head.rotation.set(0,-.3*ss(3.9,4.4,t),hop*2.2*Math.sin(t*8));facec(barb,t<5.3?{by:.008,m:[2,1.1],lx:-.004}:{by:.025,br:-.3,m:[1.3,2],e:1.25,ly:-.004});
 const xk=cl((t-(K.illegal-.2))/.2);X.visible=t>K.illegal-.2;X.position.set(.42,mix(1.4,.82,xk*xk),mix(4.4,.13,xk*xk));X.rotation.z=(1-xk)*1.2;X.scale.setScalar(1+land*0+bounce(t,K.illegal,9,8)*.12);
 // zone 2
 const fear=ss(K.reveal,K.reveal+.15,t),lift=back(K.reveal-.02,K.reveal+.28,t),turn=ss(K.turn-.1,K.turn+.25,t);const kt=cl((t-K.kick)/.95);
 const fx=Math.sin(t*34)*.006*fear*(t<K.kick);
 if(t<K.kick){place(cit,Z-.12+fx,-.25-.35*turn,-.15+turn*PI*.96,0);cit.torso.rotation.set(turn*.2,0,0);cit.root.rotation.x=0}
 else{cit.root.position.set(Z+.05,.95+Math.sin(kt*PI*.6)*2.0,-.6-kt*9.5);cit.root.rotation.set(-kt*11,PI*.96,kt*1.5)}cit.body.position.y=t<K.kick?0:-.95;cit.root.visible=t<K.slam-.02;
 cit.sk.scale.set(1+.42*lift,Math.max(.2,1-.68*lift+.02*Math.sin(t*25)*lift),1+.42*lift);
 {const k=mix(.62,1,cl(lift));cit.legs.forEach(l=>l.h.scale.set(k,1,k));cit.pel.scale.set(mix(.8,1,cl(lift)),1,mix(.75,1,cl(lift)))} // slim under the toga until the reveal
 const hs=ss(K.house,K.house+.2,t)*(1-turn);cit.head.rotation.set(-.25*hs,.55*hs-.5*fear*(1-hs)*(1-turn)*Math.sign(Math.sin(t*9)),0);
 const up=fear*(1-hs*.3);arm(cit,0,mix(.2,.9+.3*kt,up),mix(-.35,-.6,up),mix(-.8,-1.9+1.5*kt,up));arm(cit,1,mix(.2,.9+.8*hs+.3*kt,up),mix(-.35,-.6-.6*hs,up),mix(-.8,-1.9+1.5*hs+kt,up));
 cit.legs.forEach(l=>{l.h.rotation.set(t>K.kick?l.s*.7*Math.sin(t*16)-.2:0,0,l.s*.07);l.kn.rotation.x=t>K.kick?.6:.0+fear*.12});
 facec(cit,t<K.reveal?{m:[1.8,.4],lx:.008*Math.sin(t*6)}:{by:.026,br:-.35,m:[1.2,2.1],e:1.3,lx:hs*.008,ly:hs*.007});
 const go=back(K.spear-.25,K.spear+.12,t),off=ss(K.turn-.15,K.turn+.4,t);[[s1,-1],[s2,1]].forEach(([s,d])=>{const x=Z+d*mix(2.6,d<0?1.0:1.12,go)+d*off*1.7,z=d<0?-.15:-1.0;place(s,x,z,-d*mix(.9,1.1,go)*(1-.4*off),Math.abs(Math.sin(t*14))*.03*(1-go)*(t>6.6));arm(s,0,.2,-.95,-.65);arm(s,1,.25,-.95,-.6);s.legs[0].h.rotation.x=-.1*go;s.legs[1].h.rotation.x=.1*go;facec(s,{by:-.008,br:.4,m:[1.4,.3]});
  const down=go*(1-off);const a=mix(.05,1.42,down);s.spear.position.set(x-d*mix(.1,.12,go),mix(1.15,1.12,go)*(clay?.86:1),z+.33);s.spear.rotation.set(0,0,d*a);s.spear.children.forEach((c,i)=>c.position.y=[0,1.04,.93][i]-mix(.1,.66,down))});
 const hp=cl((t-K.house)/.75),hj=t>K.house-.12&&t<K.house?1:0;house.position.y=hj*.03+hp*hp*hp*6;house.rotation.set(0,-.25+hp*1.2,Math.sin(t*20)*.07*(hp>0)+hj*.05);house.visible=hp<1;
 const wa=ss(K.kick-.42,K.kick-.12,t),st=cl((t-(K.kick-.12))/.12),re=ss(K.kick+.06,K.kick+.34,t);foot.visible=t>K.kick-.42&&re<1;const ang=mix(1.0,mix(.75,-.28,st*st),wa);foot.position.set(Z-.42-re*1.2,mix(3.6,mix(1.35,1.0,st),wa)+re*3.5,mix(3.2,mix(1.6,.18,st*st),wa)+re*1.2);foot.rotation.set(-ang*.6+st*.5*(1-re),-.25,.2);foot.scale.setScalar(.95);
 {const a=K.slam+.08,q=cl((t-a)/.3);loose.root.visible=t>a;place(loose,Z+.05,-1.1,.3,(1-q*q)*3.2);loose.body.scale.y=(clay?.86:1)*(1-bounce(t,a+.3,8,6)*.18);loose.legs.forEach(l=>l.ank.visible=false);loose.root.rotation.z=(1-q)*.8}
 const dk=back(K.slam-.16,K.slam+.05,t);doors.forEach(d=>d.p.rotation.y=d.s*mix(1.75,0,Math.min(dk,1))*-1*-1*-1);
 R.render(S,cam);return R.domElement}
return draw}
