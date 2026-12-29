// sets_em.js : drive-through, roller coaster, night street, car side with a sliding window, talking order box, food
import {S,ch,T,G,V,add,ctex,plane,PI,TAU,sin,cl,lerp,ss,out,grd,LET,light,hide,sets,rng} from './core.js';
const NS={cast:false,recv:false},O={rough:.6},DKB='#1c1f33',basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
const sign=(w,h,f)=>ctex(w,h,c=>{c.textAlign='center';c.textBaseline='middle';f(c)}),pic=(p,w,h,t,x,y,z,o={})=>add(p,new T.PlaneGeometry(w,h),basic('#fff',{map:t}),x,y,z,{...NS,...o});
const glow=(p,s,c,x,y,z,o=.8)=>{const m=plane(p,s,s,glowT(),x,y,z,{color:c,opacity:o,transparent:true,depthWrite:false,blending:T.AdditiveBlending});return m};let GT;const glowT=()=>GT??=ctex(128,128,c=>{const g=c.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.3,'rgba(255,255,255,.4)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,128,128)});
// ---- food. each returns a group about .6 wide
export const burger=(s=1,cheese)=>{const g=new T.Group();add(g,G.cyl(.33,.3,.13),'#d98b3f',0,-.17,0,O);add(g,G.cyl(.36,.36,.09),'#5b2e1c',0,-.06,0,O);if(cheese)add(g,G.box(.6,.03,.6,.01),'#ffc83a',0,0,0,{...O,r:[0,.78,0]});add(g,G.cyl(.35,.35,.05),'#e0412f',0,.02,0,O);add(g,G.cyl(.4,.37,.05),'#6cc04a',0,.065,0,O);const b=add(g,G.ball(.35,.24,.35),'#e39a48',0,.1,0,{rough:.4,clear:.5});b.geometry=new T.SphereGeometry(1,32,16,0,TAU,0,PI/2);b.scale.set(.35,.25,.35);
 for(let i=0;i<9;i++){const a=i*2.4,r=.09+.02*i;add(g,G.ball(.02,.012,.03),'#fff0cf',sin(a)*r,.1+.25*Math.sqrt(1-(r/.35)**2),Math.cos(a)*r,NS)}g.scale.setScalar(s);return g};
export const fries=()=>{const g=new T.Group();add(g,G.box(.46,.42,.24,.05),'#e0282e',0,-.12,0,O);add(g,G.ball(.1,.1,.02),'#ffd23c',0,-.1,.12,NS);const r=rng(3);for(let i=0;i<14;i++)add(g,G.box(.06,.42,.06,.012),i%3?'#ffcf4a':'#f2b431',-.18+(i%7)*.06,.14+r()*.12,-.05+(i>6?.08:0),{...O,r:[0,0,(r()-.5)*.25]});return g};
export const peas=()=>{const g=new T.Group();add(g,G.ball(.4,.13,.1),'#4c9b3a',0,-.02,-.05,O);for(let i=0;i<5;i++)add(g,G.ball(.085,.085,.085),'#86d65a',-.24+i*.12,.03-Math.abs(i-2)*.012,.05,{rough:.4,clear:.6});return g};
export const shake=c=>{const g=new T.Group();add(g,G.cyl(.17,.12,.42),c,0,-.08,0,O);add(g,G.ball(.17,.14,.17),'#fff6ee',0,.16,0,O);add(g,G.cyl(.022,.022,.36),'#e0282e',.05,.34,0,{...O,r:[0,0,-.25]});add(g,G.ball(.045,.045,.045),'#d9262e',-.05,.31,.04,{rough:.2,clear:1});return g};
export const cheese=()=>{const g=new T.Group();const s=new T.Shape();s.moveTo(-.28,-.13);s.lineTo(.3,-.13);s.lineTo(-.28,.17);add(g,new T.ExtrudeGeometry(s,{depth:.2,bevelSize:.015,bevelThickness:.015}),'#ffc83a',0,0,-.1,O);for(const[x,y,r]of[[-.16,-.02,.05],[-.02,-.07,.035],[-.2,-.09,.03]])add(g,G.ball(r,r,.02),'#e09a1c',x,y,.12,NS);return g};
export const napkins=()=>{const g=new T.Group();for(let i=0;i<5;i++)add(g,G.box(.44,.035,.4,.012),i%2?'#eef1f7':'#ffffff',0,-.08+i*.045,0,{...O,r:[0,(i%3-1)*.14,0]});return g};
export const cross=()=>{const g=new T.Group();for(const a of[-1,1])add(g,G.box(.85,.13,.05,.03),basic('#ff2a2a'),0,0,.24,{...NS,r:[0,0,a*.75]});return g};
// ---- side of the car: open(0..1) slides the window down
function side(){const g=ch.side=new T.Group();S.add(g);const B='#171925',K={rough:.4,clear:.5};
 add(g,G.box(5.6,1.2,.24,.1),B,0,.8,0,K);add(g,G.box(5.6,.1,.3,.04),'#aebccf',0,1.4,.01,K);add(g,G.box(5.6,.09,.28,.03),'#aebccf',0,.4,.02,K);add(g,G.box(5.7,.34,2.6,.12),B,0,3.06,-1.15,K);for(const s of[-1,1]){add(g,G.box(.22,1.7,.22,.06),B,s*1.42,2.18,-.02,K);add(g,G.box(1.4,1.5,.05,.02),'#22304a',s*2.2,2.15,-.04,{rough:.2,clear:1});add(g,G.cyl(.56,.56,.3),'#101019',s*2.65,.5,.02,{...O,r:[PI/2,0,0]});add(g,G.cyl(.4,.4,.05),'#c4d0e0',s*2.65,.5,.18,{...K,r:[PI/2,0,0]})}
 add(g,G.box(.42,.07,.09,.03),'#dfe6f2',-.95,1.18,.14,K);add(g,G.box(.03,1.1,.02,.005),'#0a0b12',-1.42,.8,.122,NS);add(g,G.box(.03,1.1,.02,.005),'#0a0b12',1.42,.8,.122,NS);
 add(g,G.box(5.4,3,.1,.02),'#262a44',0,1.7,-2.45,O);for(const x of[-.62,.5])add(g,G.box(1.0,1.5,.26,.12),'#ead9bd',x,1.75,-1.95,O);
 ch.glass=add(g,new T.PlaneGeometry(2.72,1.52),new T.MeshPhysicalMaterial({color:'#0d1424',roughness:.12,clearcoat:1,transparent:true,opacity:.97,envMapIntensity:.7}),0,2.14,-.05,NS);for(const[x,w]of[[-.55,.1],[-.35,.035]])add(ch.glass,new T.PlaneGeometry(w,1.35),basic('#7f97bd',{transparent:true,opacity:.28}),x,0,.01,{...NS,r:[0,0,-.35]});hide.push('side')}
export const window_=o=>{ch.glass.position.y=2.14-1.5*o;ch.glass.visible=o<.98};
// ---- order box with a face made of lamps
function box(){const g=ch.box=new T.Group();S.add(g);const h=ch.boxH=new T.Group();g.add(h);h.position.y=1.95;
 add(g,G.cyl(.09,.11,1.3),'#c9ccd6',0,.62,0,O);add(g,G.cyl(.36,.42,.16),'#8d93a6',0,.06,0,O);
 add(h,G.box(1.34,1.62,.5,.16),'#d9262e',0,0,0,{rough:.4,clear:.5});add(h,G.box(1.4,.36,.56,.12),'#ffcb3a',0,.82,0,O);pic(h,1.2,.26,sign(600,130,c=>{c.fillStyle='#ffcb3a';c.fillRect(0,0,600,130);c.fillStyle='#8a1016';c.font='900 84px Arch';c.fillText('ORDER HERE',300,70,560)}),0,.82,.285);
 add(h,G.box(1.14,1.14,.06,.1),'#1a1420',0,-.12,.24,O);
 ch.eyes=[-1,1].map(s=>{const e=new T.Group();h.add(e);e.position.set(s*.29,.17,.28);add(e,G.ball(.17,.17,.05),basic('#ffe9a8'),0,0,0,NS);const p=add(e,G.ball(.07,.085,.03),'#1a1420',0,0,.045,NS);const l=add(e,G.box(.44,.2,.05,.03),'#1a1420',0,.2,.055,NS);return{e,p,l,s}});
 ch.bars=[];for(let i=0;i<11;i++)ch.bars.push(add(h,G.box(.06,.1,.04,.018),basic('#ff5a4a'),(i-5)*.09,-.36,.285,NS));
 add(h,G.cyl(.02,.02,.4),'#c9ccd6',.42,1.15,0,O);ch.boxL=add(h,G.ball(.075,.075,.075),basic('#ff3b30'),.42,1.38,0,NS);ch.boxG=glow(h,.9,'#ff5a40',.42,1.38,.1,.8);hide.push('box')}
// e voice level 0..1, o:{look:[x,y], lid 0..1 (attitude), tilt, hop}
export const talkBox=(x,z,ry,t,e,o={})=>{ch.box.visible=true;ch.box.position.set(x,0,z);ch.box.rotation.y=ry;const k=o.look||[0,0],b=(t%2.3)<.1?1:0;ch.boxH.rotation.set(.04*e,0,(o.tilt||0)+.05*e*sin(t*13));ch.boxH.position.y=1.95+.07*e+(o.hop||0);ch.boxH.scale.set(1+.03*e,1-.03*e,1);
 for(const q of ch.eyes){q.p.position.set(k[0]*.07,k[1]*.07,.045);q.l.position.y=lerp(.27,.0,b)-(o.lid||0)*.13;q.l.rotation.z=q.s*(o.lid||0)*.42;}
 ch.bars.forEach((m,i)=>{const w=1-Math.abs(i-5)/7,v=e<.1?.0:e*w*(.55+.45*sin(t*31+i*1.9));m.scale.y=1+Math.max(0,v)*3.4});const on=e>.1||sin(t*6)>0;ch.boxL.material.color.set(on?'#ff3b30':'#5a1014');ch.boxG.visible=on};
// ---- drive-through
function drive(){const g=sets.drive=new T.Group();add(g,new T.PlaneGeometry(80,60),'#7c8294',0,0,-8,{r:[-PI/2,0,0],cast:false});add(g,new T.PlaneGeometry(60,14),'#6fb457',0,-.01,-17,{r:[-PI/2,0,0],cast:false});
 for(const z of[2.6,-1.6])add(g,new T.PlaneGeometry(40,.12),'#ffd23c',0,.006,z,{r:[-PI/2,0,0],...NS});add(g,G.box(14,.22,1.4,.08),'#d8cfc2',0,.1,-2.9,O);
 const W=-3.7;add(g,G.box(11,4.2,2,.12),'#f6e6c8',0,2.1,W-1,O);add(g,G.box(11.1,.9,2.1,.06),'#a8202a',0,.45,W-1,O);add(g,G.box(11.5,.55,2.5,.1),'#d9262e',0,4.3,W-1,O);add(g,G.box(11.52,.12,2.52,.04),'#ffcb3a',0,4.04,W-1,O);
 for(const x of[-3.1,2.9]){add(g,G.box(2.3,1.7,.12,.05),'#7a4a2c',x,2.2,W+.03,O);add(g,new T.PlaneGeometry(2.05,1.45),basic('#ffe2a0'),x,2.2,W+.1,NS);add(g,new T.PlaneGeometry(.07,1.45),'#7a4a2c',x,2.2,W+.11,NS);for(let i=0;i<8;i++)add(g,G.box(.34,.12,.9,.05),i%2?'#fff6ee':'#e0282e',x-1.2+i*.343,3.2,W+.42,{...O,r:[.5,0,0]})}
 // menu board on the wall between the windows
 add(g,G.box(2.3,1.9,.14,.06),'#2a2430',0,2.35,W+.05,O);const it=[['BIG ONE','5'],['FRIES','2'],['SHAKE','3'],['PEAS??','1']];pic(g,2.1,1.7,ctex(700,566,c=>{c.fillStyle='#fff3d8';c.fillRect(0,0,700,566);c.fillStyle='#d9262e';c.fillRect(0,0,700,120);c.fillStyle='#fff';c.font='900 84px Arch';c.textAlign='center';c.fillText('MENU',350,92);it.forEach(([a,b],i)=>{c.fillStyle='#3a2320';c.font='800 62px Arch';c.textAlign='left';c.fillText(a,50,210+i*98);c.textAlign='right';c.fillStyle='#d9262e';c.fillText('$'+b,650,210+i*98)})}),0,2.35,W+.13);
 // roof sign with a giant burger
 add(g,G.box(3.6,.95,.3,.1),'#ffcb3a',0,5.05,W-.2,O);pic(g,3.4,.78,sign(1100,252,c=>{c.fillStyle='#ffcb3a';c.fillRect(0,0,1100,252);c.fillStyle='#b5161e';c.font='900 170px Arch';c.fillText('BURGERS',550,136,1040)}),0,5.05,W-.04);
 const b=ch.bigB=burger(4.2,1);b.position.set(0,6.75,W-.6);b.rotation.x=.16;g.add(b);
 for(const s of[-1,1]){add(g,G.cyl(.16,.2,1.5),'#7a4a2c',s*6.6,.75,W+.2,O);add(g,G.ball(1.1,1.2,1.1),'#4c9b3a',s*6.6,2.3,W+.2,O)}
 // score board used in the battle
 const sb=ch.score=new T.Group();g.add(sb);sb.position.set(0,4.35,-1.75);add(sb,G.box(3.5,1.5,.24,.1),'#14121c',0,0,0,O);ch.sT=[0,1].map(n=>ctex(1000,410,c=>{c.fillStyle='#0b0a12';c.fillRect(0,0,1000,410);c.font='900 92px Arch';c.textBaseline='middle';[['DRIVE-THRU',n,'#ff5a4a'],['EMINEM',0,'#54d9fb']].forEach(([a,b,k],i)=>{const y=110+i*190;c.fillStyle=k;c.textAlign='left';c.fillText(a,50,y,640);c.textAlign='right';c.font='900 150px Arch';c.fillStyle=n&&!i?'#ffe03a':'#fff';c.fillText(b,940,y+6);c.font='900 92px Arch'})}));ch.sP=pic(sb,3.3,1.35,ch.sT[0],0,0,.13);for(const s of[-1,1])add(sb,G.cyl(.05,.05,4),'#8d93a6',s*1.6,-2.3,-.05,O);hide.push('score')}
LET.drive=()=>{S.background=S.userData.sky;light('#fff0d8',2.5,[-4,6.5,7],'#f4ecff','#a08a90',1.05,'#9db4ff',1);Object.assign(ch.sh||{},{})};
// ---- roller coaster. set 'coaster' = far view, set 'ride' = locked to the train
const PT=[[-9,1,-3],[-6.5,1.2,-1],[-4.4,4.2,0],[-3,7.6,0],[-1.6,8.3,0],[-.4,6.2,.2],[.4,2.3,.6],[1.9,1.0,.9],[3.3,2.6,.6],[3.4,5.2,.1],[2.1,6.4,-.4],[.8,5.2,-.8],[1.0,2.8,-1.2],[2.6,1.3,-1.6],[5,1.1,-2],[9,1.2,-3]];
function train(p,s=1){const g=new T.Group();p.add(g);g.scale.setScalar(s);return g}
function coaster(){const g=sets.coaster=new T.Group();add(g,new T.PlaneGeometry(120,80),basic('#86c46a'),0,0,-20,{r:[-PI/2,0,0],...NS});const cv=ch.cv=new T.CatmullRomCurve3(PT.map(p=>V(...p)));
 for(const s of[-1,1]){const P=[];for(let i=0;i<=160;i++){const u=i/160,p=cv.getPoint(u);P.push(p.add(V(0,0,s*.2)))}add(g,new T.TubeGeometry(new T.CatmullRomCurve3(P),260,.07,8),'#e0282e',0,0,0,O)}
 for(let i=2;i<90;i++){const p=cv.getPoint(i/90);add(g,G.box(.08,.08,.5,.02),'#fff1d8',p.x,p.y,p.z,O);if(i%4==0&&p.y>1.3)add(g,G.cyl(.07,.07,p.y),'#f4f1f7',p.x,p.y/2,p.z-.45,O)}
 ch.minis=[0,1,2].map(i=>{const m=new T.Group();g.add(m);add(m,G.box(.8,.4,.62,.12),i?'#ffcb3a':'#2f7fe8',0,.3,0,O);for(const s of[-1,1]){add(m,G.ball(.17,.18,.17),['#b07452','#8a5638','#d99a6c'][i],0,.72,s*.17,O);add(m,G.ball(.18,.12,.18),i?HAIRc[i]:s>0?'#f3d56a':'#1e151a',0,.82,s*.17,O);for(const q of[-1,1])if(!(i==0&&s>0))add(m,G.cap(.035,.26),['#1650b6','#6a35a8','#e8b52e'][i],q*.12,.95,s*.17,{...O,r:[0,0,-q*.3]})}return m});
 // park behind it
 for(const[x,h,c]of[[-6,2.4,'#6a7fd8'],[5.8,3,'#e88ab8'],[-3,1.6,'#f0c04a'],[3.2,1.7,'#58b7a6']]){add(g,G.cyl(.9,.9,h),'#fff1e0',x,h/2,-7,O);add(g,new T.ConeGeometry(1.3,1.5,20),c,x,h+.7,-7,O)}
 const w=ch.ferris=new T.Group();g.add(w);w.position.set(-4.6,5.2,-11);add(w,G.ring(3.6,.09),'#fff',0,0,0,O);for(let i=0;i<10;i++){const a=i/10*TAU;add(w,G.cyl(.04,.04,3.6),'#fff',sin(a)*1.8,Math.cos(a)*1.8,0,{...O,r:[0,0,-a]});add(w,G.ball(.36,.36,.36),['#ff5a6a','#ffd23c','#54c8fb','#7ad66a'][i%4],sin(a)*3.6,Math.cos(a)*3.6,0,O)}
 clouds(g,-24,6,1.6);
 const r=sets.ride=new T.Group(),tr=ch.tr=new T.Group();r.add(tr);
 add(tr,G.box(2.9,.95,.9,.28),'#2f7fe8',0,.62,1.0,{rough:.35,clear:.7});add(tr,G.box(2.94,.16,.94,.07),'#ffcb3a',0,.72,1.0,O);add(tr,G.box(2.6,.3,.5,.14),'#1f5fc0',0,.2,1.35,O);for(const s of[-1,1]){add(tr,G.ball(.15,.15,.08),basic('#fff6cc'),s*1.02,.42,1.42,NS);add(tr,G.box(.22,1.3,1.6,.1),'#2f7fe8',s*1.42,.75,.3,{rough:.35,clear:.7})}
 add(tr,G.ball(.24,.24,.1),'#ffcb3a',0,.85,1.45,O);pic(tr,.34,.34,sign(128,128,c=>{c.fillStyle='#e0282e';c.font='900 120px Arch';c.fillText('1',64,72)}),0,.85,1.56,{});tr.children.at(-1).material.transparent=true;
 add(tr,G.tube([[-1.15,.95,.45],[-1.1,1.24,.62],[0,1.28,.66],[1.1,1.24,.62],[1.15,.95,.45]],.07),'#20243a',0,0,0,O);
 add(tr,G.box(2.7,1.5,.24,.12),'#1f5fc0',0,1.0,-.62,O);add(tr,G.box(3,1.25,.4,.2),'#ffcb3a',0,1.75,-1.1,O);add(tr,G.box(2.7,1.7,.24,.12),'#d99a1c',0,2.3,-2.35,O);
 const wd=ch.wd=new T.Group();r.add(wd);ch.ties=[];for(const s of[-1,1])add(wd,G.tube([[s*.75,-.2,3],[s*.75,-.1,-3],[s*.75,2.0,-12],[s*.75,7.4,-24]],.12),'#e0282e',0,0,0,O);
 for(let i=0;i<14;i++)ch.ties.push(add(wd,G.box(1.9,.14,.2,.04),'#fff1d8',0,0,0,O));ch.pil=[];for(let i=0;i<6;i++)ch.pil.push(add(wd,G.cyl(.16,.16,30),'#f4f1f7',0,0,0,O));ch.cl=new T.Group();r.add(ch.cl);clouds(ch.cl,-30,5,2.2)}
const HAIRc=['#1e151a','#1e151a','#8a3a1a'];
function clouds(p,z,y,s){const r=rng(12);for(let i=0;i<7;i++){const c=new T.Group();p.add(c);c.position.set((i-3)*5.5+r()*2,y+r()*9,z-r()*6);for(let j=0;j<5;j++)add(c,G.ball(s*(.5+.4*r()),s*(.4+.2*r()),s*.5),basic(j%2?'#ffffff':'#eef4ff'),(j-2)*s*.55,r()*s*.3,r()*.2,NS)}}
// v = speed, p = steepness of the track behind (0 flat .. 1 falling)
export const ride=(q,v,p)=>{const y=z=>-.12+Math.max(0,(-z-3)/21)**1.6*7.5;ch.ties.forEach((m,i)=>{const z=3-((i*2+q*v)%28);m.position.set(0,y(z)-.06,z);m.rotation.x=z<-3?.42:0});ch.pil.forEach((m,i)=>{const z=-6-((i*6+q*v)%36);m.position.set(i%2?2.7:-2.7,-10,z)});ch.wd.rotation.x=p;ch.wd.position.y=-.1;ch.cl.position.y=-3+((q*v*.22)%5)};
LET.coaster=LET.ride=()=>{S.background=S.userData.day;light('#fff2dc',2.6,[-4,7,7],'#eaf4ff','#9a92b8',1.15,'#9db4ff',1)};
// ---- night street
function night(){const g=sets.night=new T.Group();add(g,new T.PlaneGeometry(80,60),'#3c4668',0,0,-8,{r:[-PI/2,0,0],cast:false});add(g,new T.PlaneGeometry(40,3.4),'#6b7597',0,.01,-1.9,{r:[-PI/2,0,0],cast:false});add(g,G.box(40,.16,.24,.05),'#8993b5',0,.05,-.2,O);add(g,new T.PlaneGeometry(40,6),'#2f5a4c',0,.012,-6.4,{r:[-PI/2,0,0],cast:false});add(g,new T.PlaneGeometry(1.5,6),'#7d86a6',-1.1,.02,-6.4,{r:[-PI/2,0,0],...NS});
 const st=[],r=rng(21);pic(g,90,50,ctex(1800,1000,c=>{const q=c.createLinearGradient(0,0,0,1000);q.addColorStop(0,'#0d1236');q.addColorStop(.6,'#232c66');q.addColorStop(1,'#4a4a8c');c.fillStyle=q;c.fillRect(0,0,1800,1000);c.fillStyle='#fff';for(let i=0;i<260;i++){c.globalAlpha=.3+.7*r();c.beginPath();c.arc(r()*1800,r()*760,1+r()*1.8,0,7);c.fill()}}),0,14,-34);
 add(g,G.ball(1.5,1.5,.2),basic('#fdf3cf'),4.6,13.4,-30,NS);glow(g,7,'#ffe9b0',4.6,13.4,-29.6,.55);
 const Z=-9.2;for(const[x,c]of[[-9.6,'#6d6a9c'],[-1.1,'#8a7aa8'],[7.4,'#6f7fae']]){const h=new T.Group();g.add(h);h.position.set(x,0,Z);add(h,G.box(6.6,4,3,.08),c,0,2,-1.4,O);const s=new T.Shape();s.moveTo(-3.8,0);s.lineTo(3.8,0);s.lineTo(0,2.5);add(h,new T.ExtrudeGeometry(s,{depth:3.6,bevelEnabled:false}),'#2f2d55',0,4,-3,O);add(h,G.box(1.15,2.1,.12,.05),'#8a3a3a',0,1.05,.14,O);add(h,G.ball(.06,.06,.06),'#ffcf5a',.4,1.0,.24,O);for(const q of[-1,1]){add(h,G.box(1.5,1.3,.1,.04),'#e9e4f4',q*2,2.1,.12,O);add(h,new T.PlaneGeometry(1.25,1.05),basic(x==-1.1||q>0?'#ffd98a':'#3a3f6c'),q*2,2.1,.19,NS);add(h,new T.PlaneGeometry(.07,1.05),'#e9e4f4',q*2,2.1,.2,NS)}add(h,G.ball(.11,.14,.11),basic('#ffe9ae'),0,2.5,.3,NS);glow(h,2.2,'#ffca6a',0,2.5,.45,.7)}
 for(const x of[2.7])for(const z of[-3.2]){add(g,G.cyl(.07,.1,4.6),'#20243f',x,2.3,z,O);add(g,G.box(.9,.12,.24,.05),'#20243f',x-.35,4.6,z,O);add(g,G.ball(.2,.1,.12),basic('#fff0c0'),x-.65,4.5,z,NS);glow(g,3.4,'#ffdf9a',x-.65,4.45,z+.15,.8)}}
LET.night=()=>{S.background=S.userData.navy;light('#ffe2b8',1.75,[-3,6,6],'#aab4f0','#4a4a80',1.05,'#7f9dff',1.5)};
export function setsEm(){drive();coaster();night();side();box();
 // copy of the big car with its nose at the group's origin
 const c=ch.car2=ch.car.clone(true);c.children.filter(m=>m.isMesh&&m.material.transparent).forEach(m=>m.position.y=.03);S.add(c);c.visible=false;hide.push('car2');for(const s of[-1,1])glow(c,1.5,'#bfe8ff',s*1.12,1.235,.2,.6).userData.hl=1;ch.hl=c.children.filter(m=>m.userData.hl);
 // wheel in front of the driver + a small rain cloud, both inside the car
 const w=ch.sw=new T.Group();sets.carback.add(w);w.position.set(.6,.92,.8);w.rotation.x=.45;const wi=ch.swI=new T.Group();w.add(wi);add(wi,G.ring(.4,.055),'#15161f',0,0,0,O);for(const a of[0,2.1,4.2])add(wi,G.cap(.035,.3),'#c9ccd6',sin(a)*.2,-Math.cos(a)*.2,0,{r:[0,0,a],...O});add(wi,G.cyl(.12,.12,.08),'#e6a836',0,0,.0,{r:[PI/2,0,0]});
 const n=ch.rain=new T.Group();sets.carback.add(n);for(const[x,y,r]of[[-.34,0,.22],[-.1,.1,.29],[.17,.07,.26],[.38,-.02,.2]])add(n,G.ball(r,r*.85,r*.8),'#8d97b4',x,y,0,O);ch.drops=[];for(let i=0;i<12;i++)ch.drops.push(add(n,G.cap(.013,.09),basic('#8fd0ff'),-.4+i*.073,0,.1+(i%3)*.12,NS));hide.push('rain','sw')}
export const rainAt=(x,y,z,t,k)=>{ch.rain.visible=k>.02;ch.rain.position.set(x,y+(1-k)*.5,z);ch.rain.scale.setScalar(Math.max(.01,k));ch.drops.forEach((m,i)=>{m.position.y=-.2-((t*1.7+i*.37)%1)*.62})};
