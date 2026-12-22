import * as THREE from './node_modules/three/build/three.module.js';
import {World,KIT,V,ss,back} from './scene.js';
const Q=new URLSearchParams(location.search),style=Q.get('style')||'ink',SC=+(Q.get('ss')||1.5);
const W=1080*SC|0,Ht=1920*SC|0;const o=document.getElementById('o'),X=o.getContext('2d');
const R=new THREE.WebGLRenderer({preserveDrawingBuffer:true,antialias:false});R.setSize(W,Ht,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputColorSpace=THREE.LinearSRGBColorSpace;
const w=new World(style),S=w.scene,cam=new THREE.PerspectiveCamera(32,1080/1920,.1,30);
const clay=style==='clay';
const key=new THREE.DirectionalLight('#fff',clay?2.6:Math.PI);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-2.6,right:2.6,top:2.8,bottom:-2.2,near:.5,far:14});key.shadow.bias=-.0006;key.shadow.normalBias=.012;key.shadow.radius=clay?7:1.5;S.add(key,key.target);
const hemi=new THREE.HemisphereLight('#dff0ff','#c98f6a',1.25),rim=new THREE.DirectionalLight('#ffd0a0',1.1);if(clay){S.add(hemi,rim)}
// materials
const srgb=c=>new THREE.Color(c);const M={flat:{},pbr:{},id:{}};const lamb=new THREE.MeshLambertMaterial({color:'#fff',side:THREE.DoubleSide});
const nt=clay?(()=>{const n=512,D=new Float32Array(n*n*4);const h=(x,y,k)=>{const q=Math.sin(x*127.1+y*311.7+k*74.7)*43758.5453;return q-Math.floor(q)};const prints=[[90,120,.4],[330,60,1.3],[230,300,2.2],[430,410,.1],[70,420,2.8]];
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){let v=0;for(const[k,a]of[[6,.5],[14,.32],[34,.16],[90,.05]]){const X=x/n*k,Y=y/n*k,xi=Math.floor(X),yi=Math.floor(Y);let f=X-xi,g=Y-yi;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);const a0=h(xi%k,yi%k,k),b=h((xi+1)%k,yi%k,k),c=h(xi%k,(yi+1)%k,k),d=h((xi+1)%k,(yi+1)%k,k);v+=a*(a0+(b-a0)*f+(c-a0)*g+(a0-b-c+d)*f*g)}
  for(const[px,py,r]of prints){const dx=x-px,dy=y-py,c=Math.cos(r),s=Math.sin(r),u=(dx*c+dy*s)/1.35,w2=-dx*s+dy*c+u*u*.012,q=u*u+w2*w2;if(q<1500)v+=.035*Math.sin(Math.sqrt(q)*1.25)*Math.exp(-q/380)}
  D[(y*n+x)*4]=v}const t=new THREE.DataTexture(D,n,n,THREE.RGBAFormat,THREE.FloatType);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t})():null;const seed={value:0};
function pbr(c){const m=new THREE.MeshPhysicalMaterial({color:srgb(w.k.c[c]),roughness:c==='white'||c==='pupil'||c==='salt'?.18:.62,clearcoat:.12,clearcoatRoughness:.5,side:THREE.DoubleSide,sheen:.25,sheenRoughness:.6});
 m.onBeforeCompile=s=>{s.uniforms.nt={value:nt};s.uniforms.sd=seed;const smooth=(c==='pupil'||c==='white'||c==='salt')?0:1;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 oP;varying vec3 oN;').replace('#include <begin_vertex>','#include <begin_vertex>\noP=(modelMatrix*vec4(position,1.)).xyz;oN=mat3(modelMatrix)*normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 oP;varying vec3 oN;uniform sampler2D nt;uniform float sd;float tri(vec3 p){vec3 a=abs(normalize(oN));a/=a.x+a.y+a.z;p=p*1.5+sd;return texture2D(nt,p.yz).r*a.x+texture2D(nt,p.xz).r*a.y+texture2D(nt,p.xy).r*a.z;}')
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>\n{float h=tri(oP)*${smooth?'.013':'0.'};vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 gg=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2);normal=normalize(abs(dt)*normal-gg);}`)
  .replace('#include <color_fragment>',`#include <color_fragment>\ndiffuseColor.rgb*=.93+.14*tri(oP*.7);`)};return m}
const idm=i=>new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{i:{value:i/255}},vertexShader:'varying vec3 n;void main(){n=normalMatrix*normal;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float i;varying vec3 n;void main(){vec3 q=normalize(n);if(q.z<0.)q=-q;gl_FragColor=vec4(q*.5+.5,i);}'});
function setMat(k){S.traverse(m=>{if(!m.isMesh)return;const u=m.userData;if(k==='light')m.material=lamb;else if(k==='flat')m.material=M.flat[u.c]||(M.flat[u.c]=new THREE.MeshBasicMaterial({color:(c=>{const q=new THREE.Color();q.setStyle(c,THREE.LinearSRGBColorSpace);return q})(w.k.c[u.c]),side:THREE.DoubleSide}));else if(k==='id')m.material=M.id[u.id]||(M.id[u.id]=idm(u.id));else m.material=M.pbr[u.c]||(M.pbr[u.c]=pbr(u.c))})}
const rt=(f=THREE.NearestFilter,hf=false)=>new THREE.WebGLRenderTarget(W,Ht,{minFilter:f,magFilter:f,type:hf?THREE.HalfFloatType:THREE.UnsignedByteType,samples:0});
const A=rt(clay?THREE.LinearFilter:THREE.NearestFilter,clay),B=rt(),C=rt(THREE.LinearFilter);B.depthTexture=new THREE.DepthTexture(W,Ht,THREE.UnsignedIntType);
const common=`precision highp float;varying vec2 uv_;uniform sampler2D A,B,C,D;uniform vec2 res;uniform float t,sc,spot,warm;uniform vec2 sp;
float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float dep(vec2 u){float z=texture2D(D,u).r;return .1*30./(30.-z*29.9);}
vec2 edge(vec2 u,float r){vec4 c=texture2D(B,u);float d=dep(u);float e=0.,big=0.;for(int k=0;k<8;k++){float a=float(k)*.7854+.39;vec2 q=u+vec2(cos(a),sin(a))*r/res;vec4 s=texture2D(B,q);float dd=abs(dep(q)-d);if(abs(s.a-c.a)>.002)e=1.;if(dd>.07+.02*d)e=1.;if(dot(s.rgb*2.-1.,c.rgb*2.-1.)<.45)e=max(e,.9);if(dd>.45)big=1.;}return vec2(e,big);}`;
const FS={ink:common+`void main(){vec2 p=uv_*res/sc;float bo=floor(t*8.);vec2 wob=(vec2(vn(p*.018+bo*3.1),vn(p*.018+40.+bo*1.7))-.5)*3.2*sc/res;vec2 u=uv_+wob;
 vec3 c=texture2D(A,uv_+wob*.6).rgb;float L=texture2D(C,uv_+wob).r;float w=1.5+1.3*vn(p*.03+9.);vec2 e=edge(u,w*sc);float o=edge(u,3.8*sc).y;
 float sh=1.-smoothstep(.22,.5,L);float mid=1.-smoothstep(.45,.82,L);
 c*=mix(vec3(1.),vec3(.80,.74,.78),sh);c*=mix(vec3(1.),vec3(.95,.92,.92),mid);
 float hx=(p.x+p.y*1.05)/9.5+vn(p*.02)*.5;float ln=abs(fract(hx)-.5)*2.;float th=sh*.40+mid*.10+(vn(p*.09)-.5)*.10;float ha=smoothstep(1.-th,1.-th+.16,ln)*step(.05,mid);
 float hy=(p.x-p.y*1.0)/9.5;float ln2=abs(fract(hy)-.5)*2.;float deep=1.-smoothstep(.0,.10,L);ha=max(ha,smoothstep(.80,.93,ln2)*deep*.0);
 vec3 ink=vec3(.10,.065,.075);
 float ds=length((uv_-sp)*vec2(.5625,1.));float dk=spot*smoothstep(.17,.42,ds);c=mix(c,vec3(dot(c,vec3(.3,.6,.1)))*vec3(.36,.34,.44),dk*.93);c=mix(c,c*vec3(1.05,.78,.62),warm*.7);
 float hd=smoothstep(1.-dk*.55,1.-dk*.55+.2,ln)*step(.04,dk);
 c=mix(c,ink,max(ha,hd*.7)*.86);c=mix(c,ink,clamp(max(e.x,o),0.,1.)*.96);
 c*=.955+.07*vn(p*.55)+.03*vn(p*1.7)-.02;gl_FragColor=vec4(c,1.);}`,
noir:common+`void main(){vec2 p=uv_*res/sc;float bo=floor(t*8.);vec2 wob=(vec2(vn(p*.02+bo*3.1),vn(p*.02+40.+bo*1.7))-.5)*2.2*sc/res;vec2 u=uv_+wob;
 vec3 c=texture2D(A,u).rgb;float L=texture2D(C,u).r;float red=step(.3,c.r-c.g);float lum=c.g;float ds=length((uv_-sp)*vec2(.5625,1.));float dk=mix(.25,1.,spot)*smoothstep(.2,.52,ds);
 float v=(.12+.95*L)*pow(lum,.75)*(1.-dk*.9);v+=(vn(p*.05)-.5)*.05;
 vec2 g=mat2(.7071,-.7071,.7071,.7071)*p/11.;float dt=length(fract(g)-.5);float r=clamp((v-.12)/.42,0.,1.)*.74;float half_=1.-smoothstep(r-.07,r+.07,dt);float b=v>.56?1.:(v<.13?0.:half_);
 vec2 e=edge(u,2.*sc);float eo=edge(u,3.4*sc).y;vec3 pa=vec3(.965,.95,.92),bk=vec3(.045,.04,.05);vec3 q=mix(bk,pa,b);
 float dark=1.-step(.30,v);q=mix(q,mix(bk,vec3(.62,.60,.58)*(1.-dk*.7),dark),max(e.x,eo*(1.-dark)));
 if(red>.5){vec3 rd=vec3(.90,.07,.11);q=mix(rd*.42,rd,smoothstep(.14,.2,L));q=mix(q,bk,e.x*.95);}
 q*=.94+.1*vn(p*.8+bo*17.);q+=(h1(p+bo)-.5)*.05;gl_FragColor=vec4(q,1.);}`,
clay:common+`vec3 tone(vec3 x){x*=.92;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 uniform float foc;void main(){vec2 p=uv_*res/sc;float d=dep(uv_);float ao=0.;vec3 n=texture2D(B,uv_).rgb*2.-1.;float rot=h1(p)*6.28;for(int i=0;i<16;i++){float a=float(i)*2.4+rot,r=(float(i)+.7)/16.;vec2 q=uv_+vec2(cos(a),sin(a))*r*130.*sc/d/res;float x=d-dep(q);ao+=smoothstep(.004,.05,x)*(1.-smoothstep(.12,.35,x));}ao=1.-ao/16.*.85;
 float coc=clamp((abs(d-foc)-.45)*.55,0.,1.)*7.*sc;vec3 c=vec3(0.);float ws=0.;for(int i=0;i<20;i++){float a=float(i)*2.39996,r=sqrt((float(i)+.5)/20.);vec2 q=uv_+vec2(cos(a),sin(a))*r*(coc+.35)/res;float dq=dep(q);float w=dq<d-.25&&coc<1.?0.05:1.;c+=texture2D(A,q).rgb*w;ws+=w;}c/=ws;
 c*=mix(vec3(.55,.38,.42),vec3(1.),ao);float ds=length((uv_-sp)*vec2(.5625,1.));c*=mix(vec3(1.),vec3(.075,.08,.16),spot*smoothstep(.14,.46,ds));c*=mix(vec3(1.),vec3(1.12,.82,.6),warm);
 c=tone(c);c=pow(c,vec3(1./2.2));c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,1.12);float vg=length((uv_-.5)*vec2(.8,1.));c*=1.-.28*smoothstep(.35,.75,vg);c+=(h1(p+t)-.5)*.018;gl_FragColor=vec4(c,1.);}`};
const U={A:{value:A.texture},B:{value:B.texture},C:{value:C.texture},D:{value:B.depthTexture},res:{value:new THREE.Vector2(W,Ht)},t:{value:0},sc:{value:SC},spot:{value:0},warm:{value:0},sp:{value:new THREE.Vector2(.5,.6)},foc:{value:3}};
const PS=new THREE.Scene(),PC=new THREE.OrthographicCamera(-1,1,1,-1,0,1);PS.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:U,vertexShader:'varying vec2 uv_;void main(){uv_=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:FS[style],depthTest:false})));
/* ---------- timeline ---------- */
const CUT=[0,1.74,2.86,4.08,5.44,7.66,10];
const CAP=[[.1,'Somebody'],[.56,'ate your'],[.96,'*LAST SLICE.'],[1.78,'It was'],[2.12,'*THIS'],[2.42,'guy.'],[2.9,'So he gets'],[3.42,'the *GOAT!'],[4.12,'Minute one.'],[4.82,'It *TICKLES.'],[5.5,'Hour three.'],[6.42,'The goat is'],[6.92,'still *HUNGRY.'],[7.72,'And he didn\'t'],[8.2,'eat it'],[8.5,'*ALONE.'],[9.5,'']];
const E={smirk:{lid:.36,px:0,py:0,brow:.1,tilt:-.1,m:{w:.082,open:.04,curve:.03,skew:.022,teeth:.88}},laugh:{lid:.62,px:0,py:0,brow:1,tilt:.18,m:{w:.095,open:.125,curve:.035,teeth:.26,tongue:1}},scared:{wide:1,lid:0,px:0,py:0,brow:1.3,tilt:.38,m:{w:.075,open:.055,curve:-.03,teeth:.86}},worry:{lid:.22,px:0,py:0,brow:.7,tilt:.42,tired:1,m:{w:.055,open:.012,curve:-.018}}};
if(clay)for(const k in E){E[k].m.w*=1.45;E[k].m.open*=1.15}
const mix=(a,b,t)=>a+(b-a)*t;const show=(...n)=>{for(const k in w.sets)w.sets[k].visible=n.includes(k)};
function shake(t,a){return[Math.sin(t*61)*a,Math.cos(t*47)*a]}
function look(p,q,f=32){cam.fov=f;cam.position.set(...p);cam.lookAt(...q);cam.updateProjectionMatrix();U.foc.value=Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])}
function light(p,q){key.position.set(...p);key.target.position.set(...q);key.target.updateMatrixWorld();rim.position.set(-p[0],p[1]*.6,-3)}
function pose(T,t){ // T smooth (camera), t stepped (characters)
 const i=CUT.findIndex((c,k)=>T<CUT[k+1]),a=t-CUT[i],ca=T-CUT[i];const v=w.v,g=w.gt;v.g.visible=i>0;g.g.visible=i>1;U.spot.value=0;U.warm.value=0;U.sp.value.set(.5,.6);
 w.clear(v.arms);w.clear(w.feet);w.clear(g.tg);v.g.rotation.set(0,0,0);v.head.rotation.set(0,0,0);v.g.scale.setScalar(1);const [sl,sr]=w.shoulders();if(w.held){w.clear(w.held);w.held.removeFromParent();w.held=null}
 if(w.gheld){w.clear(w.gheld);w.gheld.removeFromParent();w.gheld=null}
 if(i===0){show('table');light([-2.2,3.6,1.6],[0,0,0]);w.lid.rotation.x=-.42+ss(1.05,1.3,a)*0;
  const r=ss(.12,.5,a),out=ss(.72,1.02,a);const y=.02+out*1.2;const off=V(1.5*out,y,out*.9);const lie=w.sl0;lie.position.set(off.x,.05+out*1.2,.02+off.z);lie.rotation.set(-Math.PI/2+out*.5,0,-.12+out*.5);
  w.clear(w.arm0);const hx=V(mix(.62,.1,r)+off.x,mix(.9,.13,r)+out*1.2,mix(1.15,.32,r)+off.z);
  const arm=w.arm(w.arm0,hx.clone().add(V(.42,.6,.95)),hx.clone().add(V(.24,.34,.44)),hx.clone().add(V(.05,.06,.11)),{curl:mix(.1,1.1,ss(.45,.7,a)),sx:1});
  const [sx,sy]=shake(ca,.012*ss(.7,.75,ca)*(1-ss(.8,1.1,ca)));const z=1-ca*.05;look([0+sx,2.05*z+sy,1.95*z],[0,.12,.06],33)}
 else if(i===1){show('kitchen');light([-2,4.2,3.4],[0,1.3,0]);v.g.position.set(0,.72,0);const e=structuredClone(E.smirk);const ch=Math.sin(a*22);e.sauce=1;e.m.open*=a<.42?(.7+.3*ch):1;e.brow=a>.42?.9:.1;e.tilt=a>.42?-.05:-.12;e.px=a<.3?.7:0;if(a>.62&&a<.72)e.lid=1;w.face(v.f,e);v.head.rotation.set(-.03,a<.3?.42:mix(.42,.04,ss(.3,.42,a)),.05*Math.sin(a*8));
  w.arm(v.arms,sl,V(-.42,.32,.08),V(-.3,.42,.3),{curl:.9,sx:-1,thumb:1});const h=w.arm(v.arms,sr,V(.5,.12,.26),V(.33,.36,.4),{curl:1,sx:1,thumb:-1});
  w.held=new THREE.Group();v.arms.add(w.held);w.held.position.set(.27,.70,.49);w.held.rotation.set(.05,-.2,Math.PI+.3+Math.sin(a*8)*.04);w.held.scale.setScalar(.95);w.slice(w.held,true);
  U.spot.value=.55;U.sp.value.set(.5,.62);const z=back(ca/.35);look([.05,1.75,mix(3.7,2.95,z)-ca*.14],[.05,1.62,0],32)}
 else{show('yard');const dark=i===5;light([-2.4,4.6,3.6],[0,.9,-.3]);v.g.position.set(0,.6,-.72);const hum=Math.sin(t*(i===3?26:7));
  let e,wig=t*4;
  if(i===2){e=structuredClone(a<.62?E.smirk:E.scared);if(a<.62){e.px=0}else{e.px=.7;e.py=-.5;v.head.rotation.y=.28}}
  else if(i===3){e=structuredClone(E.laugh);e.m.open*=.85+.15*hum;v.head.rotation.set(-.12+.05*hum,.06*Math.sin(t*9),.13*Math.sin(t*11));v.g.position.y+=.012*hum;wig=t*30;if(ca<.62){e=structuredClone(E.smirk);e.brow=.6}}
  else if(i===4){e=structuredClone(E.scared);e.tired=1;e.sweat=t*.9+.01;e.px=Math.sin(t*3)*.5;e.py=-.5;e.m.open*=1+.1*Math.sin(t*40);v.head.rotation.set(.1,.04*Math.sin(t*37),.02*Math.sin(t*41));wig=t*16;U.warm.value=.75}
  else{e=structuredClone(E.worry);e.sweat=t*.6+.01;const s=ss(.65,.85,a);e.px=mix(-.15,1.0,s);v.head.rotation.set(.04,mix(0,.34,ss(.95,1.15,a)),0);if(a>1.0)e={...structuredClone(E.scared),px:1,sweat:e.sweat,tired:1};if(a>.3&&a<.4)e.lid=1;v.g.position.x=-.25}
  w.face(v.f,e);const hy=.505;if(!dark){w.arm(v.arms,sl,V(-.5,.42,.2),V(-.44,.56,.58),{curl:1.2,sx:-1});w.arm(v.arms,sr,V(.5,.42,.2),V(.44,.56,.58),{curl:1.2,sx:1,thumb:-1})}else{w.arm(v.arms,sl,V(-.42,.3,.12),V(-.42,.0,.25),{sx:-1});w.arm(v.arms,sr,V(.42,.3,.12),V(.4,.0,.25),{sx:1})}
  for(const s of[-1,1]){const f=w.foot(w.feet,s,s>0?wig:wig*.7);f.position.set(s*.24,.68,.2);f.scale.setScalar(1.25);f.rotation.z=-s*.1+(i>=3&&!dark?Math.sin(t*(i===3?31:19)+s)*.07:0);f.rotation.x=-.12}
  const lk=Math.sin(t*(i===3?13:9));
  if(!dark){const en=i===2?back((a-.45)/.32):1;g.g.scale.setScalar(1.08);g.g.position.set(mix(2.4,i===2?.56:.53,en),.70+(i===2?Math.abs(Math.sin(Math.max(0,1-en)*6))*.1:0),.46);g.g.rotation.set(0,-.82,0);
   if(i===2){g.h.rotation.set(.05+.04*Math.sin(t*6),.55*ss(.75,.9,a),0);g.jaw.rotation.x=.1*Math.abs(Math.sin(t*14))}
   else{g.h.rotation.set(.42-.16*lk,-.1,0);g.jaw.rotation.x=.16;w.tube('tongue',g.tg,[V(0,-.055,.2),V(0,-.06+.02*lk,.3),V(0,-.03+.07*lk,.36),V(0,.02+.1*lk,.375)],q=>.034-.012*q,134)}}
  else{const up=back((a-.78)/.3);g.g.visible=a>.76;g.g.scale.setScalar(1.25);g.g.position.set(.37,mix(.4,1.22,up),-.45);g.g.rotation.set(0,-.28,0);const c=Math.sin(t*15);g.h.rotation.set(.12,-.12,.05*Math.sin(t*5));g.jaw.rotation.x=.12+.1*c;w.gheld=new THREE.Group();g.h.add(w.gheld);w.gheld.position.set(.01,-.2,.27);w.gheld.rotation.set(-.15,.1,.25+.08*c);w.gheld.scale.setScalar(.7);w.slice(w.gheld,true);U.spot.value=1;U.sp.value.set(mix(.42,.52,ss(.75,1,ca)),.62)}
  if(i===2){const z=ss(0,1.2,ca);const[sx,sy]=shake(ca,.02*ss(.6,.65,ca)*(1-ss(.65,.95,ca)));look([-.15+sx,1.5+sy,4.9-z*.3],[.12,1.1,0],33)}
  if(i===3){const z=back(ca/.3)*.5+ca*.12;look([.05,1.25,4.85-z*.7],[.11,1.19,-.1],30)}
  if(i===4){look([.12-ca*.03,1.12,4.05-ca*.22],[.12,1.25,-.2],30);}
  if(i===5){const z=ss(.7,.95,ca);look([mix(-.25,.05,z),1.72,mix(1.75,2.5,z)-ca*.05],[mix(-.25,.05,z),1.58,-.7],30)}}
 return i}
/* ---------- 2D overlay ---------- */
function rr(x,y,w,h,r){X.beginPath();X.roundRect(x,y,w,h,r)}
function clock(x,y,r,fr,red){X.save();X.translate(x,y);const nb=style==='noir',cl2=clay;const ink=nb?'#0b0a0c':cl2?'#3a2b3f':'#1a1113';if(cl2){X.shadowColor='rgba(0,0,0,.35)';X.shadowBlur=18;X.shadowOffsetY=8}
 for(const s of[-1,1]){X.save();X.rotate(s*.62);X.fillStyle=cl2?'#ff7a59':ink;X.beginPath();X.ellipse(0,-r*1.13,r*.34,r*.24,0,0,7);X.fill();X.restore()}
 X.fillStyle=cl2?'#ff7a59':ink;X.beginPath();X.arc(0,0,r*1.1,0,7);X.fill();X.shadowColor='transparent';X.fillStyle='#fff8e6';X.beginPath();X.arc(0,0,r*.92,0,7);X.fill();if(nb){X.strokeStyle='#f6f2ea';X.lineWidth=5;X.beginPath();X.arc(0,0,r*1.15,0,7);X.stroke()}
 X.fillStyle=nb?'#e6121c':cl2?'#ffb199':'#e8483f';X.beginPath();X.moveTo(0,0);X.arc(0,0,r*.9,-Math.PI/2,-Math.PI/2+fr*Math.PI*2);X.fill();X.strokeStyle=ink;X.lineCap='round';for(let i=0;i<12;i++){X.save();X.rotate(i*Math.PI/6);X.lineWidth=i%3?3:6;X.beginPath();X.moveTo(0,-r*.84);X.lineTo(0,-r*(i%3?.74:.66));X.stroke();X.restore()}
 X.lineWidth=8;X.save();X.rotate(fr*Math.PI*2);X.beginPath();X.moveTo(0,8);X.lineTo(0,-r*.5);X.stroke();X.restore();X.lineWidth=5;X.save();X.rotate(fr*Math.PI*24);X.beginPath();X.moveTo(0,12);X.lineTo(0,-r*.72);X.stroke();X.restore();X.beginPath();X.arc(0,0,8,0,7);X.fillStyle=ink;X.fill();X.restore()}
function plate(cx,y,s,hot){const f=style==='noir'?'46px Anton':clay?'42px Fred':'46px Gel';X.font=f;X.textAlign='center';X.textBaseline='middle';const wd=X.measureText(s).width+44;
 if(clay){X.save();X.shadowColor='rgba(0,0,0,.3)';X.shadowBlur=14;X.shadowOffsetY=6;X.fillStyle=hot?'#ff5a4d':'#fff8ec';rr(cx-wd/2,y-34,wd,68,34);X.fill();X.restore();X.fillStyle=hot?'#fff':'#4a3550'}else{X.fillStyle=hot?(style==='noir'?'#e6121c':'#d8352c'):'#141012';X.save();X.translate(cx,y);X.rotate(-.012);rr(-wd/2,-34,wd,68,style==='noir'?0:7);X.fill();X.restore();X.fillStyle='#fff6e2'}X.fillText(s,cx,y+3)}
function hud(i,T){if(i!==3&&i!==4)return;const a=T-CUT[i],pop=i===3?back(a/.28):1;X.save();X.translate(540,0);X.scale(1,1);X.translate(-540,(1-pop)*-420);
 const n=i===3?1+Math.floor(a*4.1):Math.floor(mix(2100,9412,ss(0,.7,a)));const fr=i===3?.02+a*.012:mix(.06,.25,back(a/.6));clock(165,330,84,fr);plate(165,478,i===3?'MINUTE 1':'HOUR 3',i===4);
 const cx=895,cy=346;X.save();X.translate(cx,cy);const p=1+.12*Math.max(0,Math.sin(T*(i===3?13:9)));X.scale(p,p);tongue();X.restore();plate(895,478,'LICKS '+n.toLocaleString('en-US'),i===4);X.restore()}
function tongue(){const nb=style==='noir',ink=nb?'#0b0a0c':clay?'#3a2b3f':'#1a1113';X.lineWidth=clay?0.01:7;X.strokeStyle=ink;if(clay){X.shadowColor='rgba(0,0,0,.3)';X.shadowBlur=16;X.shadowOffsetY=7}
 if(nb){X.fillStyle='#f6f2ea';X.beginPath();X.roundRect(-92,-74,184,60,30);X.fill()}
 X.fillStyle=nb?'#e6121c':clay?'#ff8d97':'#ea6f78';X.beginPath();X.moveTo(-46,-40);X.lineTo(-46,30);X.bezierCurveTo(-46,98,46,98,46,30);X.lineTo(46,-40);X.closePath();X.fill();X.stroke();X.shadowColor='transparent';X.lineWidth=5;X.strokeStyle=clay?'#d9626f':ink;X.beginPath();X.moveTo(0,-30);X.lineTo(0,36);X.stroke();
 X.lineWidth=7;X.strokeStyle=ink;X.fillStyle=nb?'#0b0a0c':clay?'#8f3b43':'#6b1d22';X.beginPath();X.moveTo(-88,-44);X.quadraticCurveTo(-44,-84,0,-60);X.quadraticCurveTo(44,-84,88,-44);X.quadraticCurveTo(0,-14,-88,-44);X.fill();if(!clay)X.stroke();X.fillStyle='#fff8ec';X.beginPath();X.roundRect(-40,-50,38,20,5);X.roundRect(2,-50,38,20,5);X.fill()}
function cap(T){let c=null;for(const q of CAP)if(T>=q[0])c=q;if(!c||!c[1]||c[0]<CUT.filter(q=>q<=T+1e-6).pop())return;const a=T-c[0];const parts=c[1].startsWith('*')?[[c[1].slice(1),1]]:c[1].split('*').map((s,i)=>[s,i]);
 const F={ink:'900 96px Aleg',clay:'92px Fred',noir:'112px Anton'}[style];X.save();X.font=F;X.textBaseline='middle';X.textAlign='left';let W0=parts.reduce((s,p)=>s+X.measureText(p[0]).width,0);const s=mix(.82,1,back(a/.13));X.translate(540,1420);X.scale(s,s);let x=-W0/2;X.lineJoin='round';
 for(const pass of[0,1]){let xx=x;for(const[s2,hot]of parts){const wd=X.measureText(s2).width;if(!pass){if(style==='noir'){X.strokeStyle='#070608';X.lineWidth=26}else if(clay){X.shadowColor='rgba(40,20,50,.45)';X.shadowBlur=14;X.shadowOffsetY=8;X.strokeStyle='#4a2f55';X.lineWidth=24}else{X.strokeStyle='#1a1113';X.lineWidth=24}X.strokeText(s2,xx,0)}else{X.shadowColor='transparent';X.fillStyle=hot?{ink:'#ff6a55',clay:'#ffd84d',noir:'#ff1f2d'}[style]:'#fffaf0';X.fillText(s2,xx,0)}xx+=wd}}X.restore()}
window.ready=(async()=>{await Promise.all(['900 90px Aleg','90px Fred','90px Anton','46px Gel'].map(f=>document.fonts.load(f)));return 1})();
window.frame=(T,q=.95)=>{const fps=clay?12:15,ct=clay?Math.floor(T*12+1e-4)/12:T;let t=Math.floor(T*fps+1e-4)/fps;const c0=CUT.filter(c=>c<=T+1e-6).pop();t=Math.max(t,c0);const cc=Math.max(ct,c0);const K=style+cc.toFixed(4)+'|'+t.toFixed(4);const i=CUT.findIndex((c,k)=>T<CUT[k+1]);if(K!==window.lastK){window.lastK=K;const P=[performance.now()];const mark=()=>{const b=new Uint8Array(4);R.getContext().readPixels(0,0,1,1,6408,5121,b);P.push(performance.now())};const pf=window.prof;pose(cc,t);if(pf)P.push(performance.now());U.t.value=t;seed.value=Math.floor(t*6)*.37;
 S.updateMatrixWorld();if(clay){S.background=null;setMat('pbr');R.setRenderTarget(A);R.setClearColor('#a9dcf0',1);R.clear();R.render(S,cam);R.shadowMap.enabled=true;}else{setMat('flat');key.castShadow=false;R.setRenderTarget(A);R.clear();R.render(S,cam);key.castShadow=true;setMat('light');R.setRenderTarget(C);R.clear();R.render(S,cam)}
 setMat('id');key.castShadow=false;R.setRenderTarget(B);R.setClearColor(0,0);R.clear();R.render(S,cam);key.castShadow=true;if(pf)mark();R.setRenderTarget(null);R.render(PS,PC);if(pf){mark();console.error('prof pose/scene/post',P.slice(1).map((p,k)=>Math.round(p-P[k])).join(' '))}}
 X.imageSmoothingQuality='high';X.drawImage(R.domElement,0,0,1080,1920);hud(i,T);cap(T);return o.toDataURL('image/jpeg',q)};
