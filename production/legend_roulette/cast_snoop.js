// cast_snoop.js : people of the Snoop episode. pose extra for Snoop: shade 0 on .. 1 pulled down to the chest, or {y,z,r} offset
import * as T from 'three';import {G,add} from './kit.js';import {ctex} from './reel.js';
import {mk,onHead,headZ,shell,shades,chain,studs,hood,YOU as YOU0,HR,HAIR,DK,gold} from './cast_rap.js';
const PI=Math.PI,GM={rough:.35,clear:.3};
export const SNOOP=(top='#e9b9dc',dots='#5a3a68',o={})=>{let sg,eyes;const SK='#855341';
 const ch=mk({skin:SK,nose:'#6f3f33',hair:HAIR,browR:.03,top,legs:DK,shoes:'#ffffff',sole:'#d2a040',mouthW:1.15,mouthY:-.3,...o,build({H,up}){
  eyes=H.children.filter(e=>e.isGroup&&e.children.length>1&&Math.abs(e.position.x)>.1&&Math.abs(e.position.y)<.06);
  for(const e of eyes)add(e,new T.SphereGeometry(1,32,14,0,PI*2,0,PI*.4),SK,0,0,0,{s:[.142,.143,.118],r:[.12,0,0],cast:false}); // sleepy upper lids
  shell(H,HAIR,{lo:a=>{const q=Math.abs(a);return q<.7?.36:q<1.35?.36-(q-.7)*.75:-.13-(q-1.35)*.1},th:()=>.055,ed:.06});
  // cornrows running back from the hairline, then the long braids
  for(const x of[-.36,-.18,0,.18,.36]){const P=[];for(let i=0;i<=8;i++){const a=.78+i/8*1.75,q=Math.sqrt(1-(x/.585)**2);P.push([x,Math.sin(a)*.598*q,Math.cos(a)*.552*q])}add(H,G.tube(P,.04),'#2b2027',0,0,0,HR)}
  for(const s of[-1,1])for(const[x,z,n]of[[.575,.16,11],[.61,-.02,12],[.56,-.2,12]]){for(let k=0;k<n;k++){const u=k/(n-1);add(H,G.ball(.075-.02*u,.068,.075-.02*u),k%2?HAIR:'#2b2027',s*(x+.05*Math.sin(u*2.6)),.12-u*(.88),z+.05*u,HR)}add(H,G.cyl(.052,.052,.07),gold,s*(x+.03),-.83,z+.05,GM)}
  // moustache and a small pointed goatee
  const Z=(x,y,k)=>headZ(H,x,y)+k;add(H,G.tube([[-.17,-.222,Z(.17,-.222,.01)],[-.09,-.19,Z(.09,-.19,.016)],[0,-.2,Z(0,-.2,.016)],[.09,-.19,Z(.09,-.19,.016)],[.17,-.222,Z(.17,-.222,.01)]],.019),HAIR,0,0,0,HR);
  add(H,G.ball(.085,.075,.05),HAIR,0,-.475,Z(0,-.45,.02),HR);add(H,G.ball(.045,.07,.04),HAIR,0,-.545,Z(0,-.45,.0),HR);
  sg=new T.Group();sg.userData.surf=H.userData.surf;H.add(sg);shades(sg,'#0b0a12','#15131d',.17,gold);studs(H,gold,.05,GM);
  if(dots){const g=new T.CircleGeometry(.034,18);for(let y=0;y<5;y++)for(let x=0;x<5;x++){const X=(x-2+(y%2?.5:0))*.155;if(Math.abs(X)<.35&&!(Math.abs(X)<.12&&y>1))add(up,g,dots,X,.1+y*.15,.2615,{cast:false})}}
  hood(up,top);chain(up);const p=new T.Group();up.add(p);p.position.set(0,.3,.285);add(p,G.box(.2,.24,.05,.03),gold,0,0,0,GM);add(p,G.box(.13,.17,.02,.02),'#14111a',0,0,.022,{});add(p,G.ball(.035,.035,.02),gold,0,0,.035,GM)}}),pose=ch.pose;
 ch.pose=(p={})=>{pose.call(ch,{browUp:.05,brow:-.05,mouth:'smirk',...p});const s=p.shade||0,q=typeof s=='object'?s:{y:-.72*s,z:.34*Math.sin(Math.min(1,s*1.3)*PI/2),r:.5*s};sg.position.set(q.x||0,q.y,q.z||0);sg.rotation.set(q.r||0,0,q.t||0);for(const c of ch.up.children)c.visible=c==ch.H||!p.ghost;for(const c of ch.H.children)if(!c.isGroup)c.visible=!p.ghost;const on=!!p.ghost||Math.abs(q.y)<.05;for(const e of eyes)e.visible=e.visible&&!on;return ch};return ch};
const T1=['#e9b9dc','#4c9b3a','#1c50c0','#6a35a8','#e8872e','#d9352f','#2a9d9a','#f0c63e','#dfe3ee','#23263a'];
export const COUSINS=T1.map((c,i)=>()=>SNOOP(c,null));
// YOU with an extra hood under the chin for "your hoodie is on backwards"
export const YOU=()=>{const c=YOU0(),g=new T.Group(),b='#1650b6';c.up.add(g);add(g,G.ring(.25,.115),b,0,.8,.13,{r:[PI/2+.28,0,0]});add(g,G.ball(.3,.25,.15),b,0,.62,.29);add(g,G.ball(.2,.13,.06),'#0e3f94',0,.76,.4);
 c.thumbs=[];for(const k of['L','R']){const s=k=='L'?1:-1,t=add(c.L['h'+k],G.cap(.05,.11),'#b07452',s*-.02,.14,.03);t.visible=false;c.thumbs.push(t)}
 const p0=c.pose;c.pose=(p={})=>{g.visible=!!p.back;for(const t of c.thumbs)t.visible=!!p.big;return p0.call(c,p.back?{...p,hood:false}:p)};return c};
export const GUARD=()=>{const c=mk({skin:'#a86a4a',nose:'#94523c',hair:HAIR,top:'#17181f',legs:'#22242e',shoes:'#15151c',w:1.02,browR:.045,build({H,up}){shades(H,'#08080c','#0e0e14',.17);
 const t=ctex(512,160,c=>{c.fillStyle='#17181f';c.fillRect(0,0,512,160);c.fillStyle='#ffd23c';c.font='900 96px Arch';c.textAlign='center';c.textBaseline='middle';c.fillText('SECURITY',256,84,490)});add(up,new T.PlaneGeometry(.82,.256),new T.MeshStandardMaterial({map:t,roughness:.8}),0,.55,.265,{cast:false});
 add(H,G.tube([[.55,-.05,.03],[.6,-.2,.06],[.55,-.42,.05]],.016),'#e8eaf0',0,0,0,{})}}),p=c.pose,E=c.H.children.filter(e=>e.isGroup&&Math.abs(Math.abs(e.position.x)-.219)<.002&&Math.abs(e.position.y-.01)<.002);c.pose=q=>{p.call(c,q);for(const e of E)e.visible=false;return c};return c};
