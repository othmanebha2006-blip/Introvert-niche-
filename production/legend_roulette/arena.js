// arena.js : concert set + shots 78.83-97.15. Geometry and camera keys were solved from the reference video.
import {S,cam,key,hemi,rim,D,ch,P,V,T,G,add,inst,mat,rng,bake,setLow,ctex,plane,ADD,PI,TAU,sin,cl,lerp,ss,out,env,talk,blink,flat,grd,C,put,idle,LET,light,hide,sets,M4} from './core.js';
const basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o}),LZ=-6.2,FL=-.09,cos=Math.cos,abs=Math.abs;
let BG;
export function arena(){const g=sets.arena=new T.Group();add(g,new T.PlaneGeometry(80,70),basic('#130f2a'),0,FL,-15,{r:[-PI/2,0,0],cast:false,recv:false});
 BG=grd([[0,'#381c74'],[.17,'#3a1b75'],[.25,'#34186d'],[.32,'#280f55'],[.36,'#230e4d'],[1,'#180a3a']]);
 // LED wall: 0.19 x 0.15 cells, blacked-out squares and centred dots
 const cw=.19,rh=.1488,nx=128,ny=20,led=ctex(nx*16,ny*13,(c)=>{const r=rng(9);c.fillStyle='#362966';c.fillRect(0,0,4096,512);for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){const a=r(),X=x*16,Y=y*13;if(a<.24){c.fillStyle='#0a0714';c.fillRect(X,Y,16,13)}else if(a<.35){c.fillStyle=['#1a1232','#231a48','#2c2059'][r()*3|0];c.fillRect(X,Y,16,13)}else if(a<.62){c.globalAlpha=.35+.65*Math.min(1,r()*1.6);c.fillStyle=['#a9dcff','#b9ccff','#8fa4f4','#a9e6ff'][r()*4|0];c.beginPath();c.arc(X+8,Y+6.5,2.7,0,7);c.fill();c.globalAlpha=1}}});
 led.anisotropy=8;ch.led=plane(g,nx*cw,ny*rh,led,0,FL+ny*rh/2,LZ,{transparent:false,depthWrite:true});
 // light shafts through every lamp (both directions) + lamp glow
 const bm=ctex(128,8,(c)=>{const d=c.createImageData(128,8);for(let i=0;i<1024;i++){const u=abs((i%128)-63.5)/63.5,v=.42*Math.exp(-((u/.15)**2))+.36*Math.exp(-((u/.45)**2))*(1-u);d.data.set([255,255,255,255*Math.max(0,v)],i*4)}c.putImageData(d,0,0)});
 const gl=(a,b)=>ctex(128,128,(c)=>{const d=c.createImageData(128,128);for(let i=0;i<16384;i++){const x=(i%128)-63.5,y=(i/128|0)-63.5,q=Math.hypot(x,y)/63.5,v=a*Math.exp(-((q/b)**2))*(1-q);d.data.set([255,255,255,255*cl(v)],i*4)}c.putImageData(d,0,0)}),g1=gl(1.15,.14),g2=gl(.9,.5);
 ch.beams=[];const cs=[['#a313d8','#ff6cf0'],['#a313d8','#ff6cf0'],['#7a45ff','#b07cff'],['#3a55ff','#7f98ff'],['#3a55ff','#7f98ff']];for(let i=0;i<5;i++){const h=new T.Group();g.add(h);h.position.set((i-2)*2,4.82,LZ-.12);const b=plane(h,1.7,13,bm,0,0,0,{...ADD,color:cs[i][0],opacity:.95});const s=new T.Group();g.add(s);s.position.set((i-2)*2,4.82,LZ+.03);plane(s,1.7,1.7,g2,0,0,.02,{...ADD,color:cs[i][1],opacity:.75});plane(s,1.05,1.05,g1,0,0,.04,ADD);ch.beams.push(h)}
 // blue streaks sliding over the floor
 const fs=ctex(64,64,(c)=>{const d=c.createImageData(64,64);for(let i=0;i<4096;i++){const u=abs((i%64)-31.5)/31.5,w=(i/64|0)/63;d.data.set([255,255,255,255*Math.exp(-((u/.42)**2))*(1-u**4)*ss(0,.12,w)*(.55+.45*w)],i*4)}c.putImageData(d,0,0)});
 ch.streaks=[];for(let i=0;i<5;i++){const m=plane(g,.95,13,fs,0,FL+.012,1,{...ADD,color:'#2a3f78'});m.rotation.x=-PI/2;ch.streaks.push(m)}
 // runway
 const st=ch.stage=new T.Group();g.add(st);const rw=new T.MeshStandardMaterial({color:'#4a5a6c',roughness:.8,envMapIntensity:.5});add(st,G.box(2.5,.3,14,.03),rw,0,-.15,3.53);ch.edge=basic('#23aaec');for(const s of[-1,1])add(st,G.box(.075,.06,14,.02),ch.edge,s*1.25,.02,3.53,{cast:false});
 // speaker towers
 ch.cones=basic('#219dd9');const tb=new T.MeshStandardMaterial({color:'#110e1c',roughness:.75,envMapIntensity:.4}),ts=basic('#17212f'),ringM=basic('#37175f');for(const s of[-1,1]){const x=s*1.89;add(st,G.box(.74,4.7,.66,.025),tb,x,2.13,-2.64,{recv:false});add(st,new T.PlaneGeometry(.62,4.5),ts,x-s*.374,2.05,-2.64,{r:[0,-s*PI/2,0],cast:false,recv:false});for(let i=0;i<8;i++){add(st,G.cyl(.215,.215,.04),ringM,x,.695*i,-2.3,{r:[PI/2,0,0],cast:false});add(st,G.cyl(.165,.165,.05),ch.cones,x,.695*i,-2.285,{r:[PI/2,0,0],cast:false})}}
 const mc=ch.mic=new T.Group();g.add(mc);add(mc,G.cyl(.052,.04,.34),'#14121a',0,-.12,0,{rough:.5});add(mc,G.ball(.105,.11,.105),'#4a5a78',0,.13,0,{rough:.7,clear:0});
 // barrier
 const br=ch.rail=new T.Group();g.add(br);const rm=new T.MeshStandardMaterial({color:'#263c52',roughness:.6}),pm=new T.MeshStandardMaterial({color:'#454f68',roughness:.6});add(br,G.box(16,.2,.2,.05),rm,0,.81,.5,{recv:false});for(let i=-12;i<13;i++)add(br,G.box(.085,1.12,.085,.02),pm,.027+i*.414,.18,.5,{recv:false});
 // key-light gates: invisible slabs that throw a sliding shadow over one person (light changes in the show)
 ch.gate=[0,1,2,3].map(i=>{const w=i==3?7:1.36,m=add(g,new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide}),0,0,0,{recv:false});m.userData.w=w;return m});
 ch.haze=add(g,new T.PlaneGeometry(9,14),basic('#7084c4',{transparent:true,opacity:0,depthTest:false,depthWrite:false}),0,0,0,{cast:false,recv:false});ch.haze.renderOrder=99;
 // crowd: legless, arms up, eight looks
 const r=rng(8),vm=new T.MeshPhysicalMaterial({vertexColors:true,color:'#c9aca2',roughness:.55,clearcoat:.15,clearcoatRoughness:.4,envMapIntensity:.4});ch.crowd=[];setLow(true);
 const R='#f0231f',B='#1c50c0',U='#4a1a92',k1='#d99468',k2='#6e3d28',k3='#a5623c',k4='#eab089',h1='#3b1a18',h2='#24131a',h3='#2f1618';const LK=[[k3,h2,R],[k4,h1,R],[k3,h1,U],[k2,h3,B],[k1,h2,U],[k1,h1,B],[k2,h2,R],[k4,h1,U]];
 const L=LK.map(()=>[]);let n=0;for(const[x,k]of[[-2.45,0],[-1.32,1],[.27,2],[1.4,5],[2.75,6]])L[k].push([x,-1.3,r()*6,1]);
 for(let j=0;j<4;j++)for(let i=-4;i<=4;i++)L[(n++*5+j*3)%8].push([i*1.3+(j%2?.12:-.12)+r()*.2,-2.35-j*1.0,r()*6,1,!((i+j*2+9)%3&&(j>1||abs(i)>1))]);
 for(let z=-7.2;z>-30;z-=1.3){const w=(8.6-z)*.27;for(let x=-w;x<w;x+=1.35)L[(r()*8)|0].push([x+r()*.5,z,r()*6,0,r()<.36])}
 LK.forEach(([sk,hr,tp],i)=>{const o=new T.Group(),q=G.box(.8,.8,.52,.14);add(o,q,tp,0,1.25,0);add(o,G.cyl(.15,.15,.2,8),sk,0,1.55,0);add(o,new T.SphereGeometry(1,14,10),sk,0,2.07,0,{s:[.525,.545,.5]});add(o,new T.SphereGeometry(1,14,6,0,TAU,0,PI*.42),hr,0,2.1,-.02,{s:[.59,.62,.57]});
  for(const s of[-1,1]){add(o,G.ball(.08,.11,.07),sk,s*.53,2.05,0);const a=.06+.05*r();add(o,G.cap(.105,.95),sk,s*(.5+a),2.05,.05,{r:[-.05,0,-s*.12]});add(o,G.ball(.125,.125,.125),sk,s*(.57+a),2.67,.08)}
  const m=new T.InstancedMesh(bake(o),vm,L[i].length);m.frustumCulled=false;m.castShadow=false;m.receiveShadow=false;m.userData.L=L[i];g.add(m);ch.crowd.push(m)});setLow(false)}
const hop=(t,o)=>sin(PI*(t-o)/.503)**2;
export function crowd(t,up=0,dy=0,few=0){const th=up?(t>80.46?-9:0):-9; // the extra bodies of the wide shot are dropped for the close framing
 for(const m of ch.crowd){m.visible=true;m.userData.L.forEach(([x,z,p,f,e],i)=>m.setMatrixAt(i,M4.makeTranslation(x,.24*hop(t+p*.35,79)+(f?-.12+up*(z<-3?.2:z<-2?.05:0):-.42+up*.14)+dy+(e?th:i%2&&z<-2?-.6*few:0),z)));m.instanceMatrix.needsUpdate=true}ch.rail.visible=true}
LET.arena=()=>{S.background=BG;light('#ffefdc',2.4,[2.4,7.2,9],'#fdf3ea','#b4b0b2',1.46,'#6a78ff',.8);S.environmentIntensity=.16};
hide.push('stage','mic','rail','tear','dhead');
// Drake's head is a little smaller on stage; the per-frame hide pass restores it for every other shot
ch.dhead={set visible(v){(P.dc||P.sn)?.H.scale.setScalar(1)}};
export function after(){ch.tear=new T.Group();P.you.H.add(ch.tear);const m=new T.MeshPhysicalMaterial({color:'#a9d8ee',roughness:.12,clearcoat:1,transparent:true,opacity:.82});const g=new T.SphereGeometry(1,24,18),p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),k=y>0?1-.55*y*y:1;p.setXYZ(i,p.getX(i)*.036*k,y*.058,p.getZ(i)*.03*k)}g.computeVertexNormals();add(ch.tear,g,m,0,0,0,{cast:false})}
// ---- camera: [t,x,y,z,yaw,pitch(down)] solved from the video, cubic in between
export const FOV=47.02,K1=[[78.83,-.12,3.74,8.42,.95,12.9],[78.9,-.109,3.717,8.373,.87,12.8],[79.65,.069,3.385,7.764,-.44,11.62],[80.4,.213,3.071,6.584,-1.97,10.87],[81.1,.436,2.804,5.465,-4.55,10.23],[81.96,.71,2.53,4.77,-7.9,7.9]],
K2=[[81.96,-.955,1.51,5.71,9.58,-.3],[84.2,-.742,1.665,5.051,8.49,.34],[86.3,-.425,1.93,4.086,5.8,1.72],[88,-.121,2.132,3.835,1.54,3.06],[89.4,.129,2.21,3.466,-1.95,3.82],[90.75,.2,2.16,3.2,-3.4,3.66]],
K3=[[90.75,.237,2.33,8.09,-1.88,4.7],[92.3,.211,2.345,7.353,-1.82,4.77],[93,.21,2.302,6.316,-1.93,4.53],[94,.143,2.313,4.762,-1.79,4.54],[94.6,.12,2.295,3.89,-1.75,4.6],[95.3,.094,2.263,3.185,-1.71,4.74],[96.2,.065,2.217,2.859,-1.32,4.85],[97.15,.052,2.23,2.5,-1.15,5.43]];
export function track(K,t){const n=K.length;t=cl(t,K[0][0],K[n-1][0]);let i=0;while(i<n-2&&t>=K[i+1][0])i++;const T0=K[i][0],h=K[i+1][0]-T0,u=(t-T0)/h,m=(j,c)=>{const a=K[Math.max(0,j-1)],b=K[Math.min(n-1,j+1)];return(b[c]-a[c])/(b[0]-a[0])};
 const v=c=>K[i][c]*(2*u**3-3*u*u+1)+m(i,c)*h*(u**3-2*u*u+u)+K[i+1][c]*(3*u*u-2*u**3)+m(i+1,c)*h*(u**3-u*u);
 const[x,y,z,a,p]=[1,2,3,4,5].map(v),A=a*PI/180,B=p*PI/180;C(x,y,z,x+sin(A)*cos(B),y-sin(B),z-cos(A)*cos(B),FOV);const d=.6;ch.haze.position.copy(cam.position).add(V(sin(A)*cos(B),-sin(B),-cos(A)*cos(B)).multiplyScalar(d));ch.haze.quaternion.copy(cam.quaternion)}
// lit amount over time: pairs [t,on]
const step=(L,t)=>{let v=L[0][1];for(const[a,b]of L)v=lerp(v,b,ss(a-.09,a+.09,t));return v};
const LIT={y1:[[0,1],[79.48,.0],[80.75,1],[81.75,0]],m1:[[0,0],[79.45,1],[80.85,0]],p1:[[0,1],[79.55,0],[81.75,1]],
 y3:[[0,1],[90.95,0],[92.42,1],[93.4,0],[94.68,1],[95.42,0]],m3:[[0,0],[91.5,1],[92.45,0],[94.15,1],[95.18,0]],p3:[[0,1],[91.4,0],[92.95,1],[94.15,0],[94.7,1],[95,0]],d:[[0,0],[82.2,1],[83.38,0],[84.9,1],[85.9,0],[87.6,1],[88.55,0],[90.2,1]]};
function gate(i,x,y,on){const m=ch.gate[i];m.visible=on<.98;const d=V().copy(key.position).sub(key.target.position).normalize(),w=m.userData.w*(1-on);m.position.set(x-m.userData.w/2+w/2,y,0).addScaledVector(d,4.5);m.lookAt(m.position.clone().add(d));m.scale.set(Math.max(.001,w),i==3?9:3.7,1)}
export function tick(t){const sh=t<81.96?0:t<90.75?1:2,q=t-[78.9,82,90.8][sh];
 // shafts swing together with a phase step per lamp
 const[a,w,p,d]=[[34,1.584,-2.769,1.049],[31,1.842,2.631,1.007],[-32.3,1.835,1.142,1.004]][sh];ch.beams.forEach((h,k)=>h.rotation.z=-(a*sin(w*q+p+d*(k-1)))*PI/180);
 const x0=[-.02,.3,-.98][sh];ch.streaks.forEach((m,k)=>{let x=x0-.62*q+(k-2)*1.95;x=((x+4.875)%9.75+9.75)%9.75-4.875;m.position.x=x;m.rotation.z=-.03*x});
 const pu=Math.max(0,cos(TAU*(t-[79.71,82.31,79.74][sh])/[.915,.905,.913][sh]))**2;ch.haze.material.color.set(sh?'#7084c4':'#9a7cc0');ch.haze.material.opacity=(sh?0:.045)+.11*pu+.13*ss(95.9,96.6,t)*(1-ss(96.75,96.98,t));ch.haze.visible=true;
 ch.cones.color.set((t/.4405+.52)%1<.5?'#d596ac':'#219dd9');ch.edge.color.set('#22a6ea').lerp(new T.Color('#34d0ff'),.5+.5*sin((t-82)*7));for(const m of ch.gate)m.visible=false}
const HIPR=[-.6,.13,.1],HIPL=[.6,.13,.1];
export const yellow=(t,j,sh)=>put(P.f1,-1.338,j,0,.12,{hR:HIPR,pR:[-1,.5,-.15],hL:[.5,1.25,.2],pL:[1,-.35,0],mouth:'frown',open:.85+.3*sin(t*9),mouthW:1.25,brow:[.02,.5],browUp:[.1,.35],head:[.02,.08,.12+.03*sin(t*3)],look:[.35,.0],blink:sh==3?(abs(t-91.62)<.07?1:0):(abs(t-80.58)<.07?1:0)});
export const purple=(t,j,sh)=>put(P.f2,1.338,j,0,-.1,{hR:[-.74,1.3,.1],pR:[-1,-.4,0],hL:HIPL,pL:[1,.5,-.15],mouth:'frown',mouthW:1.25,open:.85+.3*sin(t*8+1),brow:[.55,.45],browUp:[.05,.1],head:[.02,-.05,-.02+.03*sin(t*3+1)],look:[-.15,0],blink:sh==3?(abs(t-92.05)<.07?1:0):(abs(t-80.95)<.07?1:0)});
export const SHOTS=[
[78.83,'arena',(u,q,t)=>{light('#ffdfd0',2.5,[2.4,7.2,9],'#fbdfe4','#c79aa6',1.6,'#ff86c4',1.1);S.environmentIntensity=.16;const c1=ss(80.3,81,t);crowd(t,1,-.1*c1,c1);ch.crowd[0].material.color.set('#b58f8a').lerp(new T.Color('#7d5f60'),c1);const j=.25*hop(t,79)-.05;yellow(t,j*1.0,1);purple(t,j*.78,1);
 put(P.you,0,j,0,.06,{hR:HIPR,pR:[-1,.5,-.15],hL:[.46,1.22,.3],pL:[1,-.35,0],mouth:'smirk',mouthW:1.1,brow:[.42,.27],browUp:[.05,.16],look:[.4,.02],head:[.02,.06,.03+.035*sin(t*3+2)],blink:abs(t-81.3)<.09?1:0});
 track(K1,t);[['y1',-1.338],['m1',0],['p1',1.338]].forEach(([k,x],i)=>gate(i,x,1.5,step(LIT[k],t)))}],
[81.96,'arena',(u,q,t)=>{ch.stage.visible=true;const kf=L=>{let i=0;while(i<L.length-2&&t>=L[i+1][0])i++;const[a,x]=L[i],[b,y]=L[i+1];return lerp(x,y,ss(a,b,t))},hy=kf([[82,.0],[84.2,.12],[86.3,.26],[88,.03],[89.4,-.08],[90.7,-.13]]),hz=kf([[82,-.02],[83.2,.05],[84.2,-.02],[86.3,-.05],[88,.0],[89.4,.03],[90.7,.05]]);track(K2,t);const cy=Math.atan2(cam.position.x,cam.position.z);
 const g=.92+.035*ss(85.4,87.8,t);P.dc.H.scale.set(g,g*1.03,g);const e=env(t);const w=ss(87.6,89.8,t);put(P.dc,0,0,.2-.12*w,cy*.7,{...(e>.1?{mouth:'open',mouthY:.03,mouthW:.88,open:.68+.35*e,tongue:1}:{mouth:'smile'}),headOff:[0,-.025+.02*ss(85.4,87.8,t),0],hL:[.36-.13*u,.715+.095*u,.5+.05*u],pL:[1,-.8,-.1],hR:[-.56,-.02,.06],pR:[-1,0,-.3],look:[lerp(.08+.1*sin(t*1.1),.2,ss(86.6,87.4,t)),-.05],browUp:[.05,.45],brow:[.15,-.15],bob:0,head:[-.12-.05*w+.02*sin(t*4),cy*.3+hy+.03*sin(t*2.3),hz+.02*sin(t*1.7)],blink:abs(t-84.2)<.09||abs(t-87.1)<.09||abs(t-89.05)<.07?1:0});
 P.dc.root.updateMatrixWorld(true);const h=P.dc.L.hL.getWorldPosition(V());ch.mic.visible=true;ch.mic.position.copy(h).add(V(-.1,.115,.05));ch.mic.rotation.set(.12,0,.5);gate(3,0,1.4,step(LIT.d,t))}],
[90.75,'arena',(u,q,t)=>{crowd(t,0,-.13);ch.crowd[0].material.color.set('#a98a84');const j=sin(PI*(t-91.25)/.45)**2;yellow(t,.22*j,3);purple(t,.17*j,3);
 const dn=ss(.42,.85,q),r=ss(.5,1.2,q),big=ss(2.2,4.2,q);
 put(P.you,0,t<91.25?.18*j:0,0,.05,{hR:[-.55,.02,-.02],pR:[-1,0,-.25],hL:[lerp(.46,.55,dn),lerp(1.22,.02,dn),lerp(.3,-.02,dn)],pL:[1,lerp(-.35,0,dn),lerp(0,-.25,dn)],mouth:q<.55?'smirk':'frown',open:lerp(.32,.85,ss(.8,3.4,q))+.08*sin(q*3),mouthW:lerp(.7,.95,big),brow:[lerp(.62,-.85,r),lerp(.42,-.8,r)],browUp:lerp(.05,.75,r),pupil:lerp(1,.72,r),headOff:[0,-.005*r-.035*ss(95,96.6,t),0],wide:lerp(1,1.17,r),look:[lerp(.4,.12,r),lerp(0,.02,r)],head:[.0,.0,.02*sin(q*2)],blink:0});
 const d=t-94.72;if(d>0){ch.tear.visible=true;const f=cl(d/2.3),a=lerp(.27,.32,f),y=lerp(-.1,-.38,f**1.1);const x=a*(1-.1*f*f),z=.5*Math.sqrt(Math.max(.02,1-(x/.525)**2-(y/.545)**2))+.012;ch.tear.position.set(x,y,z);ch.tear.rotation.set(0,.55,-.15*f);ch.tear.scale.setScalar(cl(d*4)*1.3)}
 track(K3,t);const back=ss(96.35,97.1,t);key.intensity*=t>95.6?back:1-ss(95.1,95.6,t);if(t>95.6); // last light change fades in over the whole face, no travelling edge
 else [['y3',-1.338],['m3',0],['p3',1.338]].forEach(([k,x],i)=>gate(i,x,1.5,step(LIT[k],t)))}]];
