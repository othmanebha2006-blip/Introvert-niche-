// reel.js : the red spin machine, its logo and small texture helpers (shared by all episodes)
import * as T from 'three';import {G,add} from './kit.js';
export const ctex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
export const plane=(p,w,h,tex,x,y,z,o={})=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:true,toneMapped:false,depthWrite:false,...o}));m.position.set(x,y,z);p.add(m);return m};
export const ADD={blending:T.AdditiveBlending};
export const SP=1.86;
export function buildReel(S,REEL){const pods=[];let front;const reel=new T.Group();S.add(reel);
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
 const haz=ctex(256,32,(c,w,h)=>{c.fillStyle='#0c0103';c.fillRect(0,0,w,h);c.fillStyle='#3d0d10';for(let i=-1;i<9;i++){c.beginPath();c.moveTo(i*32,h);c.lineTo(i*32+16,h);c.lineTo(i*32+32,0);c.lineTo(i*32+16,0);c.fill()}});haz.wrapS=T.RepeatWrapping;haz.repeat.x=12;reel.userData.haz=plane(reel,SP*10,.13,haz,0,-.5,.8,{transparent:false});return{reel,pods,front}}
export function buildLogo(top='Legend'){const logo=document.createElement('canvas');logo.width=900;logo.height=400;const c=logo.getContext('2d');c.textAlign='center';c.lineJoin='round';
 const word=(t,f,y,sk,st,sz)=>{c.save();c.translate(450,y);c.transform(1,sk,-.2,1,0,0);c.font=f;for(const[w,col,dy]of[[34,'#1c0003',8],[22,'#b3131a',3],[10,'#fff',0]]){c.strokeStyle=col;c.lineWidth=w;c.strokeText(t,0,dy)}const g=c.createLinearGradient(0,-sz*.75,0,sz*.05);st.forEach(([p,q])=>g.addColorStop(p,q));c.fillStyle=g;c.fillText(t,0,0);c.restore()};
 word('Roulette','900 10px Arch',0,0,[[0,'#fff'],[1,'#fff']],1);c.clearRect(0,0,900,400);
 word('ROULETTE','900 118px Arch',318,0,[[0,'#ffd9d0'],[.45,'#ff6a55'],[.5,'#e01f22'],[1,'#ff7a5c']],118);
 word(top,'150px Pac',188,-.09,[[0,'#ffffff'],[.45,'#e9dada'],[.52,'#b89a9c'],[1,'#ffffff']],150);return logo}
