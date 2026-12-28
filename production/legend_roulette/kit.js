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
export function mat(c,o={}){texs();const key=ST+c+JSON.stringify(o);if(cache[key])return cache[key];let m;
 if(o.glow)m=new T.MeshBasicMaterial({color:c,toneMapped:false});
 else if(ST=='A')m=new T.MeshPhysicalMaterial({color:c,roughness:o.metal?.25:o.rough??.56,metalness:o.metal?.9:0,clearcoat:o.metal?0:(o.clear??.14),clearcoatRoughness:.42,envMapIntensity:o.metal?1.3:.55});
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
const HIP=.64,UP=V(0,1,0);
function seg(m,a,b){m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(UP,V().copy(b).sub(a).normalize())}
function ik(a,t,l,pole){const d=V().copy(t).sub(a),L=Math.min(d.length(),2*l-.002),n=d.normalize(),h=Math.sqrt(Math.max(0,l*l-L*L/4));const p=V(...pole);p.addScaledVector(n,-p.dot(n)).normalize();const e=V().copy(a).addScaledVector(n,L/2).addScaledVector(p,h);return[e,V().copy(a).addScaledVector(n,L)]}
export function makeChar(d){const C=ST=='C',root=new T.Group(),up=new T.Group(),H=new T.Group();root.add(up);up.position.y=HIP;H.position.set(0,1.36,0);up.add(H);
 const w=d.w||.74;
 add(up,G.box(w,.88,.5,.17),d.top,0,.42,0);add(up,G.cyl(.15,.17,.2),d.skin,0,.9,0);
 // head: soft pear shape, narrower at the jaw
 let hg;if(C)hg=G.box(1.02,.94,.9);else{const a1=LOW?16:48,b1=LOW?12:36;hg=new T.SphereGeometry(1,a1,b1);const p=hg.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setXYZ(i,p.getX(i)*.57*(1+.09*y),y*.54,p.getZ(i)*.5*(1+.04*y))}hg.computeVertexNormals();const n=hg.attributes.normal;for(let j=0;j<=b1;j++){const a=j*(a1+1),b=a+a1,q=V(n.getX(a)+n.getX(b),n.getY(a)+n.getY(b),n.getZ(a)+n.getZ(b)).normalize();n.setXYZ(a,q.x,q.y,q.z);n.setXYZ(b,q.x,q.y,q.z)}}
 add(H,hg,d.skin);for(const s of[-1,1])if(!d.noEars)add(H,G.ball(.09,.12,.07),d.skin,s*(C?.55:.575),-.03,0);
 const fz=(x,y)=>C?.45:.5*Math.sqrt(1-(x/.57)**2-(y/.54)**2);
 const eyes=[],pup=[],brow=[],lids=[];
 for(const s of[-1,1]){const E=new T.Group();E.position.set(s*.205,.03,fz(.205,.03)-(C?.0:.045));H.add(E);if(!C)E.rotation.y=s*.2;
  add(E,C?G.box(.27,.27,.03):G.ball(.155,.18,.085),'#ffffff',0,0,0,{flat:1,rough:.2,clear:1,cast:false});
  const P=new T.Group();E.add(P);add(P,C?G.box(.14,.17,.03):G.ball(.083,.1,.035),d.eye||'#1c1118',0,0,C?.01:.07,{flat:1,rough:.15,clear:1,noOut:1,cast:false});add(P,C?G.box(.05,.05,.02):G.ball(.028,.032,.016),'#ffffff',.03,.045,C?.022:.1,{glow:1});
  const lid=new T.Group();E.parent.add(lid);lid.position.set(s*.205,.02,fz(.205,.02)+.012);lid.rotation.y=C?0:s*.35;add(lid,C?G.box(.27,.05,.03):G.tube([[-.13,0,0],[0,-.045,.02],[.13,0,0]],.02),'#1c1118',0,0,0,{flat:1,noOut:1});lid.visible=false;
  const B=add(H,C?G.box(.3,.075,.05):G.cap(d.browR||.034,.17),d.brow||d.hair||'#2a1a14',s*.21,.255,fz(.21,.255)+.022,{flat:1,noOut:0});eyes.push(E);pup.push(P);brow.push(B);lids.push(lid);
  if(d.liner){add(H,G.box(.1,.03,.03,.012),'#1c1118',s*.365,.1,fz(.365,.1)+.015,{r:[0,s*.8,s*.35],flat:1,noOut:1})}}
 if(!C)add(H,G.ball(.075,.062,.07),d.nose||d.skin,0,-.1,fz(0,-.1)+.02);else add(H,G.box(.14,.14,.1),d.nose||d.skin,0,-.12,.49);
 const M=new T.Group();H.add(M);M.position.set(0,-.27,fz(0,-.27)+.004+(d.mouthZ||0));M.rotation.x=C?0:.3;const mt={};
 const ln=k=>{const g=new T.Group();M.add(g);if(C){add(g,G.box(.26,.05,.03),'#3a1420',0,0,0,{flat:1});if(k)for(const s of[-1,1])add(g,G.box(.05,.05,.03),'#3a1420',s*.15,k*.05,0,{flat:1})}else add(g,G.tube([[-.13,k*.05,-.03],[-.06,-k*.012,.0],[.06,-k*.012,.0],[.13,k*.05,-.03]],.016),'#3a1420',0,0,0,{noOut:1});return g};
 mt.smile=ln(1);mt.flat=ln(0);mt.sad=ln(-1);
 const O=new T.Group();M.add(O);mt.open=O;add(O,C?G.box(.3,.24,.03):G.ball(.15,.12,.035),'#3d0f1d',0,0,0,{flat:1,rough:.5});add(O,C?G.box(.2,.08,.03):G.ball(.085,.045,.025),'#ff5a6e',0,-.06,C?.01:.02,{flat:1,noOut:1});add(O,G.box(.17,.035,.02,.012),'#ffffff',0,.075,.026,{flat:1,noOut:1});
 // limbs
 const L={},la=.33,ll=.3;for(const s of[-1,1]){const k=s<0?'R':'L';
  L['a'+k]=[add(up,G.cap(.12,la),d.sleeve||d.top),add(up,G.cap(.112,la),d.sleeve2||d.sleeve||d.top)];const h=new T.Group();up.add(h);add(h,G.ball(.135,.135,.135),d.glove||d.skin);add(h,G.ball(.05,.075,.05),d.glove||d.skin,-s*.09,.07,.05);L['h'+k]=h;
  if(d.cuff)add(h,G.cyl(.15,.15,.09),d.cuff,0,0,0).visible=false;
  L['l'+k]=[add(root,G.cap(.145,ll),d.legs),add(root,G.cap(d.boots?.158:.14,ll),d.boots||d.legs)];const f=new T.Group();root.add(f);add(f,G.box(.37,.27,.58,.11),d.shoes,0,.03,.1);if(d.sole)add(f,G.box(.38,.06,.59,.03),d.sole,0,-.09,.1);L['f'+k]=f}
 d.build&&d.build({H,up,root,C,L});
 return{root,up,H,L,pose(p={}){const q={bob:0,lean:0,tilt:0,turn:0,head:[0,0,0],hL:[.52,.1,.08],hR:[-.52,.1,.08],fL:[.19,0,0,0],fR:[-.19,0,0,0],look:[0,0],blink:0,brow:0,browUp:0,mouth:'smile',open:1,...p};
  up.position.y=HIP+q.bob;up.rotation.set(q.lean,q.turn,q.tilt);H.rotation.set(...q.head);
  for(const s of[-1,1]){const k=s<0?'R':'L',i=s<0?0:1;
   const a=V(s*(w/2+.02),.68,0);const t=V(...q['h'+k]),[e,b]=ik(a,t,la,q['p'+k]||[s*.7,-.5,-.6]);seg(L['a'+k][0],a,e);seg(L['a'+k][1],e,b);L['h'+k].position.copy(b).addScaledVector(V().copy(b).sub(e).normalize(),.075);
   const ft=q['f'+k],h=V(s*.18,HIP+q.bob,0),F=V(ft[0],.13+ft[1],ft[2]);const [e2,b2]=ik(h,V(F.x,F.y+.06,F.z),ll*.95,[0,0,1]);seg(L['l'+k][0],h,e2);seg(L['l'+k][1],e2,b2);L['f'+k].position.copy(b2).y-=.06;L['f'+k].rotation.x=ft[3]||0;if(ft[3])L['f'+k].position.addScaledVector(V().copy(b2).sub(e2).normalize(),.13*Math.abs(Math.sin(ft[3])));
   const bl=Array.isArray(q.blink)?q.blink[i]:q.blink;eyes[i].visible=bl<.6;eyes[i].scale.set(1,(q.wide||1)*(1-bl*.7),1);lids[i].visible=bl>=.6;
   pup[i].position.set(q.look[0]*.065,q.look[1]*.07,-Math.abs(q.look[0])*.012);pup[i].scale.set(q.pupil||1,q.pupil||1,1);
   brow[i].position.y=.255+q.browUp*.07-(bl>=.6?.04:0);brow[i].rotation.set(0,0,(C?0:Math.PI/2)+s*q.brow*.38)}
  for(const k in mt)mt[k].visible=k==q.mouth;mt.open.scale.set(.75+.35*q.open,Math.max(.12,q.open),1);return this}}}

// bake a posed character into one vertex-coloured geometry, for crowds
export function bake(root){root.updateMatrixWorld(true);const L=[],k=new T.Color();root.traverseVisible(m=>{if(!m.isMesh)return;let g=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();g.applyMatrix4(m.matrixWorld);for(const a in g.attributes)if(a!='position'&&a!='normal')g.deleteAttribute(a);const n=g.attributes.position.count,c=new Float32Array(n*3);k.copy(m.material.color);for(let i=0;i<n;i++)c.set([k.r,k.g,k.b],i*3);g.setAttribute('color',new T.BufferAttribute(c,3));L.push(g)});return mergeGeometries(L)}
