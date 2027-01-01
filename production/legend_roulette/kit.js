// kit.js : style-aware materials, shapes and the character rig. Styles: A Vinyl Toy, B Comic Pop, C Block World
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export let ST='A',LOW=false;export const setLow=v=>{LOW=v};export const setStyle=s=>{ST=s};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let grad,noise;const cache={};
function texs(){if(!grad){grad=new T.DataTexture(new Uint8Array([95,95,95,255,175,175,175,255,255,255,255,255]),3,1);grad.minFilter=grad.magFilter=T.NearestFilter;grad.needsUpdate=true;
 const r=rng(5),d=new Uint8Array(16*16*4);for(let i=0;i<256;i++){const v=205+((r()*4)|0)*16;d.set([v,v,v,255],i*4)}noise=new T.DataTexture(d,16,16);noise.wrapS=noise.wrapT=T.RepeatWrapping;noise.colorSpace=T.SRGBColorSpace;noise.needsUpdate=true}}
export function halftone(m){m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
 {float l=dot(outgoingLight,vec3(.333))/max(.02,dot(diffuseColor.rgb,vec3(.333)));
  vec2 q=mat2(.707,-.707,.707,.707)*gl_FragCoord.xy/13.;float d=length(fract(q)-.5);
  float k=clamp((.80-l)*1.6,0.,.62);if(l<.80&&d<k)outgoingLight*=.62;}
 #include <opaque_fragment>`)};return m}
// soft edge glow in the colour of the second directional light (core.js `rim`); tune with RIM.k.value
export const RIM={k:{value:1.05}};
export function rimmed(m,k=1){m.onBeforeCompile=s=>{s.uniforms.rimK=RIM.k;s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float rimK;').replace('#include <opaque_fragment>',`
#if NUM_DIR_LIGHTS > 1
 {float f=1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.);f=f*f*(.35+.65*f)*mix(.6,1.,smoothstep(-.75,.15,dot(normalize(normal),(viewMatrix*vec4(0.,1.,0.,0.)).xyz)));outgoingLight+=directionalLights[1].color*(mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.3333))),.55)*.55+.05)*f*rimK*${k.toFixed(2)};}
#endif
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'rim'+k;return m}
export function mat(c,o={}){texs();const key=ST+c+JSON.stringify(o);if(cache[key])return cache[key];let m;
 if(o.glow)m=new T.MeshBasicMaterial({color:c,toneMapped:false});
 else if(ST=='A'){m=o.clear>=.5&&!o.metal?new T.MeshPhysicalMaterial({color:c,roughness:o.rough??.3,clearcoat:o.clear,clearcoatRoughness:.25,envMapIntensity:.5}):new T.MeshStandardMaterial({color:c,roughness:o.metal?.3:Math.max(.66,o.rough??.74),metalness:o.metal?.85:0,envMapIntensity:o.metal?1.3:.5});if(!o.metal&&!o.noRim)rimmed(m,o.rimK??1)}
 else if(ST=='B')m=halftone(new T.MeshToonMaterial({color:c,gradientMap:grad}));
 else m=new T.MeshLambertMaterial({color:c,map:o.flat?null:noise});
 return cache[key]=m}
const OUT=()=>cache.out??=new T.ShaderMaterial({side:T.BackSide,vertexShader:`void main(){vec4 p=vec4(position,1.);vec3 n=normal;
#ifdef USE_INSTANCING
p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
#endif
vec4 mv=modelViewMatrix*p;float w=clamp(-mv.z*.0042,.008,.05);mv.xyz+=normalize(normalMatrix*n)*w;gl_Position=projectionMatrix*mv;}`,fragmentShader:`void main(){gl_FragColor=vec4(.055,.035,.09,1.);}`});
const tex8=(g,w,h,d)=>{const u=g.attributes.uv,n=g.attributes.normal;for(let i=0;i<u.count;i++){const X=Math.abs(n.getX(i))>.5,Y=Math.abs(n.getY(i))>.5;u.setXY(i,u.getX(i)*(X?d:w)*.8+w*3.1,u.getY(i)*(Y?d:h)*.8+h*2.3)}return g};
export const G={
 box:(w,h,d,r=.06)=>ST=='C'?tex8(new T.BoxGeometry(w,h,d),w,h,d):new RoundedBoxGeometry(w,h,d,LOW?1:5,Math.min(r,w/2.01,h/2.01,d/2.01)),
 ball:(x,y,z)=>{if(ST=='C')return G.box(x*1.75,y*1.75,z*1.75);const g=new T.SphereGeometry(1,LOW?12:36,LOW?8:26);g.scale(x,y,z);
   // sphere seams stay smooth: analytic normals
   const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){const v=V(p.getX(i)/x/x,p.getY(i)/y/y,p.getZ(i)/z/z).normalize();n.setXYZ(i,v.x,v.y,v.z)}return g},
 cyl:(a,b,h,s=40)=>ST=='C'?G.box(a*1.8,h,a*1.8):new T.CylinderGeometry(a,b,h,s),
 ring:(R,r)=>new T.TorusGeometry(R,r,LOW?5:14,LOW?14:48),
 tube:(pts,r)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>V(...p))),LOW?8:28,r,LOW?4:10),
 cap:(r,l)=>ST=='C'?G.box(r*1.9,l+r*1.2,r*1.9):new T.CapsuleGeometry(r,l,LOW?3:8,LOW?8:20)};
export function add(p,g,c,x=0,y=0,z=0,o={}){const m=new T.Mesh(g,c.isMaterial?c:mat(c,o));m.position.set(x,y,z);if(o.r)m.rotation.set(...o.r);if(o.s)m.scale.set(...o.s);
 m.castShadow=o.cast??!o.glow;m.receiveShadow=o.recv??true;p.add(m);
 if(ST=='B'&&!o.glow&&!o.noOut){const h=new T.Mesh(g,OUT());m.add(h)}return m}
export function inst(p,g,m,n,out=true){const a=new T.InstancedMesh(g,m,n);a.castShadow=a.receiveShadow=true;a.frustumCulled=false;p.add(a);let b;if(ST=='B'&&out){b=new T.InstancedMesh(g,OUT(),n);b.instanceMatrix=a.instanceMatrix;b.frustumCulled=false;p.add(b)}return a}

// ---------- rabbit ----------
export function rabbitGeo(){const L=[],put=(g,c,x,y,z,r)=>{g=g.index?g.toNonIndexed():g;const e=new T.Matrix4().compose(V(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(...(r||[0,0,0]))),V(1,1,1));g=g.clone().applyMatrix4(e);const n=g.attributes.position.count,a=new Float32Array(n*3),k=new T.Color(c);for(let i=0;i<n;i++)a.set([k.r,k.g,k.b],i*3);g.setAttribute('color',new T.BufferAttribute(a,3));L.push(g)};
 const b=(x,y,z)=>{if(ST=='C')return G.box(x*1.8,y*1.8,z*1.8);const g=new T.SphereGeometry(1,16,12);g.scale(x,y,z);const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){const v=V(p.getX(i)/x/x,p.getY(i)/y/y,p.getZ(i)/z/z).normalize();n.setXYZ(i,v.x,v.y,v.z)}return g};const f=ST=='C'?.02:0;
 put(b(.27,.25,.33),'#ffffff',0,.28,-.05);put(b(.22,.2,.2),'#ffffff',0,.6,.16);
 for(const s of[-1,1]){put(b(.065,.23,.045),'#ffffff',s*.1,.95,.1,[-.15,0,-s*.14]);put(b(.036,.16,.02),'#ff9fb4',s*.1,.95,.14+f,[-.15,0,-s*.14]);
  put(b(.036,.05,.02),'#17101c',s*.09,.64,.335+f);put(b(.055,.016,.018),'#17101c',s*.09,.715,.33+f,[0,0,s*.45]);
  put(b(.075,.06,.12),'#ffffff',s*.13,.06,.2);put(b(.1,.07,.16),'#ffffff',s*.17,.07,-.1)}
 put(b(.03,.022,.02),'#ff7d98',0,.585,.355+f);put(G.box(.05,.055,.02,.008),'#ffffff',0,.515,.35+f);put(b(.09,.09,.09),'#ffffff',0,.33,-.38);
 return mergeGeometries(L.map(g=>{for(const k in g.attributes)if(!['position','normal','uv','color'].includes(k))g.deleteAttribute(k);return g}))}
export function rabbitMat(){texs();const o={vertexColors:true};return ST=='A'?new T.MeshPhysicalMaterial({...o,roughness:.6,clearcoat:.15,envMapIntensity:.5}):ST=='B'?halftone(new T.MeshToonMaterial({...o,gradientMap:grad})):new T.MeshLambertMaterial(o)}

// ---------- characters ----------
// Proportions measured from the reference (units: torso width .8): hip .70, torso .70-1.57, chin 1.525, eye line 2.08, skull top 2.615.
// H (head group) has its origin at the head centre = eye line; head surface radii HX,HY,HZ. fz(x,y) = surface depth.
// makeChar options: skin,nose,hair,brow,top,sleeve,sleeve2,legs,shoes,sole,glove,boots,w,liner,noEars,mouthZ, build(..)
//   mouthZ (>0) marks a bearded face: wider mouth, tall pupils, longer brows by default
//   new: hip (leg length, hook people use .84), pup:[rx,ry] pupil size, hl:[x,y] eye highlight, browR, browL (half length), earIn, mouthY, mouthW, legR
// pose extras: brow / browUp / blink may be [right,left]; mouth: smile flat sad open grin(closed crescent) shout o frown(open sad) smirk; tongue:0|1, mouthW, mouthX, mouthY, pupil, wide, lookL/lookR, headOff:[x,y,z],
//   wink:'L'|'R'|'LR' (chevron ^ closed eye, character's own side; L = viewer's right), sleeve:0..1 or [right,left] (sleeve pulled over the fist; 1 = about half covered), pinch:'L'|'R' (two-finger gesture pointing to the body's midline),
//   thumb: size of the thumb nub (number or [right,left]); by default it turns with the forearm and hides when the forearm points up
export const HIP=.7,HX=.525,HY=.545,HZ=.5;const UP=V(0,1,0);
// egg(y): the lower half tapers slightly toward the chin
export const egg=y=>y<0?1-.08*(y/HY)**2:1;
export const fz=(x,y,k=0)=>egg(y)*(HZ+k)*Math.sqrt(Math.max(.02,1-(x/egg(y)/(HX+k))**2-(y/(HY+k))**2));
function seg(m,a,b){m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(UP,V().copy(b).sub(a).normalize())}
function ik(a,t,l,pole){const d=V().copy(t).sub(a),L=Math.min(d.length(),2*l-.002),n=d.normalize(),h=Math.sqrt(Math.max(0,l*l-L*L/4));const p=V(...pole);p.addScaledVector(n,-p.dot(n)).normalize();const e=V().copy(a).addScaledVector(n,L/2).addScaledVector(p,h);return[e,V().copy(a).addScaledVector(n,L)]}
// round bar along points with a radius per point and round ends (brows, closed eyes)
export function bar(pts,rs,rad=LOW?5:12){const P=[],N=[],I=[],n=pts.length,R=[];const v=pts.map(p=>V(...p));const push=(c,t,r,off)=>R.push([V().copy(c).addScaledVector(t,off),t,r]);
 const tan=i=>V().copy(v[Math.min(n-1,i+1)]).sub(v[Math.max(0,i-1)]).normalize();const E=LOW?2:5;
 for(let k=0;k<E;k++){const a=Math.PI/2*(1-k/E);push(v[0],tan(0),rs(0)*Math.cos(a),-rs(0)*Math.sin(a))}for(let i=0;i<n;i++)push(v[i],tan(i),rs(i/(n-1)),0);for(let k=1;k<=E;k++){const a=Math.PI/2*k/E;push(v[n-1],tan(n-1),rs(1)*Math.cos(a),rs(1)*Math.sin(a))}
 const Z=V(0,0,1);R.forEach(([c,t,r])=>{const b=V().crossVectors(t,Z).normalize(),z=V().crossVectors(b,t);for(let j=0;j<=rad;j++){const a=j/rad*6.28319;P.push(...V().copy(c).addScaledVector(b,Math.cos(a)*r).addScaledVector(z,Math.sin(a)*r).toArray())}});
 for(let i=0;i<R.length-1;i++)for(let j=0;j<rad;j++){const a=i*(rad+1)+j,b=a+rad+1;I.push(a,b,a+1,b,b+1,a+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();const q=g.attributes.normal;for(let i=0;i<R.length;i++){const a=i*(rad+1),b=a+rad;const m=V(q.getX(a)+q.getX(b),q.getY(a)+q.getY(b),q.getZ(a)+q.getZ(b)).normalize();q.setXYZ(a,m.x,m.y,m.z);q.setXYZ(b,m.x,m.y,m.z)}
 g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(P.length/3*2),2));return g}
// mouth outlines: w half width, c corner height, t/b centre height of the upper/lower edge, sk = one-sided lift, te teeth height, tg tongue height
const MOUTH={smile:[.125,.008,-.006,-.028,0,0,0],flat:[.1,-.004,.008,-.009,0,0,0],sad:[.1,-.016,.013,-.007,0,0,0],smirk:[.115,.002,-.006,-.026,.02,0,0],grin:[.125,.028,0,-.054,0,0,0],
 open:[.12,.04,.012,-.098,0,.03,.045],shout:[.13,.045,.02,-.15,0,.036,.06],frown:[.11,0,.056,-.066,0,.036,.03],o:[.07,-.02,.05,-.09,0,0,.03]};
// mouth sheets are pulled toward the camera in depth only, so a protruding lip patch or beard never swallows them
const mouthMat=(c,pull)=>cache['mouth'+c+pull]??=(()=>{const m=new T.MeshStandardMaterial({color:c,roughness:.7,envMapIntensity:.4,side:T.DoubleSide});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
 {vec4 q=mvPosition;q.xyz*=1.-${pull.toFixed(3)}/length(q.xyz);vec4 c2=projectionMatrix*q;gl_Position.z=c2.z/c2.w*gl_Position.w;}`)};m.customProgramCacheKey=()=>'mouth'+pull;return m})();
// near-black pupils: almost no diffuse or environment grey, only a faint sharp glint
const inky=c=>cache['ink'+c]??=new T.MeshPhysicalMaterial({color:c,roughness:.3,specularIntensity:.3,envMapIntensity:.25});
export function makeChar(d){const C=ST=='C',root=new T.Group(),up=new T.Group(),H=new T.Group(),hip=d.hip||HIP;root.add(up);up.position.y=hip;H.position.set(0,1.37,0);up.add(H);
 const w=d.w||.8,skin=new T.Color(d.skin),tone=(k,c='#c8402a')=>'#'+skin.clone().lerp(new T.Color(c),k).getHexString();
 add(up,G.box(w,.87,.52,.14),d.top,0,.435,0);add(up,G.cyl(.15,.165,.2),d.skin,0,.86,0);
 let hg;if(C)hg=G.box(1.02,.94,.9);else{hg=new T.SphereGeometry(1,LOW?16:56,LOW?12:40);const p=hg.attributes.position,n=hg.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),v=V(x/HX,y/HY,z/HZ).normalize();const e=egg(y*HY);if(y<0){v.y=(y+.16*y*(1-y*y))/HY;v.x*=1;v.normalize()}p.setXYZ(i,x*HX*e,y*HY,z*HZ*e);n.setXYZ(i,v.x,v.y,v.z)}}
 add(H,hg,d.skin);if(!d.noEars)for(const s of[-1,1]){add(H,G.ball(.08,.115,.075),d.skin,s*(HX+.005),-.015,-.03);if(d.earIn)add(H,G.ball(.045,.075,.03),d.earIn,s*(HX+.025),-.015,.025,{r:[0,s*.55,0]})}
 const eyes=[],pup=[],brow=[],lids=[],chev=[],thumbs=[],EX=.219,EY=.01,ER=d.mouthZ?[.143,.138,.108]:[.133,.134,.105],bd=!!d.mouthZ,pr=d.pup||(bd?[.07,.087]:[.074,.076]),hl=d.hl||(bd?[-.004,.044]:[-.024,.034]),bl2=d.browL||(bd?.122:.105),br=d.browR?Math.min(d.browR,.04):.034;
 for(const s of[-1,1]){const E=new T.Group();E.position.set(s*EX,EY,fz(EX,EY)-.03);H.add(E);E.rotation.y=s*.3;
  add(E,G.ball(...ER),'#fbf8f6',0,0,0,{flat:1,rough:.45,clear:.5,cast:false});
  const P=new T.Group();E.add(P);add(P,G.ball(pr[0],pr[1],.026),ST=='A'?inky(d.eye||'#060406'):d.eye||'#120d12',0,0,0,{flat:1,noOut:1,cast:false});const h=add(P,G.ball(.022,.022,.018),'#ffffff',hl[0],hl[1],.024,{flat:1,rough:.6,noOut:1,noRim:1,cast:false});h.renderOrder=1;
  const lid=new T.Group();H.add(lid);lid.position.set(s*EX,EY-.015,0);{const pts=[];for(let i=0;i<=12;i++){const u=i/6-1,x=EX+u*.098,y=0;pts.push([s*u*.098,y,fz(x,EY-.015+y)+.004])}if(s<0)pts.reverse();add(lid,bar(pts,()=>.019),'#1f1518',0,0,0,{flat:1,noOut:1,noRim:1})}lid.visible=false;
  const cv=new T.Group();H.add(cv);cv.position.set(s*EX,EY,0);{const pts=[];for(let i=0;i<=16;i++){const u=i/8-1,x=EX+u*.12,y=.026-.044*Math.sqrt(u*u+.004);pts.push([s*u*.12,y,fz(x,EY+y)+.006])}if(s<0)pts.reverse();add(cv,bar(pts,()=>.021),'#1f1518',0,0,0,{flat:1,noOut:1,noRim:1})}cv.visible=false;chev.push(cv);
  const bp=[];for(let i=0;i<=10;i++){const u=i/5-1,x=.195+u*bl2;bp.push([s*u*bl2,.003*(1-u*u),fz(x,.225)-fz(.195,.225)])}if(s<0)bp.reverse();const rr=u=>{const o=s<0?1-u:u;return br*(1-(bd?.22:.4)*o)};
  const B=add(H,bar(bp,rr),d.brow||d.hair||'#2a1a14',s*.195,.225,fz(.195,.225)+.01,{flat:1,rough:.8});eyes.push(E);pup.push(P);brow.push(B);lids.push(lid);
  if(d.liner){const L=[[.345,.085],[.415,.135]].map(([x,y])=>[s*x,y,fz(x,y)+.03]);add(H,bar(s<0?L.reverse():L,u=>.008+.007*(s<0?1-u:u)),'#1a0e12',0,0,0,{flat:1,noOut:1,noRim:1})}}
 if(!C)add(H,G.ball(.078,.057,.075),d.nose||tone(.3,'#e0482c'),0,-.09,fz(0,-.09)+.02);else add(H,G.box(.14,.14,.1),d.nose||d.skin,0,-.12,.49);
 // mouth: three sheets wrapped on the head surface, rebuilt by pose()
 const MY=d.mouthY??(d.mouthZ?-.2:-.25),M=new T.Group();H.add(M);M.position.set(0,0,d.mouthZ||0);const nx=LOW?8:28,ny=LOW?2:6;
 const sheet=(c,k,front)=>{const g=new T.PlaneGeometry(1,1,nx,ny),m=add(M,g,ST=='A'?mouthMat(c,(d.mouthPull??(d.mouthZ?.12:.02))+k):c,0,0,0,{flat:1,rough:.7,noOut:1,noRim:1,cast:false,recv:false});m.frustumCulled=false;return(f,on)=>{m.visible=on;if(!on)return;const p=g.attributes.position;let i=0;for(let r=0;r<=ny;r++)for(let q=0;q<=nx;q++,i++){const[x,y0,y1]=f(q/nx*2-1),y=y0+(y1-y0)*r/ny;p.setXYZ(i,x,y,fz(x,y)+k)}p.needsUpdate=true;if(!front)g.computeVertexNormals();else{const n=g.attributes.normal;for(i=0;i<p.count;i++){const v=V(p.getX(i)*2,.12+(p.getY(i)-MY)*2.5,1).normalize();n.setXYZ(i,v.x,v.y,v.z)}n.needsUpdate=true}}};
 const lip=d.mouthZ&&d.lip!==false?sheet('#'+skin.getHexString(),.002,1):null,mo=sheet('#2f0610',.005),tg=sheet('#f4568a',.008),te=sheet(d.teeth||'#fdf6ee',.011);
 const mouth=q=>{let[W,c,t,b,sk,h,l]=MOUTH[/*bdSmile*/d.mouthZ&&(q.mouth=='smile'||!MOUTH[q.mouth])?'grin':q.mouth]||MOUTH.smile;const op=h||l,bo=!!d.mouthZ&&(q.mouth=='open'||q.mouth=='shout'),kk=bo?Math.min(1,Math.max(0,(q.open-.4)/.4)):0,arch=op&&t>c;W*=(d.mouthW||(d.mouthZ?1.32:1))*(q.mouthW||1);const o=op?Math.max(.12,q.open):1;if(op){b=c+(b-c)*(arch?.35+.65*o:d.mouthZ?.65+.35*o:.45+.55*o);t=arch?c+(t-c)*(.55+.45*o):t;W*=.92+.08*o;h=Math.min(h,(t-b)*.36);l*=Math.min(1.2,o)}if(bo){c=.034-.03*kk;t=.008+.02*kk;b=-.078-.034*Math.min(1,o)*kk-(q.mouth=='shout'?.025:0);W*=1.04+.09*kk;h=.036;l=.036+.008*kk}if((q.tongue??(bo&&q.open<.6?0:1))==0)l=0;
  const X=q.mouthX||0,Y=MY+(q.mouthY||0)+.026*kk,el=(u,p)=>Math.pow(Math.max(0,1-Math.pow(Math.abs(u),p)),1/p),cr=u=>Y+c+sk*u;
  const top=u=>cr(u)+(t-c)*(arch?el(u,2.1):1-u*u),bot=u=>cr(u)+(b-c)*(op?el(u,arch?2.1:bo?1.8+.2*kk:d.mouthZ?1.75:2):1-u*u);
  // skin around a bearded mouth, as in the reference: a lens a little wider and deeper than the mouth
  if(lip){const lc=Math.max(c,.022);lip(u=>{u=Math.sin(u*1.5708);const v=u*Math.max(W*(1.16-.11*kk),.158);return[X+v,Y+lc-.004+.04*(1-u*u),Y+lc-.004+(Math.min(b,-.05)-lc-.024+.026*kk)*el(u,2)]},true)}
  mo(u=>{u=Math.sin(u*1.5708);return[X+u*W,top(u),bot(u)]},true);
  if(arch){const k=Y+t-h;te(u=>{u=Math.sin(u*1.5708);return[X+u*W,Math.max(top(u),k+.002*(1-u*u)),k]},h>.008)}else te(u=>{u*=.76;return[X+u*W,top(u)-.001,Math.max(bot(u)+.004,top(u)-h*(1-.35*u*u))]},h>.008);
  tg(u=>{u*=.68;return[X+u*W,Math.max(bot(u),Math.min(top(u),Y+b+l+.004*(1-u*u))),bot(u)+.001]},l>.012&&(t-b)>.06)};
 // limbs: capsule upper parts, flat-ended lower parts (the seam at elbow/knee is part of the look)
 const L={},la=.33,ll=(hip-.13)/2,long=hip>.78,tube=(a,b,h)=>C?G.box(a*1.9,h,a*1.9):new T.CylinderGeometry(a,b,h,LOW?8:28,1);for(const s of[-1,1]){const k=s<0?'R':'L',ac=d.sleeve||d.top,ac2=d.sleeve2||ac;
  const fo=add(up,tube(.104,.1,la),ac2);add(fo,G.ball(.104,.104,.104),ac2,0,-la/2,0);L['a'+k]=[add(up,G.cap(.108,la),ac),fo];const h=new T.Group();up.add(h);add(h,G.ball(.115,.115,.115),d.glove||d.skin);thumbs.push(add(h,G.ball(.04,.04,.04),d.glove||d.skin,0,.1,0));const fg=add(h,mergeGeometries([[[-.03,.03,.05],[-.185,.098,.07]],[[-.03,-.012,.05],[-.172,.002,.07]]].map(([a,b])=>bar([a,[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2],b].map(p=>[s*p[0],p[1],p[2]]),()=>.036))),d.glove||d.skin);fg.visible=false;const sv=add(up,G.ball(.127,.127,.127),ac2);sv.visible=false;L['s'+k]=sv;L['p'+k]=fg;L['h'+k]=h;
  if(d.cuff)add(h,G.cyl(.15,.15,.09),d.cuff,0,0,0).visible=false;
  const lr=d.legR||(long?.155:.115),lo=add(root,tube(d.boots?.158:lr,d.boots?.158:lr,ll),d.boots||d.legs);L['l'+k]=[add(root,G.cap(long?.158:.145,ll),d.legs),lo];const f=new T.Group();root.add(f);add(f,G.box(.4,.275,.58,.1),d.shoes,0,.025,.08);add(f,G.box(.33,.04,.51,.02),d.sole||'#20243c',0,-.105,.08);L['f'+k]=f}
 let H0=[0,0,0];
 d.build&&d.build({H,up,root,C,L});
 return{root,up,H,L,pose(p={}){const q={bob:0,lean:0,tilt:0,turn:0,head:[0,0,0],hL:[.52,.1,.08],hR:[-.52,.1,.08],fL:[.205,0,0,0],fR:[-.205,0,0,0],look:[0,0],blink:0,brow:0,browUp:0,mouth:'smile',open:1,...p},of=(v,i)=>Array.isArray(v)?v[i]:v;
  up.position.y=hip+q.bob;up.rotation.set(q.lean,q.turn,q.tilt);H.rotation.set(...q.head);const ho=q.headOff||[0,0,0];H.position.x+=ho[0]-H0[0];H.position.y+=ho[1]-H0[1];H.position.z+=ho[2]-H0[2];H0=ho;
  for(const s of[-1,1]){const k=s<0?'R':'L',i=s<0?0:1;
   const a=V(s*(w/2+.0),.69,0);const t=V(...q['h'+k]),[e,b]=ik(a,t,la,q['p'+k]||[s*.7,-.5,-.6]);seg(L['a'+k][0],a,e);seg(L['a'+k][1],b,e);L['a'+k][1].scale.set(1,1,1);L['h'+k].position.copy(b).addScaledVector(V().copy(b).sub(e).normalize(),.075);
   const ft=q['f'+k],h=V(s*.19,hip+q.bob,0),F=V(ft[0],.13+ft[1],ft[2]);const [e2,b2]=ik(h,V(F.x,F.y+.06,F.z),ll*.95,[0,0,1]);seg(L['l'+k][0],h,e2);seg(L['l'+k][1],e2,b2);L['f'+k].position.copy(b2).y-=.06;L['f'+k].rotation.x=ft[3]||0;if(ft[3])L['f'+k].position.addScaledVector(V().copy(b2).sub(e2).normalize(),.13*Math.abs(Math.sin(ft[3])));
   const bl=of(q.blink,i);eyes[i].visible=bl<.6;eyes[i].scale.set(1,(q.wide||1)*(1-bl*.7),1);lids[i].visible=bl>=.6;const wk=!!q.wink&&(q.wink===true?k=='L':String(q.wink).includes(k));chev[i].visible=wk;if(wk)eyes[i].visible=lids[i].visible=false;
   const fw=V().copy(b).sub(e).normalize(),tv=V(-s*.22,.95,.5);tv.addScaledVector(fw,-.6*tv.dot(fw)).normalize();const lift=Math.min(1,Math.max(0,(fw.y+.05)/.3,(fw.z-.45)/.3)),tb=of(q.thumb??(1-lift*lift*(3-2*lift)),i);thumbs[i].visible=tb>.05;thumbs[i].scale.setScalar(Math.max(.01,tb));thumbs[i].position.copy(tv).multiplyScalar(.092+(tb-1)*.012);const sl=of(q.sleeve||0,i);L['s'+k].visible=sl>0;if(sl>0)L['s'+k].position.copy(L['h'+k].position).addScaledVector(fw,-.115+.065*sl).add(V(s*.022*sl,0,.012*sl));L['p'+k].visible=!!q.pinch&&String(q.pinch).includes(k);
   const lk=q['look'+k]||q.look,X=Math.max(-.098,Math.min(.098,lk[0]*.078-s*.038)),Y=lk[1]*.07;pup[i].position.set(X,Y,ER[2]*Math.sqrt(Math.max(.05,1-(X/ER[0])**2-(Y/ER[1])**2)));pup[i].rotation.set(-Y/ER[1]*.7,X/ER[0]*.75,0);pup[i].scale.set(q.pupil||1,(q.pupil||1)/(q.wide||1),1);
   const by=.225+of(q.browUp,i)*.07-(bl>=.6?.03:0);brow[i].position.y=by;brow[i].position.z=fz(.195,by)+.01;brow[i].rotation.set(0,0,s*of(q.brow,i)*.38)}
  mouth(q);return this}}}

// bake a posed character into one vertex-coloured geometry, for crowds
export function bake(root){root.updateMatrixWorld(true);const L=[],k=new T.Color();root.traverseVisible(m=>{if(!m.isMesh)return;let g=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();g.applyMatrix4(m.matrixWorld);for(const a in g.attributes)if(a!='position'&&a!='normal')g.deleteAttribute(a);const n=g.attributes.position.count,c=new Float32Array(n*3);k.copy(m.material.color);for(let i=0;i<n;i++)c.set([k.r,k.g,k.b],i*3);g.setAttribute('color',new T.BufferAttribute(c,3));L.push(g)});return mergeGeometries(L)}
