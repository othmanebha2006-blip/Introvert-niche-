// sets_fc.js : your front porch with a giant cake, the shop, the party room, exit sign, screens, long paper receipt
import {S,ch,T,G,V,add,ctex,plane,PI,TAU,sin,cl,lerp,ss,LET,light,hide,sets,rng} from './core.js';import {HORSE} from './cast_fc.js';
const NS={cast:false,recv:false},O={rough:.6},SH={rough:.3,clear:.7},cos=Math.cos,basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
const grp=(p,x=0,y=0,z=0)=>{const g=new T.Group();p.add(g);g.position.set(x,y,z);return g},pic=(p,w,h,t,x,y,z,o={})=>add(p,new T.PlaneGeometry(w,h),basic('#fff',{map:t,...(o.m||{})}),x,y,z,{...NS,...o});
export const txt=(w,h,bg,L,o={})=>ctex(w,h,c=>{if(bg){c.fillStyle=bg;c.fillRect(0,0,w,h)}o.pre?.(c);c.textBaseline='middle';for(const[s,x,y,z,col,al='center',mw]of L){c.fillStyle=col;c.textAlign=al;c.font=`900 ${z}px Arch`;c.fillText(s,x,y,mw||w*.94)}});
const balloon=(p,c,x,y,z,s=1)=>{const g=grp(p,x,y,z);add(g,G.ball(.34*s,.42*s,.34*s),c,0,0,0,{rough:.2,clear:1});add(g,G.ball(.05*s,.05*s,.05*s),c,0,-.43*s,0,O);add(g,G.cyl(.008,.008,1.5),'#ffffff',0,-.45*s-.75,0,NS);return g};
const BC=['#ff4a5a','#ffd23c','#54c8fb','#7ad66a','#ff8fd0','#a67cff'];
const gift=(p,c,r,x,y,z,s)=>{const g=grp(p,x,y,z);add(g,G.box(s,s,s,.05),c,0,s/2,0,O);add(g,G.box(s*.18,s*1.02,s*1.03,.02),r,0,s/2,0,O);add(g,G.box(s*1.03,s*1.02,s*.18,.02),r,0,s/2,0,O);for(const e of[-1,1])add(g,G.ball(s*.2,s*.12,s*.1),r,e*s*.18,s*1.08,0,{...O,r:[0,0,e*.4]});return g};
// ---- front porch
function porch(){const g=sets.porch=new T.Group();add(g,new T.PlaneGeometry(90,60),'#6fb457',0,0,-10,{r:[-PI/2,0,0],cast:false});add(g,new T.PlaneGeometry(4.6,14),'#d9cdb8',.2,.01,3,{r:[-PI/2,0,0],cast:false});add(g,G.box(9,.2,3.2,.05),'#c9b79c',0,.0,-2.2,O);
 add(g,G.box(16,8,.3,.02),'#f0cf94',0,4,-3.6,O);for(let i=0;i<20;i++)add(g,G.box(16,.03,.05,.01),'#d6b277',0,.4+i*.4,-3.43,NS);add(g,G.box(16,.5,1.6,.08),'#8a5a38',0,5.6,-3.0,O);
 for(const s of[-1,1])add(g,G.cyl(.14,.14,5.4),'#fff6e6',s*3.3,2.7,-2.3,O);
 add(g,G.box(1.7,3.1,.16,.05),'#fff6e6',-1.55,1.6,-3.42,O);add(g,new T.PlaneGeometry(1.36,2.8),basic('#5a3420'),-1.55,1.5,-3.32,NS);add(g,new T.PlaneGeometry(1.0,1.2),basic('#8a5430'),-1.55,2.2,-3.315,NS);const d=grp(g,-2.23,1.5,-3.3);d.rotation.y=-1.25;add(d,G.box(1.36,2.8,.1,.04),'#d9343a',.68,0,0,O);add(d,G.ball(.07,.07,.07),'#ffcf5a',1.2,-.1,.1,O);
 add(g,G.box(1.9,1.7,.14,.05),'#fff6e6',1.9,2.5,-3.42,O);add(g,new T.PlaneGeometry(1.6,1.4),basic('#8fd0f2'),1.9,2.5,-3.33,NS);add(g,G.box(.07,1.4,.05,.01),'#fff6e6',1.9,2.5,-3.32,NS);add(g,G.box(1.6,.07,.05,.01),'#fff6e6',1.9,2.5,-3.32,NS);
 for(const[x,z]of[[-3.0,-1.1],[3.0,-1.0]]){add(g,G.cyl(.36,.28,.6),'#c8643c',x,.4,z,O);add(g,G.ball(.55,.6,.5),'#3f9a4c',x,1.05,z,O)}
 // the cake: hollow on top, with a lid that flies off
 const c=ch.cake=grp(g,.55,.1,-1.1);const T3=[[1.32,.95,0,'#ff8fc0','#ffffff'],[1.05,.8,.95,'#fff3e2','#ff5a9a'],[.82,.62,1.75,'#ff8fc0','#ffffff']];
 T3.forEach(([r,h,y,a,b],q)=>{add(c,G.cyl(r,r*1.02,h,56),a,0,y+h/2,0,O);const n=Math.round(r*17);for(let i=0;i<n;i++){const f=i/n*TAU;add(c,G.ball(.14,.13+.09*((i*7)%3),.1),b,sin(f)*r,y+h-.09-.04*((i*7)%3),cos(f)*r,O);if(q<2)add(c,G.ball(.1,.1,.1),i%2?'#ffd23c':'#ff4a5a',sin(f+.1)*(r-.03),y+h+.05,cos(f+.1)*(r-.03),O)}for(let i=0;i<n;i++){const f=i/n*TAU+.1;add(c,G.ball(.1,.1,.1),b,sin(f)*(r+.02),y+.07,cos(f)*(r+.02),O)}});
 for(const[x,y,r]of[[-.62,.5,1.33],[.2,.5,1.33],[.86,.5,1.33],[-.4,1.3,1.06],[.45,1.3,1.06]])add(c,G.ball(.09,.09,.05),BC[(x*10+20|0)%6],x,y,Math.sqrt(r*r-x*x),O);
 const l=ch.lid=grp(c,0,2.4,0);add(l,G.cyl(.84,.84,.12,48),'#ffffff',0,0,0,O);for(let i=0;i<7;i++){const f=i/7*TAU,x=sin(f)*.55,z=cos(f)*.55;add(l,G.cyl(.045,.045,.42),BC[i%6],x,.27,z,O);add(l,G.ball(.05,.09,.05),basic('#ffd23c'),x,.56,z,NS)}
 [[-3.0,3.6,-2.2],[-2.6,4.2,-2.6],[2.7,4.1,-2.2],[3.1,3.5,-2.4],[2.3,4.6,-2.7]].forEach((p,i)=>balloon(g,BC[i],...p,.95))}
LET.porch=()=>{S.background=S.userData.day;light('#fff2dc',2.6,[-4,7,7],'#eaf4ff','#9a92b8',1.15,'#9db4ff',1)};
// ---- the shop
function shop(){const g=sets.shop=new T.Group();add(g,new T.PlaneGeometry(40,30),'#e9e4f2',0,0,-4,{r:[-PI/2,0,0],cast:false});for(let i=-9;i<10;i++){add(g,new T.PlaneGeometry(.03,20),'#cfc6e0',i*1.1,.004,0,{r:[-PI/2,0,0],...NS});add(g,new T.PlaneGeometry(20,.03),'#cfc6e0',0,.004,i*1.1-2,{r:[-PI/2,0,0],...NS})}
 add(g,G.box(18,9,.3,.02),'#46b5c4',0,4.5,-4.2,O);const r=rng(5);for(const x of[-3.7,0,3.7]){add(g,G.box(3.3,3.8,.6,.05),'#f7f1e6',x,1.9,-3.7,O);for(let y=0;y<4;y++){add(g,G.box(3.2,.08,.8,.02),'#d8cbb4',x,.25+y*.9,-3.5,O);for(let i=0;i<6;i++){const h=.35+r()*.35,w=.3+r()*.12;add(g,i%3==1?G.ball(w*.55,h*.5,.2):G.box(w,h,.35,.05),BC[(r()*6)|0],x-1.3+i*.52,.29+y*.9+h/2,-3.35,O)}}}
 for(const s of[-1,1])add(g,G.box(3.6,.1,.1,.02),basic('#fff'),s*2.2,6.2,-3.9,NS);
 pic(g,4.6,1.1,txt(920,220,'#e0282e',[['EVERYTHING STORE',460,116,104,'#fff']]),0,4.75,-3.95);
 // sock stand
 const k=ch.rack=grp(g,-1.45,0,-.6);add(k,G.cyl(.06,.06,2.9),'#8d93a6',0,1.45,0,O);add(k,G.cyl(.4,.45,.1),'#8d93a6',0,.05,0,O);for(const y of[2.6,1.75]){add(k,G.box(1.5,.06,.06,.02),'#8d93a6',0,y,0,O);for(let i=0;i<5;i++)sock(k,BC[(i+(y>2?0:3))%6],-.6+i*.3,y-.05,.08)}pic(k,1.2,.42,txt(480,168,'#ffd23c',[['SOCKS $5',240,90,100,'#1a1220']]),0,3.02,.04);
 const p=ch.tag=grp(g,1.95,0,-1.7);add(p,G.cyl(.05,.05,2.2),'#8d93a6',0,1.1,0,O);pic(p,1.3,.8,txt(520,320,'#ffd23c',[['HORSE',260,100,120,'#1a1220'],['$25,000',260,222,112,'#d9262e']]),0,2.5,.05)}
export const sock=(p,c,x,y,z,s=1)=>{const g=grp(p,x,y,z);g.scale.setScalar(s);add(g,G.box(.17,.42,.1,.05),c,0,-.21,0,O);add(g,G.box(.27,.16,.1,.06),c,.06,-.44,0,O);add(g,G.box(.19,.09,.12,.03),'#fff',0,-.04,0,O);return g};
LET.shop=()=>{S.background=S.userData.sky;light('#fff4e2',2.4,[-4,6.5,7],'#f4f2ff','#a89ab0',1.2,'#9db4ff',1)};
// ---- the party
function party(){const g=sets.party=new T.Group();add(g,new T.PlaneGeometry(40,30),'#b98a5c',0,0,-4,{r:[-PI/2,0,0],cast:false});for(let i=-12;i<13;i++)add(g,new T.PlaneGeometry(.03,20),'#9a6e44',i*.8,.004,0,{r:[-PI/2,0,0],...NS});add(g,G.box(18,9,.3,.02),'#7a55c8',0,4.5,-4.2,O);for(let i=-7;i<8;i+=2)add(g,new T.PlaneGeometry(.6,9),'#8662d6',i*.75,4.5,-4.03,NS);add(g,G.box(18,.3,.1,.03),'#f3efe6',0,.15,-4,O);
 pic(g,5.0,1.0,txt(1000,200,'#ffd23c',[['HAPPY BIRTHDAY!',500,106,118,'#d9262e']]),0,4.3,-3.85,{r:[0,0,-.02]});for(const s of[-1,1])add(g,G.cyl(.012,.012,2),'#fff',s*2.5,5.3,-3.86,NS);
 for(let i=0;i<13;i++){const x=(i-6)*.55,y=5.45-.55*(1-((i%6.5)/3.25-1)**2);add(g,new T.ConeGeometry(.2,.4,3),BC[i%6],x,y,-3.7,{...O,r:[PI,0,0],s:[1,1,.2]})}
 [[-2.7,3.3,-2.6],[-2.2,3.9,-3],[-3.1,4.1,-3.1],[2.7,3.4,-2.6],[2.2,4.0,-3],[3.1,4.2,-3.1],[-1.6,4.9,-3.3],[1.5,5.0,-3.3]].forEach((p,i)=>balloon(g,BC[i%6],...p));
 const q=grp(g,-2.5,0,-2.6);add(q,G.box(1.9,.9,1,.06),'#ffffff',0,.45,0,O);gift(q,'#e0483e','#ffd23c',-.45,.9,0,.6);gift(q,'#54c8fb','#fff',.4,.9,.1,.5);gift(g,'#7ad66a','#ff5a9a',2.6,0,-2.4,.95);gift(g,'#ffd23c','#e0483e',2.3,0,-1.7,.55)}
LET.party=()=>{S.background=S.userData.sky;light('#ffeed2',2.4,[-4,6.5,7],'#f4ecff','#a08aa8',1.15,'#c59bff',1.2)};
// ---- receipt: one paper ribbon that follows a path. fn(s) gives [x,y,z] at arc length s, w = width direction
const RN=160;function paper(){const g=new T.BufferGeometry(),p=new Float32Array((RN+1)*6),uv=new Float32Array((RN+1)*4),ix=[];for(let i=0;i<RN;i++)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2);g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(ix);
 const t=ctex(200,400,c=>{c.fillStyle='#fffdf6';c.fillRect(0,0,200,400);c.fillStyle='#4a4658';c.font='900 26px Arch';c.textBaseline='middle';['CAKE 900','HORSE 25K','HORSE 25K','SOCKS 5','PARTY 8K','HAT 12','HAY 300','BOW 40'].forEach((s,i)=>{const[a,b]=s.split(' ');c.textAlign='left';c.fillText(a,14,26+i*50);c.textAlign='right';c.fillText(b,186,26+i*50)})});t.wrapT=T.RepeatWrapping;
 ch.tape=new T.Mesh(g,new T.MeshStandardMaterial({map:t,side:T.DoubleSide,roughness:.8,emissive:'#fff',emissiveMap:t,emissiveIntensity:.22}));ch.tape.frustumCulled=false;ch.tape.castShadow=true;S.add(ch.tape);hide.push('tape')}
export const tape=(len,fn,wd=[1,0,0],w=.3)=>{const g=ch.tape.geometry,p=g.attributes.position,u=g.attributes.uv;ch.tape.visible=len>.02;for(let i=0;i<=RN;i++){const s=i/RN*len,[x,y,z]=fn(s);for(const e of[0,1]){const k=(e-.5)*w;p.setXYZ(i*2+e,x+wd[0]*k,y+wd[1]*k,z+wd[2]*k);u.setXY(i*2+e,e,(len-s)/.62)}}p.needsUpdate=u.needsUpdate=true;g.computeVertexNormals()};
// down from the hand to the floor, then along the floor in direction d
export const drop=(h,d=[0,1],fl=.03)=>s=>{const H=h.y-fl;if(s<H)return[h.x+.03*sin(s*3),h.y-s,h.z+.05*sin(s*2.4)];const q=s-H;return[h.x+d[0]*q+.1*sin(q*1.7),fl+.05*Math.abs(sin(q*2.6)),h.z+d[1]*q]};
export function setsFc(){porch();shop();party();paper();
 // calendar in the bedroom
 const c=ch.cal=grp(sets.bed,1.5,2.75,-2.96);add(c,G.box(1.5,1.72,.06,.03),'#ffffff',0,0,0,O);pic(c,1.4,1.62,ctex(700,810,x=>{x.fillStyle='#fff';x.fillRect(0,0,700,810);x.fillStyle='#e0282e';x.fillRect(0,0,700,190);x.textAlign='center';x.textBaseline='middle';x.fillStyle='#fff';x.font='900 150px Arch';x.fillText('JUNE',350,104);x.fillStyle='#2a2436';x.font='900 330px Arch';x.fillText('30',350,390);x.strokeStyle='#e0282e';x.lineWidth=20;x.beginPath();x.ellipse(350,388,265,172,-.08,0,7);x.stroke();x.fillStyle='#e0282e';x.font='900 92px Arch';x.fillText('MY BIRTHDAY',350,680,660)}),0,0,.035);add(c,G.cyl(.05,.05,.05),'#e0282e',0,.93,.02,{r:[PI/2,0,0],...O});
 // exit sign and trees passing the rear window of the car
 const e=ch.exit=grp(sets.carback,0,2.85,-1.46);add(e,G.box(1.22,.74,.02,.01),basic('#f4fff6'),0,0,-.004,NS);pic(e,1.14,.66,txt(570,330,'#0f8a45',[['EXIT',185,165,118,'#fff'],['9',450,172,270,'#fff']]),0,0,.012);for(const s of[-1,1])add(e,G.box(.05,1.3,.01,.004),basic('#8d93a6'),s*.42,-.6,-.01,NS);hide.push('exit');
 ch.trees=[];for(let i=0;i<6;i++){const m=grp(sets.carback,0,2.3,-1.47);add(m,G.ball(.24,.32,.005),basic(i%2?'#3f8a5a':'#4c9a62'),0,.2,0,NS);add(m,G.box(.07,.4,.004,.002),basic('#6a4a3a'),0,-.1,-.002,NS);ch.trees.push(m)}
 // giant screen above the stage
 const s=ch.scr=grp(sets.arena,0,3.95,-5.7);add(s,G.box(3.75,2.4,.1,.05),'#15121f',0,0,-.07,NS);ch.scrP=pic(s,3.6,2.2125,null,0,0,.0);hide.push('scr');
 const d=ch.id=grp(S);add(d,G.box(.62,.4,.02,.02),'#cfe2fa',0,0,0,O);add(d,G.box(.6,.07,.02,.004),'#2a2436',0,.1,-.008,O);add(d,G.box(.34,.05,.02,.004),'#9fb8dc',-.1,-.06,-.008,O);ch.idP=pic(d,.6,.375,null,0,0,.013);hide.push('id');
 // the bill he holds up
 const b=ch.bill=grp(S);pic(b,1.0,1.5,ctex(600,900,x=>{x.fillStyle='#fffdf6';x.fillRect(0,0,600,900);x.fillStyle='#1c1826';x.textBaseline='middle';x.textAlign='center';x.font='900 92px Arch';x.fillText('RECEIPT',300,80);[['CAKE','$900'],['SOCKS','$5'],['HORSE','$25,000'],['PARTY','$8,000'],['HORSE 2','$25,000']].forEach(([a,c],i)=>{x.font='900 54px Arch';x.textAlign='left';x.fillText(a,34,190+i*78,320);x.textAlign='right';x.fillText(c,566,190+i*78)});x.fillRect(30,560,540,8);x.font='900 62px Arch';x.textAlign='left';x.fillText('TOTAL',34,625);x.textAlign='right';x.fillText('$58,905',566,625);x.textAlign='center';x.fillStyle='#e0282e';x.fillRect(30,700,540,160);x.fillStyle='#fff';x.font='900 104px Arch';x.fillText('DUE MONDAY',300,784,500)}),0,0,0,{m:{side:T.DoubleSide}});hide.push('bill');
 ch.h1=HORSE();ch.h2=HORSE('#f1e6da','#d8a04a','#8a4fc0');S.add(ch.h1,ch.h2);hide.push('h1','h2');ch.sk=grp(S);sock(ch.sk,'#54c8fb',0,.1,0,1.25);hide.push('sk')}
