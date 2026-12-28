// street.js : driveway set + shots 6.25-21.58. Set geometry and cameras were solved from the reference frames (see street_cams.js)
import {S,cam,key,hemi,rim,ch,P,T,G,V,add,ctex,PI,sin,cl,lerp,ss,out,env,talk,grd,put,LET,hide,sets} from './core.js';import {RIM} from './kit.js';import {STREET_CAMS as CM} from './street_cams.js';
const HW=2.109,EV=3.033,AP=4.383,BD=.373,HZ=-5.964,ZHEDGE=-5.609,ZROAD=-.985,CK=.978,CZ=2.99,F1=1093,F2=1334;
const flatM=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
const poly=(p,c,pts,z)=>{const s=new T.Shape(pts.map(a=>new T.Vector2(...a)));const m=new T.Mesh(new T.ShapeGeometry(s),flatM(c,{side:T.DoubleSide}));m.position.z=z;p.add(m);return m};
const rects=(p,c,L,z)=>{const s=L.map(([x0,y0,x1,y1])=>new T.Shape([[x0,y0],[x1,y0],[x1,y1],[x0,y1]].map(a=>new T.Vector2(...a))));const m=new T.Mesh(new T.ShapeGeometry(s),flatM(c,{side:T.DoubleSide}));m.position.z=z;p.add(m)};
const FAC=['#d1a478','#d3bd9a','#d3d3b7','#d5bd95'];
function row(n0,n1){const g=new T.Group();for(let i=n0;i<=n1;i++){const h=new T.Group();h.position.set(2*HW*i,0,0);g.add(h);poly(h,FAC[((i%4)+4)%4],[[-HW,0],[HW,0],[HW,EV-.1],[0,AP-.1],[-HW,EV-.1]],0);
  poly(h,'#383455',[[-HW,EV-BD],[0,AP-BD],[HW,EV-BD],[HW,EV],[0,AP],[-HW,EV]],.02);
  const w=[],m=[];for(const s of[-1,1]){const c=s*.905;m.push([c-.37,.95,c+.37,2.35]);for(const q of[-1,1]){const a=c+q*.21;w.push([a-.165,1.7,a+.165,2.35],[a-.165,.95,a+.165,1.63])}}rects(h,'#e6d5b2',m,.015);rects(h,'#3f5870',w,.025);rects(h,'#35444d',[[-.42,0,.42,1.4]],.03)}
 return g}
const WAVE=[[0,.38],[.04,.41],[.1,.52],[.15,.64],[.2,.79],[.25,.91],[.3,1],[.35,1.045],[.4,1.03],[.46,.975],[.52,.93],[.5685,.915]];
const wave=u=>{u=((u%1.137)+1.137)%1.137;if(u>.5685)u=1.137-u;let i=0;while(i<WAVE.length-2&&u>WAVE[i+1][0])i++;const[a,b]=WAVE[i],[c,d]=WAVE[i+1];return lerp(b,d,cl((u-a)/(c-a)))};
const SKY=[[90,'#4ba3d4'],[30,'#4da4d8'],[25,'#55aadb'],[21.2,'#67b3da'],[17.5,'#7abad3'],[14.4,'#8dc0cd'],[11.9,'#9bc3c8'],[9,'#a6c7c2'],[4,'#b2c8b8'],[0,'#bccab2'],[-90,'#bccab2']];
function pave(w,h,px,x0,z0,lines,draw,lc,lw){return ctex(w*px,h*px,c=>{c.save();c.scale(px,px);c.translate(-x0,-z0);draw(c);c.strokeStyle=lc;c.lineWidth=lw;for(const[a,b,d,e]of lines){c.beginPath();c.moveTo(a,b);c.lineTo(d,e);c.stroke()}c.restore()})}
const ground=(p,t,w,h,cx,cz,y)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),flatM('#fff',{map:t}));t.anisotropy=16;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;m.rotation.x=-PI/2;m.position.set(cx,y,cz);p.add(m);return m};
const blob=(w,h,a,f=512)=>ctex(f,f,c=>{const d=c.createImageData(f,f);for(let j=0;j<f;j++)for(let i=0;i<f;i++){const v=a((i/(f-1)*2-1)*w/2,(j/(f-1)*2-1)*h/2),k=(j*f+i)*4;d.data.set([12,10,4,v*255],k)}c.putImageData(d,0,0)});
let folk,drive,own,shade,carS;
const BAK={rough:.8,clear:.0};
function car(){const c=new T.Group(),K={rough:.42,clear:0,rimK:.5},bl='#12131f',sv='#aebccf',ice='#b4f3fc',tr='#8fb2d2';const M=flatM;
 const bx=(w,h,d,r,col,x,y,z,o=K)=>add(c,G.box(w,h,d,r),col,x,y,z,{cast:false,recv:false,...o});
 // z=0 is the grille face
 bx(2.92,1.2,7.6,.13,bl,0,.95,-3.9);bx(3.02,.3,1.2,.07,bl,0,.48,-.5);bx(1.9,.12,2.7,.05,'#0c0d15',0,1.6,-1.55);
 {const s=new T.Shape();s.moveTo(-2.45,1.5);s.lineTo(-3.02,2.42);s.quadraticCurveTo(-3.1,2.5,-3.25,2.5);s.lineTo(-7.2,2.5);s.lineTo(-7.5,1.5);const g=new T.ExtrudeGeometry(s,{depth:2.4,bevelSize:.06,bevelThickness:.06,bevelSegments:3});g.rotateY(-PI/2);g.translate(1.2,0,0);add(c,g,'#12131d',0,0,0,{...K,cast:false,recv:false})}
 const quad=(col,a,b,e,f)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([...a,...b,...e,...a,...e,...f],3));c.add(new T.Mesh(g,M(col,{side:T.DoubleSide})))};
 const Z=t=>-2.45-.57*(t-1.5)/.92+.085;const wq=(col,x0,x1,y0,y1,d=0)=>quad(col,[-x0,y0,Z(y0)+d],[x0,y0,Z(y0)+d],[x1,y1,Z(y1)+d],[-x1,y1,Z(y1)+d]);
 wq(tr,1.27,1.2,1.6,2.38);wq('#4a6181',1.225,1.16,1.65,2.29,.012);
 for(const s of[-1,1]){quad('#33435c',[s*1.275,1.7,-2.9],[s*1.275,1.7,-6.9],[s*1.275,2.32,-6.6],[s*1.275,2.32,-3.25]);bx(.05,.06,5.6,.02,tr,s*1.44,1.66,-5,{glow:1});bx(.05,.08,5,.02,tr,s*1.46,.42,-5.2,{glow:1});
  bx(.7,.3,.08,.05,'#93a6bd',s*1.02,1.235,-.03,{rough:.4});bx(.65,.25,.1,.04,'#0a0509',s*1.015,1.24,-.005);add(c,G.cyl(.085,.085,.03),ice,s*1.12,1.235,.05,{glow:1,r:[PI/2,0,0]});
  bx(.54,.12,.06,.03,'#07060b',s*1.02,.845,-.03);bx(.42,.025,.05,.01,'#a39aa6',s*1.02,.85,.0,{glow:1});
  add(c,G.cyl(.58,.58,.28),'#1a1830',s*1.44,.55,-1.65,{r:[0,0,PI/2],...K,cast:false});add(c,G.cyl(.47,.47,.03),'#c4d0e0',s*1.585,.55,-1.65,{r:[0,0,PI/2],glow:1});add(c,G.cyl(.1,.1,.05),'#3c4a6e',s*1.6,.55,-1.65,{r:[0,0,PI/2],glow:1});
  for(let i=0;i<13;i++){const a=i/13*6.283,g=new T.CircleGeometry(.05,10);g.scale(1,1.3,1);const m=new T.Mesh(g,M('#2b3454',{side:T.DoubleSide}));m.position.set(s*1.606,.55+Math.cos(a)*.41,-1.65+Math.sin(a)*.41);m.rotation.y=s*PI/2;c.add(m)}
  add(c,G.cyl(.58,.58,.28),'#1a1830',s*1.44,.55,-6.2,{r:[0,0,PI/2],...K,cast:false})}
 bx(2.8,.28,.12,.05,'#93a6bd',0,.465,.06,{rough:.4});bx(2.74,.235,.1,.04,'#0b050a',0,.475,.085);for(const s of[-1,1])bx(.3,.045,.04,.015,ice,s*1.14,.45,.135,{glow:1});
 bx(1.37,1.1,.24,.06,'#a9b6c9',0,1.14,.0,{rough:.45});rects(c,'#0b0b18',[[-.61,.71,.61,1.5]],.1252);for(let i=0;i<21;i++){bx(.028,.77,.03,.01,'#939fb3',-.585+i*.0585,1.105,.13,{glow:1})}
 {const t=ctex(64,80,x=>{x.fillStyle='#10131a';x.fillRect(0,0,64,80);x.strokeStyle='#c9d4e2';x.lineWidth=5;x.strokeRect(5,5,54,70);x.fillStyle='#dfe8f2';x.font='700 54px Arial';x.textAlign='center';x.fillText('R',33,60)});const m=new T.Mesh(new T.PlaneGeometry(.125,.155),flatM('#fff',{map:t}));m.position.set(0,1.59,.13);c.add(m)}
 const lt={cast:false,recv:false,rough:.5};add(c,G.cyl(.05,.07,.05),'#b9c7da',0,1.7,-.03,lt);add(c,G.ball(.03,.075,.03),'#b9c7da',0,1.78,-.02,{...lt,r:[.2,0,.1]});add(c,G.ball(.03,.03,.03),'#cbd7e6',-.03,1.87,0,lt);for(const s of[-1,1])add(c,G.cap(.017,.1),'#cbd7e6',s*.055,1.84,-.03,{...lt,r:[-.3,0,-s*.8]});
 for(const s of[-1,1])add(c,G.box(.3,.045,.16,.02),bl,s*.55,1.645,-1.2,{...K,cast:false});return c}
export function street(){const g=sets.street=new T.Group();
 {const t=grd(SKY.map(([e,c])=>[cl((90-e)/180),c]),8,2048),m=new T.Mesh(new T.SphereGeometry(95,8,128),new T.MeshBasicMaterial({map:t,side:T.BackSide,toneMapped:false,depthWrite:false}));t.generateMipmaps=false;t.minFilter=T.LinearFilter;m.renderOrder=-10;g.add(m)}
 const h=row(-6,3);h.position.z=HZ;g.add(h);
 {const p=[[-28,0]];for(let x=-28;x<=16;x+=.045)p.push([x,wave(x-.83)]);p.push([16,0]);poly(g,'#458f49',p,ZHEDGE)}
 // pavement for the people shots
 folk=new T.Group();g.add(folk);{const x0=-12,z0=ZROAD,W=24,H=16,L=[];for(let i=-8;i<=8;i++)L.push([i*1.523,z0,i*1.523,z0+H]);for(let j=0;j<12;j++)L.push([x0,.105+1.5*j,x0+W,.105+1.5*j]);
  ground(folk,pave(W,H,120,x0,z0,L,c=>{c.fillStyle='#b4a796';c.fillRect(x0,z0,W,H)},'rgba(140,128,113,.8)',.022),W,H,0,z0+H/2,0);const r=new T.Mesh(new T.PlaneGeometry(60,ZROAD-ZHEDGE+.4),flatM('#525d6f'));r.rotation.x=-PI/2;r.position.set(0,-.004,(ZROAD+ZHEDGE)/2-.1);folk.add(r)}
 shade=new T.Mesh(new T.PlaneGeometry(9,2.6),new T.MeshBasicMaterial({map:blob(9,2.6,(x,z)=>.51*Math.exp(-z*z/.31-x*x/9.2)),transparent:true,toneMapped:false,depthWrite:false}));shade.rotation.x=-PI/2;shade.position.set(0,.004,.13);folk.add(shade);
 own=new T.Group();g.add(own);{const o=row(-3,3);o.position.set(.6,0,11);o.rotation.y=PI;own.add(o)}
 // gate driveway for the car shot, in its own solved units
 drive=new T.Group();drive.scale.setScalar(CK);drive.position.z=CZ;g.add(drive);
 {const x0=-6,z0=-8.75,W=13,H=20,L=[];for(let i=-4;i<=6;i++)L.push([1.85-1.5*i,z0,1.85-1.5*i,z0+H]);for(let j=-4;j<8;j++)L.push([x0,3.417-1.949*j,x0+W,3.417-1.949*j]);
  const TR=[[2.153,3.681],[2.079,3.394],[2.1,3.026],[2.25,2.507],[2.367,2.252],[2.214,1.824],[2.1,1.024],[2.165,.5],[2.383,.029],[2.249,-.629],[2.114,-1.244],[2.316,-2.138],[3.4,-2.2],[3.4,-.7],[2.727,-.553],[2.494,-.341],[2.499,.036],[2.764,.535],[3.01,.534],[3.142,1.043],[3.098,1.485],[3.011,1.534],[2.897,1.504],[2.576,1.778],[2.452,2.137],[2.595,2.542],[2.781,2.873],[2.901,2.97],[3.006,2.892],[3.09,2.61],[3.116,3.896],[3.029,3.945],[2.971,3.835],[2.863,3.783],[2.732,3.926],[2.618,4.097],[2.5,4.6],[2.2,4.4]];
  ground(drive,pave(W,H,150,x0,z0,L,c=>{c.fillStyle='#b3a79c';c.fillRect(x0,z0,W,H);c.save();c.filter='blur(7px)';c.fillStyle='#7a766b';c.beginPath();TR.forEach((a,i)=>i?c.lineTo(...a):c.moveTo(...a));c.closePath();c.fill();c.fillRect(3.35,-2,3,14);c.restore()},'rgba(96,90,86,.85)',.017),W,H,x0+W/2,z0+H/2,.02)}
 const D=(w,hh,d,r,c,x,y,z,o={})=>add(drive,G.box(w,hh,d,r),c,x,y,z,{...BAK,cast:false,recv:false,...o});
 for(const[a,b]of[[-4.72,-8.7],[8,-4.07]])D(.5,1,Math.abs(a-b),.09,'#47805a',-3.31,.5,(a+b)/2);D(.38,.09,18,.04,'#e9d6bb',-2.86,.055,0);
 D(.5,2.77,.65,.03,'#e9cfa6',-2.925,1.385,-4.395);D(.63,.23,.78,.02,'#9a4d3a',-2.925,2.88,-4.395);add(drive,G.ball(.26,.26,.26),'#fbf6ee',-2.925,3.24,-4.395,{...BAK,cast:false,recv:false});
 D(.24,.1,14,.03,'#f3d9bb',3.225,.055,0);D(2,1,16,.13,'#33594c',4.33,.52,-6.31);D(2.1,.12,16.1,.05,'#3f7434',4.33,.08,-6.31);
 const c=ch.car=car();drive.add(c);carS=new T.Mesh(new T.PlaneGeometry(4.6,10),new T.MeshBasicMaterial({map:blob(4.6,10,(x,z)=>{const q=Math.hypot(Math.max(0,Math.abs(x)-1.2),Math.max(0,Math.abs(z)-3.9));return .93*(1-ss(0,.95,q))}),transparent:true,toneMapped:false,depthWrite:false}));carS.rotation.x=-PI/2;carS.position.set(0,.026,-3.8);c.add(carS)}
LET.street=()=>{key.color.set('#fff0dc');key.intensity=2.1;key.position.set(-3.2,5.2,7);key.target.position.set(0,.8,0);Object.assign(key.shadow.camera,{left:-3.2,right:3.2,top:3,bottom:-3,near:.5,far:24});hemi.color.set('#f4ecf0');hemi.groundColor.set('#8d8494');hemi.intensity=1.0;rim.color.set('#9db4ff');rim.intensity=1.1;rim.position.set(6,4,-5);S.environmentIntensity=.3;RIM.k.value=.8};
hide.push('car');
// ---- cameras: yaw>0 looks right, pitch>0 looks up, f in reference pixels (1024 high)
const K=(x,y,z,yaw,p,f=F1)=>{cam.fov=2*Math.atan(512/f)*180/PI;cam.position.set(x,y,z);cam.lookAt(x+Math.sin(yaw)*Math.cos(p),y+Math.sin(p),z-Math.cos(yaw)*Math.cos(p))};
const kf=(L,fr)=>{let i=0;while(i<L.length-2&&fr>L[i+1][0])i++;const a=L[Math.max(0,i-1)],b=L[i],c=L[i+1]||b,d=L[i+2]||c,n=c[0]-b[0]||1,u=cl((fr-b[0])/n);return b.slice(1).map((v,j)=>{const m0=(c[j+1]-a[j+1])/((c[0]-a[0])||1)*n,m1=(d[j+1]-v)/((d[0]-b[0])||1)*n,u2=u*u,u3=u2*u;return(2*u3-3*u2+1)*v+(u3-2*u2+u)*m0+(3*u2-2*u3)*c[j+1]+(u3-u2)*m1})};
const mix=(a,b,k)=>{const o={...b};for(const n in{...a,...b}){const x=a[n],y=b[n];if(typeof x=='number'&&typeof y=='number')o[n]=lerp(x,y,k);else if(Array.isArray(x)&&Array.isArray(y))o[n]=x.map((v,i)=>lerp(v,y[i],k));else o[n]=k<.5?(x??y):(y??x)}return o};
const fr=t=>t*24,at=(t,a,b)=>ss(a/24,b/24,t),bl=(t,...L)=>L.some(([a,b])=>t*24>=a&&t*24<b)?1:0;
const say=(t,a,b,base)=>t*24>=a&&t*24<b?talk(t,base):{mouth:base};
const only=(c)=>{folk.visible=!c;drive.visible=c;own.visible=!c};
// ---- poses (hands in body space, shoulders at x=+-.4,y=.69)
const HIP_={hL:[.56,.12,.1],hR:[-.56,.12,.1],pL:[1,.1,-.45],pR:[-1,.1,-.45]},DOWN={hL:[.47,.06,.08],hR:[-.47,.06,.08]};
const HUGM={hL:[.46,.42,.66],hR:[-.46,.5,.62],pL:[.9,-.8,0],pR:[-.9,-.6,0]},HUGG={hL:[.44,.6,.62],hR:[-.5,.62,.58],pL:[.9,-.9,0],pR:[-.8,-1,0]};
const HOLDM={hL:[.3,.3,.52],hR:[-.42,.35,.42],pL:[.9,-.7,-.2],pR:[-.9,-.7,-.2]},HOLDG={hL:[.3,.3,.45],hR:[-.42,.22,.42],pL:[.9,-.7,-.2],pR:[-.9,-.7,-.2]};
const OPEN={hL:[.8,.4,.28],hR:[-.8,.4,.28],pL:[.2,-1,-.3],pR:[-.2,-1,-.3]};
export const SHOTS=[
[6.25,'street',(u,q,t)=>{only(true);const f=fr(t);ch.car.visible=true;const z=kf([[150,-4.92],[160,-3.42],[170,-2.3],[180,-1.33],[190,-.55]],f)[0];ch.car.position.set(.13,0,z);const c=kf([[150,4.342,1.26,5.647,-.513,.009],[170,4.061,1.35,5.395,-.536,-.005],[190,3.875,1.51,5.25,-.566,-.027]],f);K(c[0]*CK,c[1]*CK,c[2]*CK+CZ,c[3],c[4],847.7)}],
[7.917,'street',(u,q,t)=>{only(false);const f=fr(t),r=at(t,219,227),w=at(t,225,235),h=at(t,216,224),s=sin(t*2.6)*.02;shade.position.x=0;
 put(P.girl,lerp(-.12,-.72,ss(0,1,(f-221)/16)),0,lerp(.08,-.05,w),lerp(2.03,.35,ss(0,1,(f-220)/17)),{...mix(mix(HUGG,HOLDG,r),DOWN,w),tilt:s*(1-r),head:[0,.45*w*(1-at(t,236,243)*.4),0],look:[lerp(.2,.45,w),0],mouth:'flat',brow:.05,browUp:.2*w});
 put(P.you,lerp(.3,.7,ss(0,1,(f-222)/16)),0,lerp(-.25,-.1,w),lerp(-1.19,-.12,ss(0,1,(f-222)/14)),{...mix(mix(HUGM,HOLDM,r),OPEN,w),tilt:-s*(1-r),lean:.04*(1-r),head:[.05*(1-h),lerp(.3,-.32,w),lerp(-.3,0,h)],look:[lerp(0,-.4,w),0],blink:f<222?1:0,brow:lerp(.75,.35,w),browUp:0,...(f>229?talk(t,'smile'):{mouth:'flat'})});K(...kf(CM.C1,f))}],
[10.208,'street',(u,q,t)=>{only(false);const f=fr(t),n=at(t,257,263),o=at(t,287,298),sl=1-out((f-247.5)/8);shade.position.x=0;
 put(P.girl,-.732,0,0,lerp(0,.12,n),{...HIP_,head:[0,lerp(0,.62,n),lerp(0,.03,n)],look:[lerp(.1,.45,n),0],mouth:f<256?'smile':'sad',mouthW:lerp(1,.6,n),brow:f<258?.25:lerp(-.05,-.35,o),browUp:lerp(0,.35,n),blink:bl(t,[256,259.5])});
 put(P.dd,.781+3*sl,0,0,0,{...mix(HIP_,OPEN,o),head:[0,-.42,lerp(0,.04,o)],look:[-.35,0],brow:-.1,browUp:.35*o,blink:bl(t,[260,263]),...(f<310?say(t,289,306,'smile'):say(t,313,333,'smile'))});K(...kf(CM.C2,f))}],
[14.0,'street',(u,q,t)=>{only(false);const f=fr(t),a=at(t,342,358),b=at(t,352,364),d=at(t,344,362),s=sin(t*3)*.02*b;shade.position.x=.2;
 put(P.girl,lerp(-.4,.02,a),0,lerp(0,.12,a),lerp(.3,2.03,ss(0,1,(f-340)/24)),{...mix(mix(DOWN,HOLDG,a),HUGG,b),tilt:s,head:[0,.25*at(t,340,346)*(1-b),0],look:[lerp(0,.35,at(t,340,346)),0],mouth:'smile',brow:.3});
 put(P.dd,lerp(1.08,.47,d),0,lerp(-.04,-.2,d),lerp(0,-1.15,d),{chain:'v',...mix(mix(OPEN,HOLDM,d),HUGM,b),lean:.04*b,tilt:-s,head:[0,lerp(-.4,.28,d),lerp(0,-.3,d)],look:[lerp(-.35,0,d),0],brow:lerp(.05,-.45,d),browUp:.3*d,blink:f>=351?1:0,...say(t,344,378,'smile')});K(...kf(CM.C3,f))}],
[15.792,'street',(u,q,t)=>{only(false);const f=fr(t),k=at(t,379,397);shade.position.x=.2;hugPair(t,k);K(...kf([[379,3.28,.674,1.6,-1.038,-.028],[388,3.3,.72,1.62,-1.074,-.03],[400,3.5,.5,.8,-1.2,-.01],[416,3.76,.2,-.4,-1.345,.008]],f),F2)}],
[17.375,'street',(u,q,t)=>{only(false);shade.position.x=.2;hugPair(t,1,{look:[-.55,.05],brow:.1,browUp:.2,...say(t,425,440,'smile')});K(lerp(.75,.7,u),1.75,lerp(-2.5,-2.3,u),PI+.2,-.09,F1)}],
[18.917,'street',(u,q,t)=>{only(false);const f=fr(t),k=ss(459,479,f),w=at(t,484,500);shade.position.x=0;put(P.you,-.06,0,0,-.05,{...HIP_,head:[0,-.33,0],look:[lerp(-.42,-.62,k),lerp(0,.1,w)],brow:lerp(.05,-.6,w),browUp:lerp(-.15,.3,w),mouth:f<459?'smile':'sad',mouthW:lerp(1,.85,w)});K(-.36,lerp(2.293,2.326,k),lerp(3.55,3.02,k),.09,lerp(-.078,-.101,k),F2)}]];
function hugPair(t,k,g={}){const s=sin(t*3)*.012;put(P.girl,.02,0,.12,2.03,{...HUGG,tilt:s,mouth:'smile',brow:.2,...g});put(P.dd,.47,0,-.2,-1.15,{chain:'v',...HUGM,lean:.04,tilt:-s,head:[0,.28,-.3],blink:1,fL:[.205,.56*k,-.2*k,-1.0*k]})}
