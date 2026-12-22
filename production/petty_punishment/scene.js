import * as THREE from './node_modules/three/build/three.module.js';
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const lerp=(a,b,t)=>a+(b-a)*t;
export const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
/* ---------- palettes / proportions ---------- */
export const KIT={
 ink:{H:.35,base:[.115,.165,.18,.19,.19],p:4,neck:.075,bodyW:1,eyeR:.043,puff:.004,noseL:1.25,
  c:{skin:'#f3c596',lip:'#7a2a26',suit:'#1f8f8a',stripe:'#fff3d6',hair:'#6b3a1e',band:'#e8483f',white:'#fffaf0',pupil:'#1b1512',mouth:'#5a1518',tongue:'#e8747c',tooth:'#fff6dc',
   wall:'#f0cf9a',wall2:'#dca868',table:'#b9683a',box:'#dcae74',boxin:'#f1d7a4',cheese:'#ffc93f',crust:'#c9782f',pep:'#d13a2c',grease:'#dfb36a',
   sky:'#9fd6d2',hill:'#8fb56a',ground:'#d9b983',wood:'#a8602f',wood2:'#bd7138',wood3:'#955327',barn:'#c4503f',barn2:'#b24435',iron:'#4c4650',goat:'#f4ead8',goat2:'#8f7a68',horn:'#8c7a5c',ear:'#e9a99a',hoof:'#3b3230',bell:'#f0b52e',salt:'#ffffff',hay:'#e6bd4f',plate:'#8d8f98'}},
 clay:{H:.31,base:[.24,.285,.285,.272,.262],p:3.1,neck:.1,bodyW:1.18,eyeR:.066,puff:.022,noseL:.95,
  c:{skin:'#eaa477',lip:'#8f3b33',suit:'#6a5acd',stripe:'#ffe9b8',hair:'#8a4a22',band:'#ff7a59',white:'#fff8ec',pupil:'#1a1414',mouth:'#5c1a20',tongue:'#f0808a',tooth:'#fffaf0',
   wall:'#8fcfc0',wall2:'#5fae9f',table:'#d98a55',box:'#e6bd85',boxin:'#f6dfb2',cheese:'#ffc53a',crust:'#d28238',pep:'#d8402f',grease:'#e3b670',
   sky:'#a9dcf0',hill:'#8ccf7a',ground:'#9ed07f',wood:'#c98a55',wood2:'#d69a63',wood3:'#bb7b48',barn:'#f2a65a',barn2:'#ec9a4c',iron:'#6d6a80',goat:'#fff4e6',goat2:'#d3b397',horn:'#c79f6b',ear:'#ffb3a6',hoof:'#5b4a48',bell:'#ffcc33',salt:'#ffffff',hay:'#ffd76a',plate:'#9aa'}},
 noir:{H:.35,base:[.15,.185,.165,.18,.17],p:4.5,neck:.085,bodyW:1.05,eyeR:.043,puff:.004,noseL:1.2,
  c:{skin:'#f2f2f2',lip:'#222222',suit:'#2a2a2a',stripe:'#ffffff',hair:'#0c0c0c',band:'#e01020',white:'#ffffff',pupil:'#000000',mouth:'#000000',tongue:'#e01020',tooth:'#ffffff',
   wall:'#8a8a8a',wall2:'#4a4a4a',table:'#3a3a3a',box:'#b5b5b5',boxin:'#f0f0f0',cheese:'#ffffff',crust:'#888888',pep:'#e01020',grease:'#c4c4c4',
   sky:'#1a1a1a',hill:'#333333',ground:'#9a9a9a',wood:'#5c5c5c',wood2:'#6c6c6c',wood3:'#505050',barn:'#6e6e6e',barn2:'#606060',iron:'#111111',goat:'#ffffff',goat2:'#777777',horn:'#444444',ear:'#bbbbbb',hoof:'#111111',bell:'#e01020',salt:'#ffffff',hay:'#a0a0a0',plate:'#999999'}}};
export class World{
 constructor(style){this.style=style;this.k=KIT[style];this.scene=new THREE.Scene();this.id=1;this.dyn=[];this.sets={};
  this.build()}
 mat(c){return this.k.c[c]}
 mesh(g,c,parent,id){const m=new THREE.Mesh(g);m.userData={c,id:id||(this.id=this.id%250+1)};m.castShadow=m.receiveShadow=true;(parent||this.scene).add(m);return m}
 ell(c,p,x,y,z,rx,ry,rz,id){const m=this.mesh(new THREE.SphereGeometry(1,40,28),c,p,id);m.position.set(x,y,z);m.scale.set(rx,ry,rz);return m}
 box(c,p,x,y,z,w,h,d,r=.02,id){ // rounded box
  const s=new THREE.Shape(),a=w/2-r,b=h/2-r;s.moveTo(-a,-b-r);s.lineTo(a,-b-r);s.absarc(a,-b,r,-Math.PI/2,0);s.absarc(a,b,r,0,Math.PI/2);s.absarc(-a,b,r,Math.PI/2,Math.PI);s.absarc(-a,-b,r,Math.PI,Math.PI*1.5);
  const bv=Math.min(r*.8,d*.3),g=new THREE.ExtrudeGeometry(s,{depth:d-2*bv,bevelSize:bv*.6,bevelThickness:bv,bevelSegments:3,curveSegments:6});g.translate(0,0,-d/2+bv);
  const m=this.mesh(g,c,p,id);m.position.set(x,y,z);return m}
 tube(c,p,pts,r,id,seg=36){const cu=new THREE.CatmullRomCurve3(pts);const rf=typeof r==='function'?r:()=>r;
  const g=new THREE.TubeGeometry(cu,seg,1,16,false);const P=g.attributes.position,N=g.attributes.normal;
  for(let i=0;i<=seg;i++){const c0=cu.getPointAt(i/seg);let e=i/seg;const R=rf(e);for(let j=0;j<=16;j++){const q=i*17+j;P.setXYZ(q,c0.x+N.getX(q)*R,c0.y+N.getY(q)*R,c0.z+N.getZ(q)*R)}}
  const m=this.mesh(g,c,p,id);[0,1].forEach(e=>{const q=cu.getPointAt(e),R=rf(e);const s=new THREE.Mesh(new THREE.SphereGeometry(R,16,12));s.userData=m.userData;s.castShadow=s.receiveShadow=true;s.position.copy(q);m.add(s)});return m}
 clear(g){g.traverse(o=>{if(o.geometry)o.geometry.dispose()});g.clear()}
 /* ---------- villain head ---------- */
 hw(y){const k=this.k,t=cl(y/k.H,-1,1),b=k.base,f=(t+1)/2*(b.length-1),i=Math.min(b.length-2,Math.floor(f)),u=f-i;const s=u*u*(3-2*u);
  return Math.sqrt(Math.max(0,1-Math.pow(Math.abs(t),k.p)))*lerp(b[i],b[i+1],s)}
 surf(x,y){const w=this.hw(y);return w*1.06*Math.sqrt(Math.max(0.02,1-(x/w)**2))}
 headGeo(off,keep){const H=this.k.H,ny=60,nx=64,P=[],I=[];for(let j=0;j<=ny;j++){const a=-Math.cos(j/ny*Math.PI),y=a*(H+off);const w=this.hw(a*H*.9999)+off;for(let i=0;i<=nx;i++){const t=i/nx*2*Math.PI;P.push(Math.sin(t)*w,y,Math.cos(t)*w*1.06)}}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i,b=a+1,c=a+nx+1,d=c+1;const t=(i+.5)/nx*2*Math.PI,y=-Math.cos((j+.5)/ny*Math.PI);if(keep&&!keep(t>Math.PI?2*Math.PI-t:t,y,t))continue;I.push(a,b,d,a,d,c)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();
  return g}
 patch(c,par,fn,off,puff=0,nu=28,nv=8,id){const P=[],I=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu,v=j/nv,[x,y]=fn(u,v);const e=Math.sqrt(Math.max(0,1-(2*u-1)**2))*Math.sqrt(Math.max(0,1-(2*v-1)**2));P.push(x,y,this.surf(x,y)+off+puff*e)}
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,d=a+nu+1,e=d+1;I.push(a,d,b,b,d,e)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();const m=this.mesh(g,c,par,id);m.castShadow=false;return m}
 face(par,e){this.clear(par);const k=this.k,H=k.H,pf=k.puff,clay=this.style==='clay',R=k.eyeR;let id=20;const ex=clay?.092:.075,ey=H*(clay?.07:.16);
  for(const s of[-1,1]){const cx=s*ex,ry=R*(clay?1.12:.82)*(e.wide?1.28:1),rx=R*(e.wide?1.12:1);
   const el=(rx,ry,ox=0,oy=0)=>(u,v)=>{const x=(2*u-1)*rx,h=Math.sqrt(Math.max(0,1-(2*u-1)**2))*ry;return[cx+ox+x,ey+oy+h*(1-2*v)]};
   this.patch('white',par,el(rx,ry),.004,pf*1.6,28,10,id++);
   const pr=R*(e.wide?.3:clay?.5:.46);this.patch('pupil',par,el(pr,pr,e.px*R*.5,e.py*R*.4),.007+pf*1.7,pf*.3,18,8,id++);
   if(!e.wide)this.patch('salt',par,el(pr*.3,pr*.3,e.px*R*.5+pr*.35,e.py*R*.4+pr*.4),.011+pf*2,0,10,4,id++);
   const lid=e.lid+(s>0?e.lidR||0:0); if(lid>.02)this.patch('skin',par,(u,v)=>{const x=(2*u-1)*rx*1.08,h=Math.sqrt(Math.max(0,1-((2*u-1))**2))*ry*1.1;const lo=lerp(h,-h,cl(lid));return[cx+x,ey+lerp(h,lo,v)]},.013+pf*2,pf*.4,28,8,id++);
   const by=ey+ry+.03+e.brow*.035,tl=e.tilt*s;this.patch('hair',par,(u,v)=>{const x=(2*u-1)*R*1.2;const th=(clay?.02:.013)*Math.sqrt(1-(2*u-1)**2*.9);return[cx+x,by-x*tl-((2*u-1)**2)*.014+th*(1-2*v)]},.006,pf*1.1,20,6,id++);
   if(!clay)for(let q=0;q<(e.tired?3:1);q++)this.patch('lip',par,(u,v)=>{const x=(2*u-1)*R*(.85-q*.12);return[cx+x,ey-ry-.012-q*.013+((2*u-1)**2)*.012+.0018*(1-2*v)]},.004,0,16,2,id++);
  }
  if(!clay)for(let q=0;q<2+(e.brow>.5?1:0);q++)this.patch('lip',par,(u,v)=>{const x=(2*u-1)*(.07-q*.012);return[x,H*.5+q*.024-((2*u-1)**2)*-.006+.0016*(1-2*v)]},.004,0,16,2,id++);
  // mouth
  const m=e.m,my=-H*(clay?.5:.52);const X=u=>(2*u-1)*m.w+(m.dx||0);const top=u=>{const q=2*u-1;return my+m.curve*q*q+(m.skew||0)*q+m.open*.35};const op=u=>Math.max(.004,m.open)*Math.pow(Math.max(0,1-(2*u-1)**2),.45)+.002;
  this.patch('mouth',par,(u,v)=>[X(u),top(u)-op(u)*v],.004,pf*.2,40,10,60);
  if(m.teeth){const tv=m.teeth;this.patch('tooth',par,(u,v)=>{u=.04+.92*u;return[X(u),top(u)-op(u)*(.06+v*tv)]},.007+pf*.3,pf*.25,40,5,61);
   const n=clay?5:9;for(let q=1;q<n;q++){const u0=.06+.88*q/n;this.patch('lip',par,(u,v)=>[X(u0)+(2*u-1)*.0016,top(u0)-op(u0)*(.06+v*tv)],.0085+pf*.55,0,2,3,62+q)}
   if(tv>.8)this.patch('lip',par,(u,v)=>{u=.05+.9*u;return[X(u),top(u)-op(u)*.5+.0014*(1-2*v)]},.0085+pf*.55,0,24,2,75)}
  if(m.tongue)this.patch('tongue',par,(u,v)=>{u=.22+.56*u;return[X(u),top(u)-op(u)*lerp(.62+.3*(2*u-1)**2,.97,v)]},.006+pf*.3,pf*.5,24,5,76);
  if(!clay)for(const s of[-1,1])this.patch('lip',par,(u,v)=>{const t=u;return[s*(m.w+.018+.012*Math.sin(t*3.1))+(m.dx||0)+(1-2*v)*.0018,my+m.curve+(m.skew||0)*s+.045-t*.07]},.004,0,12,2,78+s);
  if(e.stubble!==0&&!clay)for(let q=0;q<9;q++){const x=(q-4)*.013,y=-H*.83-((q*7)%3)*.012;this.patch('lip',par,(u,v)=>[x+(2*u-1)*.0016,y+(1-2*v)*.0045],.004,0,2,2,85+q)}
  if(e.sauce)for(const[x,y,r]of[[.07,.02,.017],[-.085,-.035,.012],[.03,-.075,.01]])this.patch('pep',par,(u,v)=>{const a=(2*u-1)*r,h=Math.sqrt(Math.max(0,1-(2*u-1)**2))*r;return[x+a,my+y+h*(1-2*v)]},.006,pf*.5,12,5,95);
  if(e.sweat)for(const[x,o]of[[-.12,0],[.125,.5],[.05,.3]]){const y=H*.62-((e.sweat+o)%1)*.2;this.patch('salt',par,(u,v)=>{const a=(2*u-1)*.011;return[x+a*(.3+.7*v),y-.045*v*Math.sqrt(1-(2*u-1)**2*.9)]},.01,.006,10,8,97)}
 }
 villain(){const g=new THREE.Group(),k=this.k,H=k.H,clay=this.style==='clay';const bw=k.bodyW;
  // torso (origin = hip), lathe
  const pr=[[.0,-.02],[.2,-.02],[.225,.1],[.215,.3],[.245,.5],[.25,.6],[.2,.68],[.1,.73],[.0,.735]].map(a=>new THREE.Vector2(...a));
  const lg=new THREE.LatheGeometry(new THREE.SplineCurve(pr).getPoints(40),48);const t=this.mesh(lg,'suit',g);t.scale.set(1.12*bw,1,.72*bw);
  const zf=y=>.72*bw*(y>.55?.262-(y-.55)*.5:.215+.09*y)+.012;
  this.tube('stripe',g,[.02,.2,.35,.5,.6,.66].map(y=>V(0,y,zf(y))),.009);
  const col=this.mesh(new THREE.TorusGeometry(k.neck*1.35,.035,14,40),'suit',g);col.rotation.x=Math.PI/2-.15;col.position.set(0,.74,0);
  this.tube('skin',g,[V(0,.68,0),V(0,.78,0),V(0,.9,0)],k.neck,40);

  const arms=new THREE.Group();g.add(arms);
  const head=new THREE.Group();head.position.set(0,.86+H*.8,.02);g.add(head);
  this.mesh(this.headGeo(0),'skin',head,41);
  const n=this.ell('skin',head,0,-H*.13,this.surf(0,-H*.13)+.012,clay?.055:.034,clay?.048:.062*k.noseL,clay?.055:.05,clay?42:41);if(!clay){n.rotation.x=-.25;const n2=this.ell('skin',head,0,-H*.24,this.surf(0,-H*.24)+.028,.043,.034,.04,42);for(const s of[-1,1])this.ell('skin',head,s*.034,-H*.25,this.surf(.03,-H*.25)+.014,.02,.02,.022,43)}
  for(const s of[-1,1]){const e=this.ell('skin',head,s*(this.hw(0)+.012),-.0,-.02,.028,clay?.07:.075,.05,44);e.rotation.z=-s*.18;this.ell('ear',head,s*(this.hw(0)+.026),0,-.002,.018,.045,.03,45)}
  // hair + mullet + headband
  const hair=this.mesh(this.headGeo(.022,(a,y,t)=>{const z=.11*Math.sin(t*9);return (a<1.3? y>.62: a<1.75? y>.25+z*.3 : y>-.62)}),'hair',head,46);
  for(const[x,y,z,rx,ry,rz]of[[0,-H*.75,-.13,.17,.2,.08],[-.13,-H*.8,-.1,.07,.19,.06],[.13,-H*.8,-.1,.07,.19,.06],[0,H*.95,.04,.13,.055,.12],[.05,H*1.0,.09,.09,.045,.07]])this.ell('hair',head,x*(clay?1.35:1),y,z,rx*(clay?1.3:1),ry,rz,46);
  const band=this.headGeo(clay?.029:.03,(a,y)=>y>.53&&y<.74);this.mesh(band,'band',head,47);
  const f=new THREE.Group();head.add(f);return{g,head,f,arms}}
 arm(par,sh,el,wr,opt={}){const w=this.style==='clay'?1.25:1;this.tube('suit',par,[sh,el,wr],t=>(.075-.018*t)*w,opt.id||50);
  const cu=new THREE.CatmullRomCurve3([sh,el,wr]);const pts=[];for(let i=0;i<=8;i++){const p=cu.getPointAt(i/8);pts.push(p.add(V((opt.sx||0)*.066*w,.0,.052*w)))}this.tube('stripe',par,pts,.011,51);
  const d=wr.clone().sub(el).normalize();const cuff=this.tube('stripe',par,[wr.clone().addScaledVector(d,-.01),wr.clone().addScaledVector(d,.02),wr.clone().addScaledVector(d,.035)],.062*w,52);
  const h=new THREE.Group();h.position.copy(wr).addScaledVector(d,.09);h.quaternion.setFromUnitVectors(V(0,1,0),d);par.add(h);
  this.ell('skin',h,0,0,0,.052*w,.062*w,.032*w,53);const c=opt.curl??.3;
  for(let i=0;i<4;i++){const x=(-.036+i*.024)*w;this.tube('skin',h,[V(x,.035,0),V(x*1.15,.085*w,.01+c*.03),V(x*1.2,(.125-c*.07)*w,.015+c*.09)],.0145*w,54+i)}
  const s=opt.thumb||1;this.tube('skin',h,[V(s*.04*w,-.01,.01),V(s*.075*w,.02,.025),V(s*.07*w,.06*w,.03+c*.05)],.016*w,58);return h}
 foot(par,s,wig){const g=new THREE.Group();par.add(g);const w=this.style==='clay'?1.12:1;const b=70+(s>0?10:0);
  this.ell('skin',g,0,-.12,0,.085*w,.1,.06,b);this.ell('skin',g,0,.0,0,.07*w,.16,.05,b);this.ell('skin',g,s*-.008,.09,.004,.108*w,.09,.058,b);
  for(let i=0;i<5;i++){const x=s*(-.088+i*.044)*w,R=[.036,.027,.026,.024,.021][i],y=[.205,.21,.2,.182,.158][i]+Math.sin(wig*1+i*1.3)*.012;const t=this.ell('skin',g,x*1.05,y,.012+Math.cos(wig+i)*.01,R,R*1.25,R,b+1+i);}
  return g}
 slice(par,bite){const g=new THREE.Group();par.add(g);const s=new THREE.Shape();s.moveTo(-.15,.17);if(bite){s.lineTo(-.065,-.02);s.absarc(-.03,-.055,.045,2.2,.35,true);s.absarc(.045,-.03,.04,2.6,.2,true);}else{s.lineTo(-.012,-.21);s.quadraticCurveTo(0,-.225,.012,-.21)}s.lineTo(.15,.17);s.closePath();
  const mk=(c,d,z,id)=>{const q=new THREE.ExtrudeGeometry(s,{depth:d,bevelSize:.008,bevelThickness:.008,bevelSegments:3,curveSegments:10});const m=this.mesh(q,c,g,id);m.position.z=z;return m};mk('crust',.014,-.012,110);mk('cheese',.012,.012,111);
  this.tube('crust',g,[V(-.165,.175,.01),V(0,.205,.012),V(.165,.175,.01)],.032,112);
  for(const[x,y,i]of[[-.045,.09,0],[.055,.045,1],[-.005,-.05,2]]){if(bite&&i==2)continue;const m=this.mesh(new THREE.CylinderGeometry(.036,.038,.014,28),'pep',g,113+i);m.rotation.x=Math.PI/2;m.position.set(x,y,.036)}
  if(!bite)for(const[x,y,l]of[[-.07,-.06,.05],[.05,-.12,.04]])this.tube('cheese',g,[V(x,y,.012),V(x*1.05,y-l*.6,.014),V(x*1.05,y-l,.014)],.01,111);return g}
 goat(){const g=new THREE.Group();this.ell('goat',g,0,0,-.62,.24,.25,.46,120);this.ell('goat',g,0,.12,-.24,.13,.2,.17,120);
  for(const[x,z]of[[-.14,-.32],[.14,-.32],[-.14,-.9],[.14,-.9]]){this.tube('goat',g,[V(x,-.1,z),V(x,-.35,z+.01),V(x,-.6,z)],t=>.065-.025*t,120);this.ell('hoof',g,x,-.64,z+.01,.05,.045,.06,121)}
  this.tube('goat',g,[V(0,.12,-1.04),V(0,.24,-1.12),V(0,.27,-1.2)],.04,120);
  this.ell('goat2',g,.05,.08,-.7,.21,.19,.24,122);
  const h=new THREE.Group();h.position.set(0,.3,-.12);g.add(h);this.ell('goat',h,0,.05,0,.115,.125,.14,123);this.ell('goat',h,0,-.02,.14,.075,.075,.14,123);this.ell('ear',h,0,-.015,.255,.058,.045,.03,124);
  for(const s of[-1,1]){this.ell('pupil',h,s*.022,-.005,.282,.007,.011,.006,125);const e=this.ell('goat2',h,s*.17,.055,-.02,.085,.032,.04,126);e.rotation.z=-s*.35;this.ell('white',h,s*.082,.085,.085,.036,.038,.036,127);
   const p=this.ell('pupil',h,s*.092,.085,.116,.02,.0085,.008,128);p.rotation.y=s*.3;const lid=this.ell('goat',h,s*.082,.112,.085,.041,.02,.04,123);
   this.tube('horn',h,[V(s*.045,.14,0),V(s*.07,.25,-.03),V(s*.1,.31,-.12),V(s*.13,.27,-.21)],t=>.031*(1-.8*t),129)}
  this.ell('goat2',h,0,.16,.05,.06,.045,.06,130);const jaw=new THREE.Group();h.add(jaw);this.ell('goat',jaw,0,-.075,.13,.055,.035,.11,131);this.tube('goat2',jaw,[V(0,-.1,.15),V(0,-.17,.17),V(0,-.23,.15)],t=>.028*(1-.85*t),130);
  const co=this.mesh(new THREE.TorusGeometry(.14,.022,12,40),'band',g,132);co.position.set(0,.17,-.2);co.rotation.x=1.0;this.ell('bell',g,0,.02,-.06,.045,.05,.045,133);
  const tg=new THREE.Group();h.add(tg);return{g,h,jaw,tg}}
 planks(c,par,x0,x1,y,z,w,h,n0){let i=0;for(let x=x0;x<x1;x+=w){this.box([c,c+'2'][i%2]&&this.k.c[[c,c+'2'][i%2]]?[c,c+'2'][i%2]:c,par,x+w/2,y,z,w*.985,h,.05,.008,140+i%12);i++}}
 build(){const S=this.scene,N=n=>{const g=new THREE.Group();S.add(g);this.sets[n]=g;return g};const cc=this.style==='clay';
  // kitchen table w/ pizza box
  let a=N('table');const tb=this.box('table',a,0,-.06,0,4,.1,3,.02,200);for(let i=-3;i<4;i++){const l=this.box('wood3',a,i*.42,-.0095,0,.008,.004,3,.001,201)}
  const bx=new THREE.Group();a.add(bx);this.box('box',bx,0,.012,0,.86,.02,.86,.005,202);this.box('boxin',bx,0,.026,0,.8,.008,.8,.003,203);
  for(const s of[-1,1]){this.box('box',bx,s*.425,.055,0,.018,.09,.86,.004,204);this.box('box',bx,0,.055,s*.425,.86,.09,.018,.004,205)}
  const lid=new THREE.Group();lid.position.set(0,.1,-.43);bx.add(lid);this.box('box',lid,0,.43,0,.88,.86,.02,.005,206);const rg=this.mesh(new THREE.TorusGeometry(.25,.014,10,60),'pep',lid,207);rg.position.set(0,.45,.016);this.tube('pep',lid,[V(-.13,.53,.016),V(.13,.53,.016)],.012,208);this.tube('pep',lid,[V(0,.31,.016),V(-.13,.53,.016)],.012,208);this.tube('pep',lid,[V(0,.31,.016),V(.13,.53,.016)],.012,208);
  for(const[x,z,r]of[[-.2,.15,.07],[.16,-.2,.09],[.2,.22,.04],[-.22,-.22,.05]]){const m=this.mesh(new THREE.CylinderGeometry(r,r,.003,24),'grease',bx,209);m.position.set(x,.031,z)}
  for(let i=0;i<16;i++){const m=this.ell('crust',bx,Math.sin(i*4.1)*.3,.036,Math.cos(i*2.7)*.3,.012,.009,.014,210)}
  this.lid=lid;const sl=new THREE.Group();a.add(sl);this.slice(sl);this.sl0=sl;this.arm0=new THREE.Group();a.add(this.arm0);
  this.box('plate',a,-.72,.02,.1,.16,.02,.3,.02,211);
  // cup
  const cup=this.mesh(new THREE.CylinderGeometry(.09,.075,.24,32),'suit',a,212);cup.position.set(.62,.12,-.42);this.tube('band',a,[V(.62,.2,-.42),V(.64,.33,-.43),V(.7,.4,-.44)],.011,213);
  // kitchen standing
  a=N('kitchen');this.box('wall',a,0,1.5,-1,7,4,.1,.01,214);this.box('wall2',a,0,.35,-.94,7,1.4,.06,.01,215);this.box('table',a,0,1.06,-.9,7,.06,.1,.01,216);
  this.box('white',a,-.62,1.95,-.93,.62,.8,.05,.02,217);this.box('sky',a,-.62,1.95,-.9,.52,.7,.04,.01,218);this.box('white',a,-.62,1.95,-.87,.03,.7,.03,.005,217);this.box('white',a,-.62,1.95,-.87,.52,.03,.03,.005,217);
  this.box('box',a,.66,2.0,-.93,.36,.46,.04,.02,219);this.box('boxin',a,.66,2.0,-.9,.28,.38,.03,.01,220);this.ell('pep',a,.66,2.0,-.88,.09,.09,.01,221);
  // yard
  a=N('yard');const gr=this.box('ground',a,0,-.05,0,14,.1,9,.02,222);this.box('sky',a,0,3,-5,16,10,.1,.01,223);const hl=this.ell('hill',a,-2,0,-4.6,3.4,1.7,.3,224);this.ell('hill',a,2.6,0,-4.4,2.6,1.3,.3,225);
  this.planks('barn',a,-1.25,1.25,1.35,-2,.25,2.7);for(const s of[-1,1])this.box('stripe',a,s*1.27,1.35,-1.95,.1,2.75,.12,.01,226);this.box('stripe',a,0,2.72,-1.95,2.75,.12,.14,.01,227);
  this.box('wood3',a,-.95,2.2,-1.95,.62,.62,.06,.01,228);this.box('iron',a,-.95,2.2,-1.93,.5,.5,.06,.01,229);
  for(let i=0;i<14;i++){const x=(i<7?-1.5-i*.28:1.5+(i-7)*.28);this.box('wood2',a,x,.45,-1.9,.17,.9,.05,.03,230+i%6)}for(const y of[.3,.65])for(const s of[-1,1])this.box('wood',a,s*2.4,y,-1.86,2,.08,.04,.01,236);
  this.box('hay',a,-1.0,.26,-1.1,.72,.5,.5,.06,237);this.box('hay',a,-1.0,.71,-1.15,.58,.4,.45,.06,238);for(const x of[-1.18,-.82])this.box('wood3',a,x,.26,-.84,.03,.5,.02,.005,239);
  if(!cc)for(let i=0;i<46;i++){const x=Math.sin(i*12.9)*2.2,z=Math.cos(i*7.7)*1.4+.3;for(const d of[-.03,.0,.03])this.tube('hill',a,[V(x,0,z),V(x+d*.6,.05,z),V(x+d*1.5,.09+Math.abs(d)*-.6,z)],t=>.007*(1-t*.8),240,6)}else for(let i=0;i<30;i++){const x=Math.sin(i*12.9)*2.2,z=Math.cos(i*7.7)*1.2-.1;this.ell('hill',a,x,.01,z,.05,.05,.05,240)}
  // stocks
  this.box('wood3',a,0,.3,-.75,.8,.6,.5,.03,241);
  const st=new THREE.Group();a.add(st);for(const s of[-1,1])this.box('wood3',st,s*.86,.62,-.02,.15,1.24,.16,.02,242);
  this.box('wood',st,0,.47,0,1.62,.36,.11,.02,243);this.box('wood2',st,0,.86,0,1.62,.4,.11,.02,244);for(const s of[-1,1]){for(const y of[.4,.86])this.box('iron',st,s*.67,y,.065,.07,.24,.02,.006,245);for(const y of[.32,.48,.78,.94])this.ell('plate',st,s*.67,y,.08,.012,.012,.01,246);
   const r=this.mesh(new THREE.CylinderGeometry(.125,.125,.02,36),'iron',st,247);r.rotation.x=Math.PI/2;r.position.set(s*.24,.655,.058)}
  for(const[x,y,w]of[[-.3,.95,.5],[.35,.8,.36],[-.1,.4,.6],[.4,.52,.3]])if(!cc)this.box('wood3',st,x,y,.056,w,.006,.004,.001,248);
  this.feet=new THREE.Group();a.add(this.feet);
  this.v=this.villain();S.add(this.v.g);this.gt=this.goat();S.add(this.gt.g);
 }
 shoulders(){const w=this.k.bodyW;return[V(-.25*w,.585,0),V(.25*w,.585,0)]}
}
