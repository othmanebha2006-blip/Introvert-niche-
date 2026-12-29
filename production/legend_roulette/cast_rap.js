// cast_rap.js : toy caricatures for the "day with a rapper" episode + the story's other people.
// Hair and beards are shells grown from the real head mesh, so they follow the rig when its proportions change.
import * as T from 'three';import {G,add,mat,makeChar,LOW} from './kit.js';
// thin sole line, as in the reference (gold for Drake)
export const mk=d=>{const b=d.build;return makeChar({sole:'#77737c',...d,build(q){for(const k of['L','R']){const m=q.L['f'+k].children[1];if(m){m.scale.y=.4;m.position.y=-.1035}}b(q)}})};
export const gold='#e6a836',M={metal:1},GM={rough:.35,clear:.3},K='#1a1214',DK='#454b63',HAIR='#1e151a';
export const HR={rough:.85,clear:0};
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
// ---- head surface: radius along (azimuth a from +z towards +x, elevation e)
const RT={};
function surf(H){if(H.userData.surf)return H.userData.surf;const m=H.children.find(c=>c.isMesh),g=m.geometry,p=g.attributes.position;let k=p.count+'';for(let i=0;i<p.count;i+=97)k+='|'+p.getX(i).toFixed(3)+p.getY(i).toFixed(3)+p.getZ(i).toFixed(3);
 k+=m.position.toArray()+m.scale.toArray();if(!RT[k]){const NA=LOW?16:36,NE=LOW?12:26,t=new Float32Array((NA+1)*(NE+1)),q=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));q.position.copy(m.position);q.scale.copy(m.scale);q.rotation.copy(m.rotation);q.updateMatrixWorld();const r=new T.Raycaster(),o=new T.Vector3();
  for(let j=0;j<=NE;j++)for(let i=0;i<=NA;i++){const e=(j/NE-.5)*Math.PI*.998,a=i/NA*Math.PI+1e-3;const d=new T.Vector3(Math.sin(a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e));r.set(o,d);const h=r.intersectObject(q);t[j*(NA+1)+i]=h.length?h[h.length-1].distance:.55}
  RT[k]=(a,e)=>{a=Math.abs(a);while(a>Math.PI)a=Math.abs(a-2*Math.PI);const x=a/Math.PI*NA,y=Math.min(NE,Math.max(0,(e/Math.PI/.998+.5)*NE)),i=Math.min(NA-1,x|0),j=Math.min(NE-1,y|0),u=x-i,v=y-j,w=(J,I)=>t[J*(NA+1)+I];return mx(mx(w(j,i),w(j,i+1),u),mx(w(j+1,i),w(j+1,i+1),u),v)}}
 return H.userData.surf=RT[k]}
const elev=(R,a,y)=>{let lo=-1.57,hi=1.57;for(let i=0;i<22;i++){const m=(lo+hi)/2;R(a,m)*Math.sin(m)<y?lo=m:hi=m}return(lo+hi)/2};
export const onHead=(H,a,y,o=0)=>{const R=surf(H),e=elev(R,a,y),r=R(a,e)+o;return[Math.sin(a)*Math.cos(e)*r,Math.sin(e)*r,Math.cos(a)*Math.cos(e)*r]};
// boxy super-ellipsoid radius: outer silhouette of hair and beards
export const outer=(X,Y,Z,n=2.6)=>(a,e)=>{const c=Math.cos(e);return(Math.abs(Math.sin(a)*c/X)**n+Math.abs(Math.sin(e)/Y)**n+Math.abs(Math.cos(a)*c/Z)**n)**(-1/n)};
export const headZ=(H,x,y)=>{let lo=0,hi=1.57;const X=Math.abs(x);for(let i=0;i<20;i++){const m=(lo+hi)/2;onHead(H,m,y)[0]<X?lo=m:hi=m}return onHead(H,lo,y)[2]};
// raised oval that follows the face (muzzle under the moustache)
const patch=(H,c,cx,cy,rx,ry,h,o={})=>{const A=LOW?14:48,B=LOW?4:12,g=new T.PlaneGeometry(1,1,A,B),p=g.attributes.position;let n=0;for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const r=Math.sin(j/B*1.5708),a=i/A*6.28319,x=cx+Math.cos(a)*rx*r,y=cy+Math.sin(a)*ry*r;p.setXYZ(n++,x,y,headZ(H,x,y)-.03+(h+.03)*Math.pow(Math.max(0,1-r**4),.5))}g.computeVertexNormals();return add(H,g,c,0,0,0,o)};
// shell between height lo(a) and hi(a) (null = to the pole) with rounded edges, th(a,y,e) thick
export function shell(H,c,{lo,hi,th,ed=.07,o=HR,post,res=1}){const R=surf(H),A=LOW?22:88*res,B=LOW?7:26*res,g=new T.PlaneGeometry(1,1,A,B),p=g.attributes.position;let n=0;for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const a=(i/A-.5)*Math.PI*2,e0=lo?elev(R,a,lo(a)):-1.57,e1=hi?elev(R,a,hi(a)):1.57;let v=j/B;v=lo&&hi?.5-.5*Math.cos(v*Math.PI):lo?1-(1-v)**1.7:v**1.7;v=lo&&!hi?1-(1-v)**1:v; // rows bunch up at the free edges
   const w=lo&&!hi?1-(1-j/B)**.6:0;const vv=lo&&!hi?(j/B)**1.7:!lo?1-(1-j/B)**1.7:v,e=mx(e0,e1,vv),r=R(a,e);const d=Math.min(lo?(e-e0)*r:9,hi?(e1-e)*r:9),k=d>=ed?1:Math.sqrt(Math.max(0,1-(1-d/ed)**2));const t=mx(-.03,th(a,r*Math.sin(e),e),k);let P=[Math.sin(a)*Math.cos(e)*(r+t),Math.sin(e)*(r+t),Math.cos(a)*Math.cos(e)*(r+t)];if(post)P=post(P,a);p.setXYZ(n++,...P)}
 const ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}g.computeVertexNormals();const q=g.attributes.normal;for(let j=0;j<=B;j++){const a=j*(A+1),b=a+A,w=new T.Vector3(q.getX(a)+q.getX(b),q.getY(a)+q.getY(b),q.getZ(a)+q.getZ(b)).normalize();q.setXYZ(a,w.x,w.y,w.z);q.setXYZ(b,w.x,w.y,w.z)}
 return add(H,g,c,0,0,0,o)}
const ball=(H,c,p,r,s=[1,1,1])=>add(H,G.ball(r*s[0],r*s[1],r*s[2]),c,...p,HR);
// ---- older helpers (cast_reel.js uses them)
export const cap=(H,c,y=.22,z=-.14,s=1)=>shell(H,c,{lo:a=>mx(.33,-.06,sm(.75,1.25,Math.abs(a)))+(y-.22)*.5,th:()=>.075*s,ed:.1});
export const curls=(H,c,r=.17)=>{for(let i=0;i<8;i++){const a=-1.25+i*.357;ball(H,c,onHead(H,a,.38,.05),r)}for(let i=0;i<5;i++){const a=i/5*6.28;add(H,G.ball(r*1.2,r,r*1.2),c,Math.cos(a)*.25,.56,Math.sin(a)*.24-.04,HR)}};
const spike=(up,a,b,r,m,o=m==gold?GM:M)=>{const A=new T.Vector3(...a),B=new T.Vector3(...b),L=A.distanceTo(B),g=new T.LatheGeometry([[0,-.5],[.7,-.47],[1,-.38],[.95,0],[.6,.35],[.3,.48],[0,.5]].map(([x,y])=>new T.Vector2(x*r,y*L)),LOW?5:14),q=add(up,g,m,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,o);q.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),A.sub(B).normalize());return q};
export const chain=(up,m=gold,pend=1)=>{const z=.268;for(const s of[-1,1])spike(up,[s*.18,.75,z-.005],[s*.03,.485,z+.012],.03,m);if(pend){add(up,G.ring(.055,.019),m,0,.43,z+.015,m==gold?GM:M);add(up,G.cyl(.05,.05,.02),'#14111a',0,.43,z+.002,{r:[Math.PI/2,0,0]})}for(const s of[-1,1])add(up,G.ball(.02,.032,.02),m,s*.2,.8,z-.004,{...(m==gold?GM:M),r:[0,0,s*-.5]})};
export const shades=(H,c='#0c0b12',fr=K,w=.17,top)=>{const z=onHead(H,0,.05)[2];for(const s of[-1,1]){const g=new T.Group();H.add(g);g.position.set(s*(w+.035),.04,z+.055);g.rotation.y=s*.2;add(g,G.box(w*2,.25,.09,.07),fr,0,0,0,{rough:.4});add(g,G.box(w*2-.05,.2,.05,.05),c,0,0,.035,{rough:.1,clear:1});add(g,G.box(.1,.012,.01,.004),'#c9cbd6',-.04,.01,.062,{flat:1,r:[0,0,.8],cast:false});if(top)add(g,G.box(w*1.4,.028,.03,.012),top,0,.12,.045,GM);const q=onHead(H,s*1.5,.06,.03);bar(H,[s*(w*2+.03),.06,z],[q[0],q[1],q[2]],.022,fr,{rough:.4})}add(H,G.box(.09,.035,.05,.015),top||fr,0,.06,z+.09,top?GM:{})};
function bar(p,a,b,r,c,o=c==gold?GM:M){const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),m=add(p,G.cap(r,Math.max(.001,d.length()-r)),c,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,o);m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return m}
// full beard hugging the jaw all the way round, sideburn bars, muzzle, moustache
const OB=outer(.5,.625,.535,2.8);
export const beard=(H,c,skin,o={})=>{const f=o.top??-.2,R=surf(H);shell(H,c,{hi:a=>{const q=Math.abs(a);return f-.24*sm(1.4,2.8,q)},th:(a,y,e)=>Math.max(.035,OB(a,e)-R(a,e)),ed:.06});
 for(const s of[-1,1]){const p=onHead(H,s*1.27,.03,.005),q=onHead(H,s*1.22,-.29,-.005);bar(H,p,q,.07,c,HR)}
 if(o.small){patch(H,skin,0,-.29,.235,.14,.115);add(H,G.cap(.026,.1),c,0,-.185,headZ(H,0,-.185)+.115,{...HR,r:[0,0,Math.PI/2]});return}
 if(o.lip)patch(H,skin,0,-.285,.2,.105,.115);const Z=(x,y,k)=>headZ(H,x,y)+k;
 add(H,G.tube([[-.235,-.225,Z(.235,-.225,.1)],[-.12,-.175,Z(.12,-.175,.115)],[0,-.182,Z(0,-.182,.12)],[.12,-.175,Z(.12,-.175,.115)],[.235,-.225,Z(.235,-.225,.1)]],.034),c,0,0,0,HR);for(const s of[-1,1])add(H,G.ball(.035,.035,.035),c,s*.235,-.225,Z(.235,-.225,.1),HR)};
export const locs=(H,c,n=9,len=.6,r=.075)=>{for(let i=0;i<n;i++){const a=1.35+i/(n-1)*3.58;for(let k=0;k<4;k++)add(H,G.ball(r,len/7,r),c,Math.sin(a)*(.59+.02*k),.18-k*len/4.2,Math.cos(a)*.52-.03,HR)}};
export const studs=(H,c='#eef0f6',r=.042,o={rough:.2,clear:1})=>{for(const s of[-1,1])add(H,G.ball(r,r,r),c,s*.565,-.125,.03,o)};
export const hood=(up,c)=>{const g=add(up,G.ring(.27,.1),c,0,.86,-.1,{r:[Math.PI/2-.12,0,0],s:[1.08,.9,1]});return g};
// ---- curly top shared by YOU, GIRL, WR2, fans
const CURL=[[-1.22,.30,.11],[-.87,.385,.135],[-.32,.42,.195],[.2,.455,.15],[.62,.4,.175],[1.03,.34,.125],[-1.02,.27,.1],[-.63,.49,.115],[.42,.51,.1]];
const MORE=[[-.06,.53,.135],[-.62,.35,.15],[.86,.45,.12],[.36,.36,.13]];
const jit=(k,i,n)=>k?Math.sin(k*12.9+i*78.2+n*37.7):0; // same style, different head
const OC=outer(.61,.72,.6,2.4);
export const curlyTop=(H,c,o={})=>{const R=surf(H),h=o.line??.33;shell(H,c,{lo:a=>{const q=Math.abs(a);const L=o.low??-.1;return q<.95?h:L+(h-L)*Math.max(0,1-(q-.95)/.34)**2.4},th:(a,y,e)=>Math.max(.06,(OC(a,e)-R(a,e))*mx(.72,1,sm(-.1,.45,y)))*(1-.45*sm(1.0,.3,Math.abs(a))*sm(.62,.4,y)),ed:.1});(o.tight?[...CURL.map(([a,y,r])=>[a,y,r*.86]),...MORE]:CURL).forEach(([a,y,r],i)=>{const k=o.seed||0;ball(H,c,onHead(H,(k%2?-a:a)+.07*jit(k,i,1),y+.02*jit(k,i,2),.085),r*(1+.13*jit(k,i,3)),[1,.95+.06*Math.sin(i*2.3),1])});
 if(o.top)add(H,G.ball(.062,.08,.062),c,...[.3,.71,.1],{...HR,r:[0,0,-.4]})};
const V2=(up,y,w,h,r,c=gold)=>{const z=.27;for(const s of[-1,1])bar(up,[s*w,y,z],[0,y-h,z+.012],r,c)};
// ---- people
const fill=(H,skin,k=.09)=>{const m=H.children.find(c=>c.isMesh);if(m.material.emissive)m.material.emissive.set(skin).multiplyScalar(k)};
// pose option hood:false = plain top (no hood collar, no drawstrings), as at 8-10.2 s
export const YOU=()=>{const HD=[],ch=mk({skin:'#b07452',nose:'#b05646',hair:HAIR,browR:.036,top:'#1650b6',legs:DK,shoes:'#ffffff',build({H,up}){curlyTop(H,HAIR,{top:1,tight:1});fill(H,'#b07452');HD.push(hood(up,'#1650b6'));for(const s of[-1,1])HD.push(spike(up,[s*.115,.57,.262],[s*.117,.47,.266],.017,'#f2f3f8',{}))}}),pose=ch.pose;ch.pose=(p={})=>{for(const m of HD)m.visible=p.hood!==false;pose.call(ch,p);return ch};return ch};
export const heart=(H,c='#e08a5a')=>{const x0=.195,y0=.455,P=[[0,-.1],[-.104,.002],[-.06,.064],[0,.024],[.06,.064],[.104,.002],[0,-.1]],R=surf(H),at=(x,y)=>{x+=x0;y+=y0;let a=.4,e=.7,r=.6;for(let i=0;i<14;i++){r=Math.max(R(a,e)+.04,OF(a,e))+lobe(a,e)+.004;e=Math.asin(Math.min(.98,y/r));a=Math.asin(Math.min(.98,x/(r*Math.cos(e))))}return[Math.sin(a)*Math.cos(e)*r,Math.sin(e)*r,Math.cos(a)*Math.cos(e)*r]};const L=[];for(let i=0;i<6;i++)for(let k=0;k<6;k++)L.push(at(mx(P[i][0],P[i+1][0],k/6),mx(P[i][1],P[i+1][1],k/6)));add(H,new T.TubeGeometry(new T.CatmullRomCurve3(L.map(p=>new T.Vector3(...p)),true),LOW?24:144,.015,LOW?4:8,true),c,0,0,0,{flat:1})};
// flat-topped fade: a skin-coloured block makes the sides of the skull straight, the hair block sits on it
const OD=outer(.51,.635,.54,2.8),OE=outer(.505,.635,.57,2.7),OF=(a,e)=>mx(OD(a,e),OE(a,e),sm(1.2,2.4,Math.abs(a))),OB2=outer(.55,.71,.55,3.1),OS=outer(.508,.57,.5,3),OSL=outer(.52,.62,.505,3);
export const block=(H,skin,wide)=>{const R=surf(H),y0=a=>mx(.26,-.12,sm(.75,1.3,Math.abs(a)));const O=wide?OSL:OS;shell(H,skin,{lo:()=>-.475,th:(a,y,e)=>(wide?.012:.004)+Math.max(0,O(a,e)-R(a,e)-.004)*sm(0,.36,y-y0(a)-(wide?0:.05)),ed:.02,o:{}})};
// hair block with two soft swells over each ear: all one surface, no separate balls
// lobes swept back from the parting: [azimuth, elevation, half width, half height, bulge]; union of the lobes gives the creases
const SW=[[.88,.8,.46,.36,.055],[1.52,.56,.4,.36,.036],[2.2,.62,.55,.42,.04]];
const lobe=(a,e)=>{const q=Math.abs(a);let b=0;for(const[a0,e0,w,h,k]of SW)b=Math.max(b,k*Math.max(0,1-((q-a0)/w)**2-((e-e0)/h)**2)**.52);return b};
const hairline=a=>{const q=Math.abs(a);return .362-.045*sm(.1,.65,q)-.085*sm(.6,1.05,q)-.09*sm(1.02,1.3,q)+.01*sm(1.8,2.1,q)+.05*sm(2.1,3.1,q)};
export const fade=(H,c,skin,bk=0)=>{block(H,skin);const R=surf(H);shell(H,c,{lo:hairline,th:(a,y,e)=>Math.max(.04,OF(a,e)-R(a,e))+lobe(a,e)+(a<0?bk*Math.sqrt(Math.max(0,1-((a+2.0)/.95)**2-((e-.6)/.6)**2)):0),ed:.075,res:2})};
const TOPS={'#5a2f9c':'#3b1c73','#262230':'#1c2030'};
export const DRAKE=(top='#f6eeea',sl='#1a1a26',o={})=>{top=TOPS[top]||top;sl=TOPS[sl]||sl;let g1,g2,EYES=[];const night=top=='#1c2030',SK=o.skin||(night?'#c47d5b':'#c47d5a');const ch=mk({skin:SK,nose:o.hook?'#c86450':'#cc7c58',hair:HAIR,browR:.04,top,sleeve:sl,legs:o.hook?'#4b4c5a':DK,shoes:'#ffffff',...(top=='#1c2030'?{eye:'#040305'}:{}),sole:o.hook||top=='#1c2030'?'#e9e9f0':'#d2a040',mouthZ:.118,mouthY:-.275,build({H,up,L}){const day=top=='#f6eeea';fade(H,HAIR,SK,o.hook?.035:.012);beard(H,HAIR,SK);heart(H);
 if(o.hook)EYES=H.children.filter(e=>e.isGroup&&e.children.length>1&&Math.abs(e.position.x)>.1&&Math.abs(e.position.y)<.06);if(night)H.traverse(m=>{if(m.isMesh&&m.material.side==T.DoubleSide&&m.material.color?.getHexString()=='c47d5b')m.material.color.multiplyScalar(.74);if(m.isMesh&&m.material.color?.getHexString()=='040305'){m.material.clearcoat=.2;m.material.envMapIntensity=.1;m.material.roughness=.3;m.material.specularIntensity=.2}});studs(H,o.hook?gold:'#eef0f6',.042,o.hook?GM:undefined);if(!day)hood(up,top);
 if(o.hook){for(const k of['L','R']){L['l'+k][0].geometry=new T.CapsuleGeometry(.139,.2,6,24);L['l'+k][1].geometry=new T.CylinderGeometry(.1129,.1129,.34,24)} // widths assume hook.js legs(): x1.08 / x1.33
  V2(up,.79,.17,.13,.022);V2(up,.72,.16,.17,.022);tag(up,.32,1.2);for(const k of['L','R'])add(L['a'+k][1],G.cyl(.106,.111,.1),'#e9ae45',0,-.125,0,{rough:.4})}else{g1=new T.Group();g2=new T.Group();up.add(g1,g2);chain(g1);if(day)tag(g1,.24,1.05);for(const s of[-1,1])spike(g2,[0,.4,.285],[s*.2,.84,.262],.021,gold)}}});
 const pose=ch.pose;ch.pose=(p={})=>{if(g1){g2.visible=p.chain=='v';g1.visible=!g2.visible}pose.call(ch,p);for(const e of EYES)e.scale.multiplyScalar(.86);if(o.hook)for(const k of['L','R']){const[a,z]=ch.L['l'+k],x=ch.L['f'+k].position.x;a.position.set(x,.56,0);z.position.set(x,.3,0);a.quaternion.identity();z.quaternion.identity()}return ch};return ch};
function tag(up,y,s){add(up,G.box(.16*s,.19*s,.05,.02),'#14111a',0,y,.262,{rough:.35});for(const k of[-1,1])bar(up,[k*.055*s,y+.045*s,.293],[0,y-.005*s,.293],.013*s,gold)}
export const DRAKE_HOOK=()=>DRAKE('#f6eeea','#2a1c26',{hook:1,skin:'#b66c56'});
export const GIRL=(o={})=>mk({skin:'#9c5a42',nose:'#983c2e',hair:HAIR,top:'#e6adba',legs:'#e6adba',shoes:'#ffffff',liner:1,w:.74,browR:.032,...o,build({H,up}){const c=o.hair||HAIR;fill(H,o.skin||'#9c5a42');curlyTop(H,c,{seed:o.seed||1});for(const s of[-1,1]){add(H,G.ball(.2,.58,.2),c,s*.53,-.3,-.13,{...HR,r:[0,0,s*.05]});add(H,G.ball(.062,.062,.062),gold,s*.6,-.17,.05,GM)}add(H,G.ball(.46,.66,.2),c,0,-.28,-.36,HR);V2(up,.66,.065,.06,.014)}});
export const phones=(H,y=.0)=>{for(const s of[-1,1]){add(H,G.cyl(.2,.2,.13),'#171c2c',s*.66,y,-.02,{r:[0,0,Math.PI/2]});add(H,G.ball(.075,.165,.165),'#1f5fe0',s*.735,y,-.02)}add(H,G.tube([-1.45,-1,-.55,0,.55,1,1.45].map(a=>[Math.sin(a)*.66,.02+Math.cos(a)*.76,-.03-.05*Math.cos(a)]),.045),'#171c2c')};
const OPW=outer(.585,.65,.585,2.7),OPS=outer(.625,.72,.615,2.7);
export const snapback=(H,c='#141d29',big)=>{const OP=big?OPS:OPW;const g=new T.Group();H.add(g);g.rotation.set(-.04,0,.07);g.userData.surf=surf(H);const R=surf(H),o={rough:.8,clear:.02};shell(g,c,{lo:a=>.2,th:(a,y,e)=>Math.max(.08,OP(a,e)-R(a,e)),ed:.05,o});
 shell(g,c,{lo:()=>.2,hi:()=>.29,th:(a,y,e)=>OP(a,e)-R(a,e)+.012,ed:.03,o});
 const b=new T.Group();g.add(b);b.position.set(-.17,.255,.25);if(big)b.scale.set(.96,1,1);b.rotation.set(big?.05:.07,-.5,.03,'YXZ');add(b,G.ball(.49,.055,.5),c,0,0,.12,{...o,cast:false});add(b,G.ball(.475,.03,.48),'#17395f',0,-.03,.12,{...o,cast:false});
 const a=-.22,e=.72,r=OP(a,e);add(g,G.box(.12,.13,.05,.025),'#f4f1ea',Math.sin(a)*Math.cos(e)*r,Math.sin(e)*r,Math.cos(a)*Math.cos(e)*r,{r:[-.35,a,.1]})};
// people in shades: no eyes or brows behind the glass
const noEyes=H=>{for(const c of H.children)if(Math.abs(c.position.x)>.1&&c.position.y>-.06&&c.position.y<.06&&c.isGroup&&!c.userData.keep)for(const k of c.children)k.visible=false};
export const WR1=()=>mk({skin:'#7a4b3a',nose:'#744030',hair:HAIR,brow:'#7a4b3a',top:'#4c9b3a',legs:DK,shoes:'#ffffff',mouthZ:.118,mouthY:-.275,lip:false,build({H}){noEyes(H);snapback(H);shell(H,HAIR,{lo:a=>mx(.3,.02,sm(1.15,1.35,Math.abs(a))),th:()=>.04,ed:.05});beard(H,HAIR,'#7a4b3a',{small:1});const z=onHead(H,0,-.24)[2];for(const s of[-1,1])add(H,G.ball(.036,.045,.03),HAIR,s*.21,-.27,headZ(H,.21,-.27)+.09,HR);shades(H,'#0b0a12','#182238',.18,gold);studs(H,'#eef0f6',.05)}});
export const GING='#8a3a1a';
export const WR2=(o={})=>mk({skin:'#dba26e',nose:'#dd6a3a',hair:GING,browR:.034,top:'#ee2f2c',legs:DK,shoes:'#ffffff',...o,build({H}){curlyTop(H,o.hair||GING,{seed:4});phones(H)}});
// front-row fans: bun=1 curly bun girl, bun=2 long hair with lashes, earrings and necklace
export const FAN=(skin,hair,top,bun)=>top=='#e8b52e'&&bun?FAN('#d89672',HAIR,'#f5d456',2-1):bun&&top=='#6a35a8'?FAN('#945649',HAIR,'#3b1c73',2):bun==2?GIRL({skin,hair,top,legs:DK,nose:'#c4432c',seed:2}):mk({skin,nose:'#dd6138',hair,browR:.034,top,legs:DK,shoes:'#ffffff',build({H}){curlyTop(H,hair,{seed:3});if(bun){add(H,G.ball(.3,.25,.28),hair,-.06,.86,-.1,HR);add(H,G.ring(.21,.04),'#e0387c',-.05,.7,-.09,{r:[Math.PI/2,0,0]})}}});
// ---- songwriter crowd (38-43 s): simple versions, cheap enough to bake. kind 'cap' | 'short' | 'ginger'
export const SONGWRITER=(kind,skin,top)=>mk({skin,nose:skin,hair:kind=='ginger'?GING:HAIR,top,legs:DK,shoes:'#ffffff',build({H}){for(const c of H.children)if(c.isMesh&&Math.abs(c.position.x)>.15&&c.position.y>.18)c.visible=false; // no brows in the crowd
 if(kind=='cap'){noEyes(H);if(!LOW)for(const c of H.children)if(c.isMesh&&!c.position.lengthSq())c.material=mat(skin,{noRim:1});snapback(H,undefined,1);shades(H,'#0b0a12','#182238',.19)}
 else if(kind=='ginger'){shell(H,GING,{lo:()=>.24,th:()=>.07,ed:.07});for(const s of[-1,1])ball(H,GING,onHead(H,s*.95,.32,.05),.13);for(const s of[-1,1])add(H,G.ball(.09,.17,.17),'#171c2c',s*.62,-.02,-.02)}
 else{block(H,skin,1);const R=surf(H);shell(H,HAIR,{lo:()=>.3,th:(a,y,e)=>Math.max(.05,OB2(a,e)-R(a,e)),ed:.05})}}});
const sc='#7c4a33',s1='#dba26e',s2='#7a4b3a',s3='#a56c56',green='#4c9b3a',red='#ee2f2c',blue='#1650b6',purp='#3b1c73';
export const CREW=[['cap',sc,green],['ginger',s2,blue],['short',s1,red],['ginger',s1,purp],['cap',s1,green],['short',s2,green],['ginger',s1,blue],['short',s1,purp],['short',s3,red],['ginger',s3,blue]].map(a=>()=>SONGWRITER(...a));
