// cast_reel.js : the 16 people in the spin machine, in the reference's order. DRAKE is the winner; the next one is the fake stop.
// Everything is written in "reference pixels" (px): x right, y up from the head centre (head) or down from the torso top (body).
import * as T from 'three';import {G,add,makeChar,mat,HX,HY,HZ} from './kit.js';import {DRAKE,gold,M,K,DK} from './cast_rap.js';
// --- fit to the rig: head half sizes, torso top, torso front, unit per px
const U=.0046,HP=.0043,TT=.87,FZ=.26;
const SI='#93a7c9',GO='#f2bd3c',BK='#1f1b22',NV='#202c3c',HR={rough:.75,clear:.04},SH={rough:.12,clear:1},FL={flat:1,cast:false};
const V=(x,y,z)=>new T.Vector3(x,y,z),PI=Math.PI;
// point on the head skin for px (x,y); k pushes it outward
const hz=(x,y,k=1)=>{const a=x*U/HX/k,b=y*HP/HY/k;return HZ*k*Math.sqrt(Math.max(.02,1-a*a-b*b))};
const at=(H,g,c,x,y,o={})=>add(H,g,c,x*U,y*HP,hz(x,y)+(o.z||0),o);
// surface of the head (superellipsoid) between a line y=f(azimuth) and a pole; top=1: hair, top=0: beard. Rolled edge gives it thickness
const shell=(H,c,line,{k=1.06,p=2.3,top=1,ky=k,o=HR,dy=0,na=64,nv=16,dz=0}={})=>{const g=new T.PlaneGeometry(1,1,na,nv),q=g.attributes.position,S=(e,x)=>Math.sign(x)*Math.abs(x)**e;
 for(let i=0;i<q.count;i++){const f=q.getX(i)*2*PI,d=Math.abs(f)*180/PI;let v=.5-q.getY(i),s=Math.max(-.97,Math.min(.97,line(d,Math.sign(f))*HP/HY)),e=1;if(!top)v=1-v;
  const nn=th=>{const x=Math.sin(f)*Math.sin(th),y=Math.cos(th),z=Math.cos(f)*Math.sin(th);return y*(Math.abs(x)**p+Math.abs(y)**p+Math.abs(z)**p)**(-1/p)*ky};let lo=0,hi=PI;for(let j=0;j<14;j++){const m=(lo+hi)/2;nn(m)>s?lo=m:hi=m}const t0=(lo+hi)/2,v2=Math.min(1,v/.9);if(v>.9)e=1-(v-.9)*1.1;const th=top?t0*v2:PI-(PI-t0)*v2;
  let x=Math.sin(f)*Math.sin(th),y=Math.cos(th),z=Math.cos(f)*Math.sin(th);const n=(Math.abs(x)**p+Math.abs(y)**p+Math.abs(z)**p)**(-1/p);
  q.setXYZ(i,x*n*HX*k*e,y*n*HY*ky*(v>.9?1:1)+dy*HP,z*n*HZ*k*e+dz)}
 g.computeVertexNormals();if(!top)0;return add(H,g,c,0,0,0,o)};
const lerpL=L=>d=>{for(let i=1;i<L.length;i++)if(d<=L[i][0]){const[a,b]=L[i-1],[c,e]=L[i];let u=(d-a)/(c-a);u=u*u*(3-2*u);return b+(e-b)*u}return L[L.length-1][1]};
const HAIR=lerpL([[0,72],[38,66],[58,30],[82,2],[110,-30],[180,-55]]);
const hair=(H,c,o)=>shell(H,c,o?.line||HAIR,{k:1.07,p:2.5,...o});
const BRD=lerpL([[0,-94],[13,-92],[24,-76],[34,-46],[55,-46],[68,-20],[80,12],[100,16],[120,-40],[180,-70]]);
const beard=(H,skin,c=BK,o={})=>{shell(H,c,o.line||BRD,{k:1.075,p:2.35,top:0,na:140,...o});stache(H,c)};
const stache=(H,c,w=46,r=7)=>add(H,G.tube([[-w,-61],[-w*.6,-51],[0,-51],[w*.6,-51],[w,-61]].map(([x,y])=>[x*U,y*HP,hz(x,y)+.028]),r*U),c,0,0,0,HR);
const goat=(H,c=BK,y=-118)=>add(H,G.ball(29*U,24*U,.12),c,0,y*HP,HZ*.62,HR);
const brd=(H,L,r,c,o=HR)=>{const e=L[L.length-1];add(H,G.ball(r*U,r*U,r*U),c,e[0]*U,e[1]*HP,e[2],o);return add(H,G.tube(L.map(([x,y,z])=>[x*U,y*HP,z]),r*U),c,0,0,0,o)};
// hanging wavy lock
const lock=(H,c,x,y0,y1,z,r,ph=0,am=5)=>{const L=[];for(let i=0;i<=14;i++){const v=i/14;L.push([x+Math.sin(v*17+ph)*am*Math.min(1,v*4)+(x>0?1:-1)*8*v,y0+(y1-y0)*v,z+Math.cos(v*17+ph)*.012])}return brd(H,L,r,c)};
const ears=(H,c,r=8)=>{for(const s of[-1,1])add(H,G.ball(r*U,r*U,r*U),c,s*117*U,-34*HP,.05,{rough:.25,clear:1})};
// mouths, drawn over the rig's own (which is switched off)
const lips=(H,c,w,h,rot=0,y=-64,z=.012)=>at(H,G.ball(w*U,h*U,.022),c,0,y,{z,r:[.28,0,rot],...FL,rough:.5});
const flatM=(H,rot=0,w=34,z=.012)=>at(H,G.ball(w*U,6*U,.022),'#1a1011',0,-64,{z,r:[.28,0,rot],...FL,glow:1});
const grin=(H,w=30,h=15,c='#fff',y=-58,z=.012)=>{const sh=(w,h)=>{const s=new T.Shape();s.moveTo(-w*U,0);s.quadraticCurveTo(0,-h*.55*U,w*U,0);s.quadraticCurveTo(w*.55*U,-h*U,0,-h*U);s.quadraticCurveTo(-w*.55*U,-h*U,-w*U,0);return new T.ShapeGeometry(s,10)};at(H,sh(w+5,h+5),'#2a1316',0,y+2,{z,r:[.22,0,0],...FL});at(H,sh(w,h),c,0,y,{z:z+.008,r:[.22,0,0],...FL,rough:.4})};
// glasses
const lens=(H,s,x,y,w,h,{c='#14131a',fr,r=9,rz=0,z=.05,d=.06,hl=1,ft=4}={})=>{const g=new T.Group();H.add(g);g.position.set(s*x*U,y*HP,hz(x,y)+z);g.rotation.set(0,s*.24,s*rz);if(fr)add(g,G.box((w+ft*2)*U,(h+ft*2)*U,d*.8,(r+2)*U),fr,0,0,-.004,{rough:.3});add(g,G.box(w*U,h*U,d,r*U),c,0,0,.004,{...SH,cast:!fr});
 if(hl)add(g,G.box(w*.45*U,2.2*U,.01,.004),'#aab4c8',(s<0?-.04:.04),h*.3*U,d/2+.003,FL);return g};
const temple=(H,c,y=6,r=3)=>{for(const s of[-1,1])brd(H,[[s*84,y,hz(84,y)+.05],[s*112,y+1,.2],[s*117,y,.0]],r,c,{rough:.4})};
// body helpers: y in px below the torso top
const bd=(up,g,c,x,y,z=0,o={})=>add(up,g,c,x*U,TT-y*U,FZ+z,o);
const bar=(up,a,b,w,c,o={},z=.012)=>{const A=V(a[0]*U,TT-a[1]*U,0),B=V(b[0]*U,TT-b[1]*U,0),d=B.clone().sub(A);return add(up,G.box(w*U,d.length()+w*.6*U,.028,.008),c,(A.x+B.x)/2,(A.y+B.y)/2,FZ+z+(o.dz||0),{r:[0,0,Math.atan2(-d.x,d.y)],rough:.35,...o})};
const vee=(up,c,w,y0,y1,t=6,o={},z)=>{for(const s of[-1,1])bar(up,[s*w,y0],[0,y1],t,c,o,z)};
const disc=(up,c,y,r,c2,z=.03)=>{bd(up,G.cyl(r*U,r*U,.04,32),c,0,y,z,{r:[PI/2,0,0],rough:.35});if(c2)bd(up,G.cyl((r-6)*U,(r-6)*U,.045,32),c2,0,y,z+.004,{r:[PI/2,0,0],rough:.3})};
const chain=(up,c=SI,o={})=>{const z=o.z||.012;vee(up,c,38,30,60,9,{},z);vee(up,c,30,38,75,8,{},z+.006);disc(up,o.c||c,o.y||90,o.r||17,o.c2,z+.018)};
const cuff=(L,c,r=.132,h=.075)=>{for(const s of[-1,1])add(L[s<0?'hR':'hL'],G.cyl(r,r,h),c,-s*.022,.088,0,{rough:.4})};
const tat=(L,c='#3a2320')=>{for(const s of[-1,1]){const m=L[s<0?'aR':'aL'][1];for(const e of[-1,1])add(m,G.box(.13,.022,.012,.005),c,0,.0+e*.035,.108,{...FL,r:[0,0,e*.5*s]})}};
const dots=(p,c,L,r=5)=>{const m=new T.InstancedMesh(new T.SphereGeometry(1,8,6),mat(c),L.length),e=new T.Matrix4();L.forEach(([x,y,z,n],i)=>{const q=new T.Quaternion().setFromUnitVectors(V(0,0,1),n||V(0,0,1));e.compose(V(x,y,z),q,V(r*U,r*U,.006));m.setMatrixAt(i,e)});m.receiveShadow=true;m.frustumCulled=false;p.add(m)};
const armDots=(L,c,r)=>{for(const k of['L','R'])L['a'+k].forEach((m,j)=>{const P=[];for(let y=-1;y<2;y++)for(let a=-1;a<2;a++){const f=a*.95+(y%2)*.4;P.push([Math.sin(f)*.121,y*.13,Math.cos(f)*.121,V(Math.sin(f),0,Math.cos(f))])}dots(m,c,P,r)})};
// big body: flat shoulders, widest above the middle, straight taper to a blunt point (as in the reference)
const BL=[[0,.72],[.12,.9],[.28,.99],[.5,1],[.66,.9],[.8,.7],[.92,.45],[1,.28]],BI=v=>{let i=1;while(i<BL.length-1&&v>BL[i][0])i++;const[a,b]=BL[i-1],[c,e]=BL[i];return b+(e-b)*(Math.max(0,Math.min(1,v))-a)/(c-a)},BP=v=>{let q=0;for(let i=-4;i<=4;i++)q+=BI(v+i*.02);return q/9*Math.sqrt(Math.max(0,1-Math.max(0,(v-.9)/.1)**2))},belly=(up,c,{rx=145,h=290,rz=.42,p=2.5}={})=>{const g=new T.PlaneGeometry(1,1,56,64),q=g.attributes.position;
 for(let i=0;i<q.count;i++){const a=q.getX(i)*2*PI,v=(.5-q.getY(i))*1.08-.08,k=v<0?BP(0)*(1+v/.08):BP(v),X=Math.sin(a),Z=Math.cos(a),n=(Math.abs(X)**p+Math.abs(Z)**p)**(-1/p);q.setXYZ(i,X*n*rx*U*k,TT-Math.max(v,0)*h*U,Z*n*rz*k**.7)}
 g.computeVertexNormals();add(up,g,c,0,0,0);return(x,y)=>{const k=BP(y/h);return rz*k**.7*Math.max(.02,1-Math.abs(x/rx/k)**p)**(1/p)}};
// cap with a turned bill: s = side of the bill
const hat=(H,c,s,{top=107,rx=119,ry=54,tilt=.14,patch,pc=[0,0],pw=[66,28],bill=c,by=34,bx=92}={})=>{const g=new T.Group();H.add(g);g.position.set(0,top*HP,0);g.rotation.z=-s*tilt;add(g,G.ball(rx*U,ry*HP,HZ*1.1),c,0,0,0,{rough:.6});add(g,G.cyl(HX*1.02,HX*1.0,46*HP),c,0,-34*HP,-.02,{s:[1,1,HZ/HX*1.02],rough:.6});
 add(H,G.ball(80*U,8*U,.36),bill,s*bx*U,by*HP,HZ*.62,{r:[.12,s*.5,-s*.2],rough:.6});if(patch)add(g,G.box(pw[0]*U,pw[1]*U,.05,.02),patch,pc[0]*U,pc[1]*HP,HZ*1.1*Math.sqrt(1-(pc[0]/rx)**2-(pc[1]/ry)**2)-.005,{r:[-pc[1]/ry*.7,pc[0]/rx*.7,0],rough:.4});return g};
const cross=H=>{at(H,G.box(5*U,20*U,.012,.004),'#24161a',0,41,{z:.03,r:[-.35,0,0],...FL});at(H,G.box(16*U,5*U,.012,.004),'#24161a',0,44,{z:.032,r:[-.35,0,0],...FL})};
// world-height colour bands (6ix9ine's jacket): cut straight across body and arms like the reference
const bandMat=(cols,ys)=>{const m=mat(cols[0]).clone(),u={value:new T.Matrix4()};m.color.set('#fff');m.onBeforeCompile=s=>{s.uniforms.uInv=u;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vBY;uniform mat4 uInv;').replace('#include <begin_vertex>','#include <begin_vertex>\nvBY=(uInv*modelMatrix*vec4(position,1.)).y;');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vBY;').replace('#include <color_fragment>',`#include <color_fragment>\nvec3 bc=${gl(cols[0])};`+ys.map((y,i)=>`if(vBY<${y.toFixed(3)})bc=${gl(cols[i+1])};`).join('')+'diffuseColor.rgb=bc;')};m.customProgramCacheKey=()=>'bands';m.userData.u=u;return m};
const gl=c=>{const k=new T.Color(c);return`vec3(${k.r.toFixed(4)},${k.g.toFixed(4)},${k.b.toFixed(4)})`};
// own idle look on top of whatever hook.js asks for
// x: arm = sleeve thickness, noEyes = hidden behind glasses or a mask, mouth of the rig is replaced by ours; pose = own idle look
const R=(o,b,{arm=1,noEyes,fit=[.9,.985,.92],...pose}={})=>()=>{let off,eyes;const c=makeChar({legs:DK,shoes:'#ffffff',sole:'#e9e9f0',eye:'#07060a',pup:[.08,.076],...o,build:q=>{const g=q.H.children.filter(m=>m.isGroup);off=g[g.length-1];const Q=q.L;for(const k of['L','R']){Q['l'+k][0].geometry=new T.CapsuleGeometry(.139,.2,6,24);Q['l'+k][1].geometry=new T.CylinderGeometry(.1129,.1129,.34,24)}eyes=g.slice(0,-1);b(q)}}),p0=c.pose,F=new T.Group();for(const e of eyes)if(e.children[1]?.isGroup)e.children[1].children[0].material=mat('#0d0c13',{glow:1});F.add(...c.root.children);c.root.add(F);F.scale.set(...fit);c.H.scale.set(1.03,1.06,1.03);c.H.position.y+=.105;
 c.pose=(q={})=>{p0.call(c,{...q,hL:[.62,.12,.05],hR:[-.62,.12,.05],pL:[0,-.1,-1],pR:[0,-.1,-1],wide:.95,fL:[.222,0,0,0],fR:[-.222,0,0,0],browUp:-1.1,...pose,head:(q.head||[0,0,0]).map((v,i)=>v*.35+((pose.head||[])[i]||0))});off.visible=false;for(const k of['L','R']){const[a,z]=c.L['l'+k],x=c.L['f'+k].position.x;a.position.set(x,.56,0);z.position.set(x,.3,0);a.quaternion.identity();z.quaternion.identity()}if(noEyes)for(const e of eyes)e.visible=false;for(const k of['L','R'])for(const m of c.L['a'+k])m.scale.set(arm,1,arm);return c};return c};
const NM={},SG={noEyes:1,browUp:-3};
export const REEL=[
['SNOOP DOGG',R({skin:'#6f4d48',hair:BK,top:'#f5d1ee'},({H,up,L})=>{hair(H,BK);shell(H,BK,lerpL([[0,124],[60,100],[75,0],[90,-70],[180,-120]]),{k:1.13,p:2.4});
 for(const s of[-1,1])[[112,50,.2,14],[126,60,.05,16],[138,40,-.08,14],[120,55,-.2,17],[104,30,-.28,16]].forEach(([x,y,z,r],i)=>lock(H,BK,s*x,y,-200+i*5,z,r,i*1.7+s,8));
 for(const s of[-1,1])lens(H,s,46,4,76,58,{r:10,d:.13,z:.03,rz:.02});at(H,G.box(18*U,8*U,.05,.01),'#14131a',0,6,{z:.07});for(const s of[-1,1])add(H,G.box(7*U,24*U,.1,.01),GO,s*101*U,14*HP,.27,{rough:.4});
 stache(H,BK,46,8);grin(H,27,14,'#fff',-61,.03);goat(H);cuff(L,GO);
 const P=[];for(let y=0;y<6;y++)for(let x=0;x<5;x++){const X=(x-2+(y%2?.5:0))*33;if(Math.abs(X)<76)P.push([X*U,TT-(22+y*31)*U,FZ+.002])}dots(up,'#4c3354',P,4.2);armDots(L,'#4c3354',4.2);
 bar(up,[0,24],[0,185],10,GO,{},.0);vee(up,GO,38,26,64,7);vee(up,GO,26,28,76,6,{},.02);for(const s of[-1,1])bd(up,G.cap(9*U,20*U),BK,s*30,57,.02,{r:[0,0,s*.6]});disc(up,GO,90,15)},{...SG,brow:0})],
['ICE SPICE',R({skin:'#e9a786',nose:'#ee9a78',hair:'#e8552b',brow:'#2a1512',browL:.05,browR:.024,top:NV,sleeve:'#e9a786',sleeve2:'#ffffff',liner:1},({H,up,L})=>{const c='#ee5a2c';shell(H,c,lerpL([[0,66],[45,58],[70,20],[100,-10],[180,-60]]),{k:1.14});
 const N=74,g=new T.SphereGeometry(1,20,14),m=new T.InstancedMesh(g,mat(c,{rough:.5,clear:.2}),N),e=new T.Matrix4(),q=new T.Quaternion();let n=0;for(let i=0;i<N;i++){const y=1-(i+.5)/N*1.12,r=Math.sqrt(1-y*y),a=i*2.39996,Z=Math.cos(a)*r,X=Math.sin(a)*r;if(Z>.35&&y<.5&&Math.abs(X)<.82)continue;if(Z>0&&y<-.0)continue;const s=(25+(i*7%5)*3.6)*U;e.compose(V(X*118*U,(34+y*122)*HP,Z*HZ*1.12),q,V(s,s*.95,s));m.setMatrixAt(n++,e)}
 for(let i=0;i<9;i++){const x=-88+i*22,s=(21+i%3*3)*U;e.compose(V(x*U,(74-Math.abs(x)*.16+(i%2)*9)*HP,hz(x,66)+.03),q,V(s,s,s));m.setMatrixAt(n++,e)}m.count=n;m.castShadow=m.receiveShadow=true;m.frustumCulled=false;H.add(m);
 lips(H,'#b02a4c',35,12,.08);at(H,G.ball(30*U,1.6*U,.012),'#6e1832',0,-63,{z:.03,r:[.28,0,.08],...FL});ears(H,SI);
 add(up,G.box(98*U,60*U,.42,.1),'#e9a786',0,TT-2*U,0);const s=new T.Shape();s.moveTo(-30*U,0);s.lineTo(30*U,0);s.lineTo(0,-24*U);bd(up,new T.ShapeGeometry(s),'#e9a786',0,10,.014,FL);vee(up,'#c9d6ea',36,14,42,6,{},.008);cuff(L,SI,.16)},{...NM,head:[0,-.06,.1],look:[-.15,-.1],brow:.25})],
['TRAVIS SCOTT',R({skin:'#6c413c',hair:BK,top:NV,sleeve:'#6c413c'},({H,up,L})=>{hair(H,BK,{k:1.09,p:2.7});for(const s of[-1,1]){[[92,60,.32,6],[106,70,.22,7],[116,66,.1,8],[124,50,-.05,8],[112,60,-.2,10],[98,40,-.28,10],[78,62,.42,5]].forEach(([x,y,z,r],i)=>lock(H,BK,s*x,y,(i==6?-90:-155-((i*37)%48)),z,r,i*2.1+s*2,6))}
 for(const s of[-1,1])lens(H,s,47,10,84,44,{r:12,d:.12,z:.03,rz:.2});at(H,G.box(20*U,9*U,.05,.01),'#14131a',0,2,{z:.07});flatM(H,.06,33);cuff(L,SI);tat(L);chain(up)},{...SG,head:[0,0,-.03]})],
['50 CENT',R({browL:.05,skin:'#875149',nose:'#99503f',hair:BK,top:'#262b45',sleeve:'#875149'},({H,up,L})=>{hair(H,BK,{k:1.09,p:2.8});
 const b=shell(H,'#f4502c',()=>0,{k:1});b.geometry.dispose();const g=new T.CylinderGeometry(1,1,1,40,1,true,-.86,1.72),q=g.attributes.position;b.geometry=g;b.scale.set(HX*1.12,36*HP,HZ*1.13);b.position.y=68*HP;b.material=mat('#f4502c');add(b,g,'#a83018',0,0,0,{s:[.97,1.0,.97],cast:false});
 at(H,G.box(5*U,20*U,.02,.006),'#fff',-52,70,{z:.09,r:[0,0,.3],...FL});flatM(H,.03);ears(H,'#eef3fb');cuff(L,SI);tat(L);
 add(up,G.cyl(46*U,50*U,30*U),'#fff',0,TT+2*U,.02);for(const s of[-1,1]){bd(up,G.box(27*U,118*U,.05,.02),'#17171d',s*62,92,.01);bd(up,G.box(30*U,20*U,.06,.02),'#24242c',s*62,110,.015)}
 vee(up,SI,35,46,112,8);vee(up,SI,20,46,118,6,{},.02);disc(up,SI,146,28,'#9fb2cf');bar(up,[0,64],[0,108],7,'#fff',{},.05);bar(up,[-17,82],[17,82],7,'#fff',{},.05)},{...NM,brow:.35,head:[0,0,.02],look:[.1,-.05]})],
['DJ KHALED',R({browL:.06,skin:'#bc7d69',nose:'#d0715c',hair:BK,top:'#cabcfe',sleeve2:'#bc7d69',w:1.0},({H,up,L})=>{hair(H,BK,{k:1.09,ky:1.03,p:5.5,line:lerpL([[0,94],[20,87],[38,58],[50,20],[62,0],[95,-10],[180,-50]])});beard(H,'#bc7d69',BK,{p:3.2,k:1.06});grin(H,20,11,'#8a3038',-62,.016);
 const f=belly(up,'#cabcfe');const P=[];for(let y=0;y<9;y++)for(let x=0;x<8;x++){const X=(x-3.5+(y%2?.5:0))*32,Y=14+y*30,z=f(X,Y);if(z>.12){const n=V(X/130,(100-Y)/260,.9).normalize();P.push([X*U,TT-Y*U,z+.002,n])}}dots(up,'#8d6cc4',P,5.5);for(const k of['L','R']){const Q=[];for(let y=-1;y<2;y++)for(let a=-1;a<2;a++){const F=a*.9+(y%2)*.4;Q.push([Math.sin(F)*.121,y*.13,Math.cos(F)*.121,V(Math.sin(F),0,Math.cos(F))])}dots(L['a'+k][0],'#8d6cc4',Q,4.5)}
 const z=f(0,70)-FZ;vee(up,'#eaf4fa',47,20,96,8,{},z+.012);vee(up,GO,44,30,78,4,{},z+.006);disc(up,GO,116,17,'#eaf4fa',z+.03)},{...NM,brow:.1,look:[0,0],fL:[.3,0,0,0],fR:[-.3,0,0,0],hL:[.66,.1,.2],hR:[-.66,.1,.2],arm:1.4,fit:[1.0,.98,.95]})],
['CENTRAL CEE',R({skin:'#d48e75',nose:'#e88560',hair:BK,browR:.045,top:NV,sleeve2:'#d48e75'},({H,up,L})=>{const c='#17171c',o={rough:.36,clear:.5};shell(H,c,lerpL([[0,40],[50,34],[80,20],[110,-20],[180,-60]]),{k:1.19,ky:1.2,p:2.6,o});
 brd(H,[[-122,30,.12],[-88,40,hz(88,40)+.08],[-45,42,hz(45,42)+.08],[0,46,hz(0,46)+.09],[45,42,hz(45,42)+.08],[88,40,hz(88,40)+.08],[122,30,.12]],9,c,o);add(H,G.cap(36*U,32*U),c,72*U,150*HP,-.05,{r:[0,0,-.45],...o});add(H,G.box(21*U,8*U,.02,.008),'#fff',58*U,64*HP,.575,{r:[-.2,.4,-.5],...FL,glow:1});
 flatM(H,0,33);ears(H,SI);at(H,G.box(5*U,17*U,.01,.003),'#3a2320',-82,18,{z:.01,r:[0,-.7,0],...FL});cuff(L,SI);tat(L);for(const s of[-1,1])add(up,G.ball(6*U,5*U,6*U),SI,s*55*U,TT-3*U,.17);
 vee(up,SI,40,36,74,6);vee(up,SI,26,38,80,6,{},.02);bar(up,[0,24],[0,180],7,SI,{},.006);bd(up,G.box(56*U,50*U,.06,.012),SI,0,118,.03,{rough:.35})},{...NM,brow:.6,look:[0,0]})],
['LIL WAYNE',R({skin:'#88463e',nose:'#99483a',hair:BK,browR:.04,top:'#1a6b63'},({H,up,L})=>{const y='#e2c06c';hat(H,'#f8f8fb',-1,{ry:57,top:101,patch:'#a5b4cd',pc:[4,-6],bill:'#dfe3ec'});
 for(const s of[-1,1])[[88,76,.42,11],[101,80,.28,13],[114,76,.14,13],[126,66,-.02,13],[116,60,-.18,14],[92,50,-.3,14]].forEach(([x,a,z,r],i)=>lock(H,y,s*x,a,[-145,-203,-184,-198,-180,-184][i],z,r,i*1.9+(s>0?2.6:0),6));
 cross(H);grin(H,29,16);cuff(L,SI);chain(up)},{...NM,brow:.35})],
['EMINEM',R({skin:'#f6c8b6',nose:'#eeaa96',hair:'#f3d56a',brow:'#7c4a30',browR:.042,top:NV},({H})=>{hair(H,'#f5d767',{k:1.06,p:2.35,line:lerpL([[0,64],[35,52],[62,46],[78,22],[95,0],[180,-55]])});for(const[x,y,l,a]of[[-66,60,20,.5],[-38,64,18,.9],[-8,68,18,1.2],[24,68,18,1.5],[52,66,18,1.9],[76,56,18,2.4]])at(H,G.cap(11*U,l*U),'#f8dd74',x,y+4,{z:.045,r:[-.2,0,a],...HR});flatM(H,.12,33);ears(H,SI)},{...NM,brow:.8,head:[0,.05,.09]})],
['MEEK MILL',R({skin:'#6a4845',nose:'#6f9ccb',hair:BK,top:'#f6f7fb'},({H,up,L})=>{hair(H,BK);beard(H,'#6a4845');grin(H,23,11,'#8a4038',-62,.016);hat(H,'#2a2e3c',-1,{top:98,ry:54,patch:'#fff',pc:[-34,-8],pw:[30,32],bill:'#22252f'});
 for(const s of[-1,1])lens(H,s,45,2,76,52,{r:8,d:.08,z:.05});for(const s of[-1,1])add(H,G.box(56*U,4*U,.03,.006),GO,s*46*U,29*HP,hz(46,29)+.1,{r:[0,s*.24,0]});at(H,G.box(13*U,8*U,.04,.01),GO,0,6,{z:.08});ears(H,'#a9d2ee',9);cuff(L,GO);
 vee(up,GO,28,36,66,6);vee(up,'#c4def0',35,38,84,7,{},.02);disc(up,GO,110,26,'#c4def0')},{...SG})],
['6IX9INE',R({skin:'#c2866e',nose:'#dd8264',hair:BK,browR:.042,top:'#e31e3e'},({H,up,L})=>{hat(H,'#da0229',1,{patch:'#2a2a33',pc:[4,-10],top:104,ry:50,bill:'#cc0f2b'});const Y='#fbe03a';
 const br=(s,c1,c2)=>{const g=new T.CylinderGeometry(1,1,1,14),I=[c1,c2].map(c=>{const m=new T.InstancedMesh(g,mat(c),9);m.castShadow=true;m.frustumCulled=false;H.add(m);return m}),e=new T.Matrix4();for(let i=0;i<18;i++){const v=i/17,x=s*(97+Math.sin(v*20)*4+(v>.6?-2:0)),y=66-v*255;e.compose(V(x*U,y*HP,.36-Math.abs(v-.4)*.05),new T.Quaternion().setFromEuler(new T.Euler(.1,0,(i%2?1:-1)*.3)),V((i?14:10)*U,17*HP,14*U));I[i%2].setMatrixAt(i>>1,e)}};br(-1,Y,'#e0218f');br(1,Y,'#3ee06a');
 cross(H);grin(H,29,13);for(const s of[-1,1])at(H,G.cap(3.5*U,17*U),'#24161a',s*78,-42,{z:.008,r:[0,s*.8,s*-.4],...FL});ears(H,SI);
 const m=bandMat(['#e51c3c','#f4772a','#ffe92e','#3bf06a','#5b1ff0'],[TT-16*U,TT-74*U,TT-118*U,TT-154*U]),u=m.userData.u,f=()=>{u.value.copy(up.matrixWorld).invert()};
 const all=[up.children.find(m=>m.isMesh),...[...L.aL,...L.aR].flatMap(m=>[m,...m.children]),add(up,G.box(.8,.95,.44,.2),m,0,TT-94*U,-.01)];for(const s of[-1,1])all.push(brd(up,[[s*62,TT/HP-2,.0],[s*52,TT/HP-26,.2],[s*26,TT/HP-62,.27],[s*8,TT/HP-84,.25]],21,'#fff'));all.push(add(up,G.cyl(64*U,72*U,30*U),m,0,TT+2*U,0));for(const q of all){q.material=m;q.onBeforeRender=f}
 bd(up,G.box(72*U,95*U,.04,.02),'#2c2d38',0,138,.025);chain(up,SI,{z:.05,y:86});},{...NM,brow:.55,look:[-.05,0],arm:1.6,hL:[.65,.1,.05],hR:[-.65,.1,.05]})],
['KENDRICK LAMAR',R({skin:'#5e3d3a',nose:'#75423a',hair:BK,browR:.042,top:'#7ab3d9'},({H,up,L})=>{hair(H,BK,{k:1.19,p:2.4,line:lerpL([[0,52],[45,48],[70,24],[100,-8],[180,-50]])});beard(H,'#5e3d3a');lips(H,'#7d5148',37,8.5,-.03,-65,.004);flatM(H,-.03,33,.012);
 const N=40,g=new T.SphereGeometry(1,16,12),m=new T.InstancedMesh(g,mat(BK,HR),N),e=new T.Matrix4(),q=new T.Quaternion();for(let i=0;i<N;i++){const row=i%3,a=(i/N)*2*PI,s=(29-row*2)*U,y=[62,92,122][row],r=[1.1,1.04,.8][row];e.compose(V(Math.sin(a)*r*114*U,(y-(Math.cos(a)<.3?16:0))*HP,Math.cos(a)*r*HZ),q,V(s,s,s));m.setMatrixAt(i,e)}m.castShadow=true;m.frustumCulled=false;H.add(m);
 const b=new T.Group();H.add(b);b.position.set(-2*U,154*HP,.02);b.rotation.set(.12,0,.2);add(b,G.ball(122*U,37*HP,HZ*1.15),'#7ab3d9',0,0,0,{rough:.7});add(b,G.cyl(100*U,96*U,22*HP),'#7db0d6',4*U,-24*HP,0,{rough:.7});ears(H,'#eef3fb',7);
 bd(up,G.box(78*U,158*U,.03,.01),'#f8f8fb',0,102,.004);chain(up,SI,{z:.03,y:86});for(const s of[-1,1])bd(up,G.cap(9*U,17*U),'#7ab3d9',s*34,58,.04,{r:[0,0,s*.7]})},{...NM,brow:.3})],
['RICK ROSS',R({skin:'#7b4b3f',nose:'#935847',hair:BK,top:'#fbfbfd',sleeve:'#7b4b3f',w:1.0},({H,up,L})=>{beard(H,'#7b4b3f');grin(H,27,11,'#74303a',-62,.016);for(const s of[-1,1])lens(H,s,46,4,76,48,{fr:GO,r:9,ft:5,d:.07,z:.05});at(H,G.box(15*U,6*U,.04,.01),GO,0,12,{z:.09});temple(H,'#2a2228',4,4);
 const f=belly(up,'#fbfbfd',{}),z=f(0,70)-FZ;vee(up,GO,52,18,96,9,{},z+.012);vee(up,GO,18,64,92,5,{},z+.02);disc(up,GO,118,17,'#c4def0',z+.03)},{...SG,fL:[.3,0,0,0],fR:[-.3,0,0,0],hL:[.66,.1,.2],hR:[-.66,.1,.2],arm:1.4,fit:[1.0,.98,.95]})],
['KANYE WEST',R({skin:'#7d7376',hair:BK,top:'#e60535',legs:'#e60535',shoes:'#59617a',sole:'#434a60',glove:'#232734',noEars:1},({H,up,L})=>{for(const k of H.children)k.visible=false;add(H,G.ball(HX*.87,HY*1.08,HZ*1.1),'#7d7376',0,2*HP,0,{rough:.95,clear:0});
 const c='#e8123a';for(const s of[-1,1]){brd(up,[[s*82,TT/HP+14,-.12],[s*76,TT/HP-6,.13],[s*56,TT/HP-44,.27],[s*28,TT/HP-78,.3]],25,'#e01038',{});}add(up,G.box(.02,112*U,.02,.004),'#8c0c26',0,TT-138*U,FZ+.004);add(up,G.cyl(58*U,80*U,34*U),c,0,TT+4*U,-.02)},{noEyes:1,arm:1.6,hL:[.65,.1,.05],hR:[-.65,.1,.05]})],
['PLAYBOI CARTI',R({skin:'#864c44',nose:'#99503f',hair:BK,browR:.042,top:NV},({H,up,L})=>{hair(H,BK,{k:1.08,p:2.5,line:lerpL([[0,72],[40,64],[58,38],[78,4],[105,-20],[180,-55]])});for(const[x,y]of[[-78,60],[-54,66],[-28,70],[24,70],[50,66],[78,58]])at(H,G.cap(5*U,16*U),BK,x,y,{z:.07,...HR});for(const x of[-60,-34,16,46])add(H,G.cap(4*U,14*U),BK,x*U,(134-Math.abs(x)*.12)*HP,.1,HR);
 for(const s of[-1,1]){brd(H,[[s*104,30,-.02],[s*116,-20,.0],[s*132,-52,.02],[s*170,-74,.03]],15,BK);add(H,G.ball(13*U,19*U,13*U),'#f0202f',s*116*U,-6*HP,.07);add(H,G.ball(8*U,10*U,8*U),GO,s*114*U,-32*HP,.08)}
 stache(H,BK,40,5);at(H,G.ball(33*U,17*U,.03),'#15090c',4,-68,{z:.02,r:[.28,0,.05],...FL});at(H,G.ball(27*U,8*U,.02),GO,6,-77,{z:.045,r:[.28,0,.05],...FL});goat(H,BK,-128);cuff(L,GO);
 bar(up,[0,24],[0,182],7,'#aab7cc',{},.0);for(const s of[-1,1])bd(up,G.cap(7*U,20*U),'#23252f',s*31,54,.01,{r:[0,0,s*.7]});chain(up,GO)},{...NM,brow:.5,look:[.1,0]})],
['DRAKE',DRAKE],
['SOULJA BOY',R({skin:'#7a5149',nose:'#99503f',hair:BK,top:'#fcfcfe',sleeve:'#fdf3c4'},({H,up,L})=>{hair(H,BK,{k:1.07,p:2.5,line:lerpL([[0,56],[45,50],[72,46],[95,30],[115,-10],[180,-55]])});
 for(const[c,h,y,r]of[['#fdfcf6',46,58,1.1],[GO,3.5,74,1.108],[GO,3.5,42,1.108]])add(H,new T.CylinderGeometry(HX*r,HX*(r-.005),h*HP,48,1,h<9),c,0,y*HP,0,{s:[1,1,HZ/HX*1.02]});
 for(const s of[-1,1]){const g=new T.Group();H.add(g);g.position.set(s*47*U,-4*HP,hz(47,-4)+.07);g.rotation.y=s*.2;add(g,G.ring(30*U,3.4*U),GO,0,0,0,{rough:.35});add(g,G.cyl(29*U,29*U,.02,32),'#33343f',0,0,-.006,{r:[PI/2,0,0],...SH});add(g,G.box(16*U,2.6*U,.01,.003),'#dfe6f2',s*2*U,11*U,.012,{r:[0,0,s*.7],...FL})}
 at(H,G.box(34*U,5*U,.02,.008),GO,0,-1,{z:.09});temple(H,GO,0,2.6);flatM(H,0,34);ears(H,'#c4def0',7);cuff(L,SI);chain(up)},{...SG})]];

export {R as person,hair as rHair,beard as rBeard,shell as rShell,lerpL,grin,flatM,ears,cuff,tat,chain as rChain,hat as rHat,at as onFace,brd as strand,U as PXU,HP as PXH,SI,GO,BK,NV,SG,NM};
