// carint.js : inside Snoop's car. set 'carback' looks at the back seat, set 'carfront' looks out over the empty driver's seat. Fog = drifting soft sheets
import {S,ch,T,G,add,ctex,plane,PI,sin,cl,grd,LET,light,hide,sets} from './core.js';
const NS={cast:false,recv:false},CR='#ead9bd',DKB='#1c1f33',sheets={};
const fogT=seed=>ctex(512,512,c=>{let r=seed;const R=()=>(r=(r*16807)%2147483647)/2147483647;for(let i=0;i<46;i++){const x=R()*512,y=R()*512,q=50+R()*95;for(const dx of[-512,0,512]){const g=c.createRadialGradient(x+dx,y,0,x+dx,y,q);g.addColorStop(0,'rgba(255,255,255,.34)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,512,512)}}});
const basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
export function fogIn(g,name,zs,w,h,y,cols=['#f3f1fa','#dcdcf0','#ffffff']){sheets[name]=zs.map((z,i)=>{const t=fogT(77+i*991);t.wrapS=T.RepeatWrapping;const m=new T.Mesh(new T.PlaneGeometry(w,h),basic(cols[i%3],{map:t,transparent:true,depthWrite:false}));m.position.set(0,y,z);m.renderOrder=5+i;g.add(m);return m})}
export const fog=(name,t,...a)=>sheets[name].forEach((m,i)=>{m.material.opacity=a[i]??0;m.visible=(a[i]??0)>.01;m.material.map.offset.x=t*(.035+.02*i)*(i%2?-1:1)+i*.3;m.material.map.offset.y=.03*sin(t*.7+i)});
export function carint(){
 {const g=sets.carback=new T.Group();const o={rough:.6};
  add(g,G.box(4.6,1.75,.5,.2),CR,0,1.15,-.75,o);add(g,G.box(4.6,.6,1.7,.2),CR,0,.42,.05,o);for(const x of[-1.55,-.52,.52,1.55])add(g,G.box(.98,1.5,.12,.06),'#f4e6ce',x,1.12,-.52,o);for(const s of[-1,1])add(g,G.box(.8,.5,.32,.14),'#f4e6ce',s*.86,2.2,-.78,o);
  // rear window, shelf, sides
  add(g,new T.PlaneGeometry(4.2,1.5),basic('#fff',{map:grd([[0,'#6fb4d8'],[.6,'#b9d8d6'],[1,'#e8dcc0']])}),0,2.75,-1.5,NS);for(let i=-3;i<4;i++){add(g,new T.CircleGeometry(.62,3),basic('#4c4a68'),i*.98+.2,2.32,-1.48,{...NS,r:[0,0,PI/2],s:[.8,1,1]})}
  add(g,G.box(5,.14,1,.05),'#2a2d44',0,1.98,-1.2,o);add(g,G.box(5.4,.6,3.4,.2),DKB,0,3.62,-.3,o);
  for(const s of[-1,1]){add(g,G.box(.5,1.9,3.2,.12),'#2b2f4a',s*2.25,.95,.3,o);add(g,G.box(.3,2,.4,.1),DKB,s*2.05,2.7,-1.2,{...o,r:[0,0,s*.22]});add(g,new T.PlaneGeometry(2.4,1.3),basic('#fff',{map:grd([[0,'#7fbcd9'],[1,'#e6dcc2']])}),s*2.42,2.55,.3,{...NS,r:[0,-s*PI/2,0]});add(g,G.box(.04,.05,3,.02),basic('#b06cff'),s*1.99,1.72,.3,NS)}
  add(g,G.box(4.2,.05,.05,.02),basic('#b06cff'),0,3.3,-1.0,NS);fogIn(g,'back',[-.3,.62,.95,1.5],7,5,1.9)}
 {const g=sets.carfront=new T.Group(),o={rough:.6};
  // world outside
  add(g,new T.PlaneGeometry(90,50),basic('#fff',{map:grd([[0,'#4da4d8'],[.38,'#8dc0cd'],[.5,'#d8dcc0'],[1,'#d8dcc0']])}),0,6,-46,NS);
  add(g,new T.PlaneGeometry(120,80),basic('#57944c'),0,-.9,-40,{...NS,r:[-PI/2,0,0]});add(g,new T.PlaneGeometry(9,80),basic('#525d6f'),0,-.88,-40,{...NS,r:[-PI/2,0,0]});
  const mv=ch.road=new T.Group();g.add(mv);for(let i=0;i<12;i++){add(mv,new T.PlaneGeometry(.22,2),basic('#f2ead0'),0,-.86,-i*4,{...NS,r:[-PI/2,0,0]});for(const s of[-1,1]){if(i%2)continue;const h=new T.Group();h.position.set(s*(7.6),-.9,-i*4);mv.add(h);add(h,new T.BoxGeometry(3.6,2.6,3),basic(i%4?'#d3bd9a':'#d1a478'),0,1.3,0,NS);const rf=add(h,new T.ConeGeometry(2.9,1.6,4),basic('#4a4668'),0,3.4,0,{...NS,r:[0,PI/4,0]});}}
  // dash, wheel, empty seats
  add(g,G.box(5.4,.85,1.1,.22),DKB,0,1.0,-1.75,o);add(g,G.box(5.2,.1,.9,.05),'#ead9bd',0,1.45,-1.72,o);add(g,G.box(1.1,.42,.06,.04),basic('#1c3b63'),.75,1.25,-1.17,NS);add(g,G.box(.95,.3,.02,.02),basic('#5fd0ff'),.75,1.25,-1.13,NS);
  const w=ch.wheel=new T.Group();g.add(w);w.position.set(-.38,1.66,-.98);w.rotation.x=-.3;const wi=ch.wheelIn=new T.Group();w.add(wi);add(wi,G.ring(.4,.055),'#15161f',0,0,0,o);for(const a of[0,2.2,4.1])add(wi,G.cap(.04,.3),'#c9ccd6',sin(a)*.2,Math.cos(a)*.2,0,{r:[0,0,-a],...o});add(wi,G.cyl(.12,.12,.07),'#e6a836',0,0,.02,{r:[PI/2,0,0]});
  for(const x of[-.38,1.5]){add(g,G.box(1.2,1.25,.34,.16),CR,x,.62,.1,o);add(g,G.box(.56,.3,.24,.1),CR,x,1.5,.12,o);for(const s of[-1,1])add(g,G.cyl(.025,.025,.2),'#c9ccd6',x+s*.15,1.4,.12,o)}
  add(g,G.box(6,.7,1.2,.2),DKB,0,3.75,-1.3,o);for(const s of[-1,1])add(g,G.box(.24,3,.3,.08),DKB,s*2.6,2.6,-1.7,{...o,r:[0,0,s*.16]});add(g,G.box(.75,.26,.08,.06),'#0f1018',.4,3.35,-1.5,o);
  const d=ch.dice=new T.Group();g.add(d);d.position.set(.42,3.3,-1.42);for(const[x,l,c]of[[-.1,.62,'#ff5aa8'],[.14,.8,'#b06cff']]){add(d,G.cyl(.01,.01,l),'#e8eaf0',x,-l/2,0,NS);const q=new T.Group();d.add(q);q.position.set(x,-l-.1,0);q.rotation.set(.3,.6+x,.2);add(q,G.box(.24,.24,.24,.05),c,0,0,0,o);for(const[a,b]of[[0,0],[.06,.06],[-.06,-.06]])add(q,G.ball(.022,.022,.01),'#fff',a,b,.12,NS)}
  fogIn(g,'front',[-.6,.9,2.1],9,6,1.9)}}
LET.carback=()=>{S.background=S.userData.navy;light('#fff0e0',2.1,[1.5,4.2,8],'#efe6ff','#8a7aa0',1.15,'#b06cff',1.2)};
LET.carfront=()=>{S.background=S.userData.sky;light('#fff0dc',1.5,[-3,6,5],'#f4ecff','#8a7aa0',1.1,'#b06cff',.8)};
