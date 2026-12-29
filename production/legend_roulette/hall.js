// hall.js : room full of songwriters + its shots (37.58, 67.72, 74.0). Grid, wall and camera keys solved from the reference video.
import {S,cam,D,ch,V,T,G,add,rng,bake,setLow,ctex,plane,ADD,PI,TAU,sin,cl,lerp,ss,grd,C,LET,light,hide,sets,M4} from './core.js';
import {EP} from './episode.js';import {CREW as CREW0} from './cast_rap.js';
const CREW=EP.crew||CREW0,DX=2.37,DZ=3.6,WZ=-21.6,SV=3.3,FOV=47.02,ROWS=6,basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
const SEQ=[0,2,3,4,5,7,6,0,8,9,1],kind=(r,c)=>SEQ[(((c+2*r)%11)+11)%11],lidY=.94,lidZ=1.47;let BG;
const build=i=>{const c=CREW[i]();c.root.traverse(m=>{if(m.userData.surf){m.rotation.z+=.19;m.position.y+=.045;m.rotation.x-=.06;m.scale.setScalar(.955)}if(m.isMesh&&m.material.color?.getHexString()=='4c9b3a'){m.material=m.material.clone();m.material.color.set('#50864a')}});return c};
export function hall(){const g=sets.hall=new T.Group(),near=ch.hallNear=[],r=rng(4);BG=new T.Color('#232841');
 // floor, backdrop, wall with pillars, neon and waveform screens
 const ft=ctex(256,256,(c)=>{c.fillStyle='#2e1f1e';c.fillRect(0,0,256,256);c.fillStyle='#251718';c.fillRect(0,0,256,4);c.fillRect(0,0,4,256)});ft.wrapS=ft.wrapT=T.RepeatWrapping;ft.repeat.set(60,60);add(g,new T.PlaneGeometry(96,96),basic('#fff',{map:ft}),.5,0,-10,{r:[-PI/2,0,0],cast:false,recv:false});
 const bt=ctex(512,8,(c)=>{c.fillStyle='#232841';c.fillRect(0,0,512,8);const q=rng(3);for(let i=0;i<20;i++){c.fillStyle=q()<.5?'#20263e':'#282f4a';c.fillRect(i*26+q()*9,0,1.6,8)}});bt.wrapS=T.RepeatWrapping;bt.repeat.x=5;add(g,new T.PlaneGeometry(130,60),basic('#fff',{map:bt}),0,20,WZ-9,{cast:false,recv:false});
 add(g,new T.PlaneGeometry(80,4.67),basic('#1b2340'),0,2.335,WZ-.1,{cast:false,recv:false});const wp=basic('#252d4c'),pf=basic('#583630'),nm=basic('#49dcfd');
 const wt=ctex(512,320,(c)=>{const q=rng(12);c.fillStyle='#050817';c.fillRect(0,0,512,320);c.fillStyle='#56b4f0';for(let k=0;k<2;k++)for(let i=0;i<78;i++){const b=(i+.5)/78,e=(1-Math.abs(b*2-1))**.75,h=5+130*e*(.18+.82*Math.abs(sin(b*19+k*2)))*(.45+.55*q());c.globalAlpha=.7+.3*q();c.fillRect(14+k*248+i*3,160-h/2,2,h)}});
 for(let i=-7;i<=7;i++){const x=i*SV-.1;add(g,G.box(.04,4.67,.03,.01),nm,x,2.335,WZ+.16,{cast:false});plane(g,.75,4.6,ch.nglow??=ctex(64,4,(c)=>{const d=c.createLinearGradient(0,0,64,0);d.addColorStop(0,'rgba(40,120,255,0)');d.addColorStop(.5,'rgba(40,110,255,.13)');d.addColorStop(1,'rgba(40,120,255,0)');c.fillStyle=d;c.fillRect(0,0,64,4)}),x,2.335,WZ+.01,ADD);
  add(g,G.box(.44,4.7,.2,.02),pf,x+SV/2,2.34,WZ+.03,{cast:false,recv:false});plane(g,2.55,1.72,wt,x,2.15,WZ+.12,{transparent:false,depthWrite:true})}
 add(g,G.box(80,.085,.05,.01),nm,0,3.736,WZ+.22,{cast:false});const hg=ctex(4,64,(c)=>{const d=c.createLinearGradient(0,0,0,64);d.addColorStop(0,'rgba(30,110,255,0)');d.addColorStop(.5,'rgba(30,110,255,.16)');d.addColorStop(1,'rgba(30,110,255,0)');c.fillStyle=d;c.fillRect(0,0,4,64)});plane(g,80,1.1,hg,0,3.736,WZ+.2,ADD);
 // slots
 const all=[];for(let z=0;z<ROWS;z++)for(let x=-2-Math.ceil(z*.75);x<=3+Math.ceil(z*.75);x++)all.push([x,z,r()*6]);const isNear=([x,z])=>z<2&&Math.abs(x)<2,far=all.filter(s=>!isNear(s));
 const IM=(geo,m,list,sh)=>{const a=new T.InstancedMesh(geo,m,list.length);a.frustumCulled=false;a.castShadow=!!sh;a.receiveShadow=!!sh;a.userData.L=list;list.forEach((s,i)=>a.setMatrixAt(i,M4.makeTranslation(s[0]*DX,0,-s[1]*DZ)));g.add(a);return a};
 const vm=new T.MeshStandardMaterial({vertexColors:true,roughness:.6,envMapIntensity:.5}),skinM=new T.MeshPhysicalMaterial({vertexColors:true,roughness:.62,clearcoat:.08,clearcoatRoughness:.5,envMapIntensity:.45});
 // desk, laptop base, cup, chair
 let o=new T.Group();add(o,G.box(2.02,.13,1.2,.045),'#7c4a3a',0,.865,1.085);add(o,G.box(1.1,.035,.66,.012),'#c4d2e2',0,.948,1.15);add(o,G.box(.88,.012,.42,.004),'#141b2c',0,.968,1.12);
 add(o,G.cyl(.125,.098,.36,20),'#d8bd98',-.77,1.11,1.2);add(o,G.cyl(.128,.112,.17,20),'#7e4430',-.77,1.12,1.2);add(o,G.cyl(.138,.138,.07,20),'#18202f',-.77,1.3,1.2);add(o,G.cyl(.115,.12,.05,20),'#18202f',-.77,1.355,1.2);
 add(o,G.box(1.06,1.05,.12,.055),'#1a1d2c',0,1.0,-.42);add(o,G.box(.85,.12,.8,.05),'#1a1d2c',0,.5,-.05);add(o,G.cyl(.05,.05,.4,10),'#14161f',0,.28,-.05);for(let i=0;i<5;i++){const a=i/5*TAU+.3;add(o,G.box(.07,.06,.5,.02),'#14161f',sin(a)*.24,.1,-.05+Math.cos(a)*.24,{r:[0,a,0]});add(o,G.ball(.06,.06,.06),'#14161f',sin(a)*.46,.06,-.05+Math.cos(a)*.46)}
 IM(bake(o),vm,all,1);
 o=new T.Group();for(const s of[-1,1]){add(o,G.box(.14,.8,1,.02),'#17385c',s*.78,.4,1.1);add(o,G.box(.135,.79,.02,.005),'#0c1320',s*.78,.4,1.605)}ch.hallLegs=IM(bake(o),basic('#fff',{vertexColors:true}),all);
 const sh=ctex(64,64,(c)=>{const d=c.createImageData(64,64);for(let i=0;i<4096;i++){const x=Math.abs((i%64)-31.5)/31.5,y=Math.abs((i/64|0)-31.5)/31.5;d.data.set([8,4,6,190*(1-ss(.45,1,x))*(1-ss(.35,1,y))],i*4)}c.putImageData(d,0,0)}),sg=new T.PlaneGeometry(2.7,2.9);sg.rotateX(-PI/2);sg.translate(0,.012,.75);IM(sg,basic('#fff',{map:sh,transparent:true,depthWrite:false}),all);
 o=new T.Group();add(o,G.box(1.12,.74,.04,.03),'#1b3250',0,.37,0);add(o,G.box(1.1,.72,.01,.004),'#445068',0,.37,-.022);add(o,G.ring(.072,.02),'#c9d8ea',0,.36,.024);ch.hallLid=IM(bake(o),vm,all,1);
 // people: the six nearest are real animated characters, the rest are baked low-poly instances in four poses
 setLow(true);ch.sea=[];for(let i=0;i<10;i++){const L=far.filter(s=>kind(s[1],s[0])==i);if(!L.length)continue;const c=build(i);ch.sea.push(['type','mid','up','rest'].map((p,j)=>{c.root.scale.setScalar(SC);c.pose(POSE(p,0,i));const m=IM(bake(c.root),skinM,L);return m}))}setLow(false);
 for(const s of all.filter(isNear)){const c=build(kind(s[1],s[0]));g.add(c.root);c.root.scale.setScalar(SC);c.root.position.set(s[0]*DX,0,-s[1]*DZ);near.push([c,s])}}
const TY={hL:[.27,.42,.47],hR:[-.27,.42,.47],pL:[1,.35,.05],pR:[-1,.35,.05]},UPP={hL:[.66,1.26,.12],hR:[-.66,1.26,.12],pL:[1,-.8,0],pR:[-1,-.8,0]};
const SC=1.035,FEET={fL:[.23,0,.42,0],fR:[-.23,0,.42,0]};
// k: 0 typing .. 1 arms up ; q: 0 leaning over the laptop .. 1 sitting up
function mix(k,q,t,p,yaw,dn=.03){const h=(a,b)=>a.map((v,i)=>lerp(v,b[i],k)+(i==1?sin(PI*k)*.12:i==2?sin(PI*k)*.12:0));return{...FEET,lean:lerp(.17,0,k),bob:-.135+.1*q+k*.05*Math.abs(sin(t*7.5+p)),hL:h(TY.hL,UPP.hL),hR:h(TY.hR,UPP.hR),pL:h(TY.pL,UPP.pL),pR:h(TY.pR,UPP.pR),head:[lerp(lerp(dn,-.1,q),.02,k)+.015*sin(t*2+p),yaw+.05*sin(t*.9+p),.03*sin(t*1.3+p)],look:[yaw*.6,lerp(-.12,.1,Math.max(k,q))],mouth:k>.5?'o':'flat',mouthW:k>.5?1.1:.5,open:1,brow:.05,browUp:k*.4,blink:((t+p*1.7)%3.1)<.1?1:0}}
const POSE=(p,t,i)=>mix({type:0,mid:.45,up:1,rest:0}[p],p=='rest'?1:0,t+i*.7,i,.12*sin(i*2.4));
export function sea(t,k,q,lid){const j=q>.5?3:k<.2?0:k<.75?1:2;for(const s of ch.sea)s.forEach((m,n)=>{m.visible=n==j;if(m.visible&&j==2){m.userData.L.forEach((a,i)=>m.setMatrixAt(i,M4.makeTranslation(a[0]*DX,.05*Math.abs(sin(t*7.5+a[2])),-a[1]*DZ)));m.instanceMatrix.needsUpdate=true}});
 for(const[c,s]of ch.hallNear){const p=s[2];const f=s[0]==0&&s[1]==0;c.pose({...mix(k,q,t,p,f?(t<43.6?-.13:.02):.12*sin(p*3),f&&t<40?lerp(-.12,.14,ss(37.9,38.9,t))*.6+.08:f&&t>70?-.08:.03),...(f&&t<43.6?{headOff:[.045,0,0]}:{}),...(k>.4&&!f?{mouth:'o'}:{}),...(ch.hallMix?.(p,f)||{})});if(f&&t<43.6)c.H.rotation.z-=.045}
 const E=new T.Euler(lid,0,0),M=new T.Matrix4().makeRotationFromEuler(E);ch.hallLid.userData.L.forEach((a,i)=>{M.setPosition(a[0]*DX,lidY+.03,lidZ-a[1]*DZ);ch.hallLid.setMatrixAt(i,M)});ch.hallLid.instanceMatrix.needsUpdate=true}
LET.hall=()=>{S.background=BG;light('#ffeedc',1.75,[-2.6,8,8],'#f3f1ff','#7a6670',1.22,'#3f8cff',1.2);S.environmentIntensity=.25;ch.hallLegs.material.color.setRGB(1,1,1)};
// camera keys: [t,x,y,z,yaw,pitch down]
export const K1=[[37.58,.18,3.5,5.4,-1.95,19.1],[37.65,.203,3.579,5.556,-2.075,19.294],[38,.356,4.509,6.752,-2.7,21.469],[38.3,.472,5.845,8.502,-2.65,22.961],[38.6,.569,7.39,10.643,-2.551,23.577],[38.9,.711,8.709,12.563,-2.525,23.418],[39.4,.895,9.887,14.74,-2.594,22.431],[40.5,1.337,10.152,15.149,-3.772,22.273],[43.54,2.385,9.845,14.739,-6.738,21.875]],
K2=[[67.72,.136,5.173,8.38,-.897,20.33],[68.3,.15,5.254,8.147,-.95,21.008],[69,.14,5.265,7.94,-.87,21.75]],K3=[[74,-.473,3.914,7.32,3.337,16.55],[74.4,-.484,3.986,7.737,3.311,16.126],[74.85,-.48,3.72,7.85,3.05,15.1]];
export function track(K,t){const n=K.length;t=cl(t,K[0][0],K[n-1][0]);let i=0;while(i<n-2&&t>=K[i+1][0])i++;const T0=K[i][0],h=K[i+1][0]-T0,u=(t-T0)/h,m=(j,c)=>{const a=K[Math.max(0,j-1)],b=K[Math.min(n-1,j+1)];return(b[c]-a[c])/(b[0]-a[0])},cos=Math.cos;
 const v=c=>K[i][c]*(2*u**3-3*u*u+1)+m(i,c)*h*(u**3-2*u*u+u)+K[i+1][c]*(3*u*u-2*u**3)+m(i+1,c)*h*(u**3-u*u);const[x,y,z,a,p]=[1,2,3,4,5].map(v),A=a*PI/180,B=p*PI/180;C(x,y,z,x+sin(A)*cos(B),y-sin(B),z-cos(A)*cos(B),FOV)}
export const SHOTS=[
[37.58,'hall',(u,q,t)=>{sea(t,0,0,.1);track(K1,t)}],
[67.72,'hall',(u,q,t)=>{light('#ffe6e0',1.7,[-2.6,8,8],'#f0d8ee','#7a5276',1.2,'#d050ff',1.6);S.environmentIntensity=.25;ch.hallLegs.material.color.setRGB(2.4,.62,.85);sea(t,ss(67.84,68.12,t),0,.1);track(K2,t)}],
[74.0,'hall',(u,q,t)=>{sea(t,0,ss(74.28,74.8,t),lerp(.1,PI/2+.02,ss(74.1,74.36,t)));track(K3,t)}]];
