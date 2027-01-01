// cast_lj.js : people of the Lil Jon episode: him (long locks, white glasses that slide or crack, gold teeth, milk on his lip), the baby, the burger worker, next guest
import * as T from 'three';import {G,add,HX,HY,HZ} from './kit.js';import {mk,curlyTop,headZ,hood,HAIR,DK} from './cast_rap.js';
import {person,rHair,rShell,lerpL,grin,ears,cuff,rChain,onFace,strand,PXU as U,PXH as HP,GO,BK,SG} from './cast_reel.js';
const PI=Math.PI,O={rough:.6},NS={cast:false,recv:false};
// white square glasses on any head. crack lines are switched by .crack
export const glasses=(H,k=1)=>{const g=new T.Group();H.add(g);g.scale.setScalar(k);const cr=new T.Group();
 for(const s of[-1,1]){const q=new T.Group();g.add(q);q.position.set(s*50*U,6*HP,.53);q.rotation.y=s*.2;add(q,G.box(88*U,68*U,.06,.06),'#ffffff',0,0,0,{rough:.3});add(q,G.box(70*U,50*U,.07,.05),'#1a1622',0,0,.006,{rough:.1,clear:1});add(q,G.box(.09,.012,.01,.004),'#c9cbd6',-.05,.03,.045,{flat:1,cast:false,r:[0,0,.8]});
  const c=new T.Group();q.add(c);cr.userData[s]=c;c.visible=false;const L=s>0?[[0,0,.13,.5],[0,0,.15,1.7],[0,0,.12,2.6],[0,0,.15,3.9],[0,0,.14,5.3],[.05,.06,.07,2.0],[-.05,-.05,.06,.2]]:[[-.04,.02,.14,.2],[-.04,.02,.1,1.4],[-.04,.02,.13,2.9],[-.04,.02,.12,4.3],[.03,-.02,.07,1.2]];
  for(const[x,y,l,a]of L)add(c,G.box(l,.011,.008,.003),'#ffffff',x+Math.cos(a)*l/2,y+Math.sin(a)*l/2,.046,{...NS,flat:1,r:[0,0,a]});
  add(g,G.tube([[s*.43,.06,.44],[s*.5,.06,.3],[s*.55,.06,.1]],.022),'#ffffff',0,0,0,{rough:.3})}
 add(g,G.box(20*U,10*U,.05,.01),'#ffffff',0,8*HP,.57,{rough:.3});g.crack=v=>{for(const s of[-1,1])cr.userData[s].visible=!!v};return g};
// him. pose extras: shade 0..1 slides the glasses down, crack, nog = no glasses, milk
export const LJ=(o={})=>{let gl,mk_;const c=mk({skin:'#7a4a3c',nose:'#8f5644',hair:BK,browR:.042,top:'#7a3fd0',legs:'#2a2d3d',shoes:'#ffffff',teeth:'#ffd23c',w:.86,...o,build({H,up,L}){rHair(H,BK);
  for(const s of[-1,1])[[92,44,.27,14],[106,50,.15,16],[116,46,0,17],[112,48,-.14,17],[98,50,-.28,17],[70,52,-.4,17],[34,54,-.46,17]].forEach(([x,y,z,r],i)=>{strand(H,[[s*x,y,z],[s*(x+13),-40,z+.02],[s*(x+10),-120,z+.03],[s*(x+4),-172-8*(i%2),z+.05]],r,BK);add(H,G.cyl((r+2)*U,(r+2)*U,.05),i%2?GO:'#ffffff',s*(x+8)*U,-142*HP,z+.035,{rough:.35})});
  // locks combed back over the top
  for(let i=-5;i<=5;i++){const a=i*.21;strand(H,[.68,.9,1.12,1.34,1.54].map(h=>{const c=Math.cos(h)*.575;return[Math.sin(a)*c/U,Math.sin(h)*.6/HP,Math.cos(a)*c*.98]}),15,BK)}
  for(let i=0;i<5;i++)strand(H,[[-60+i*30,92,.18],[-64+i*32,108,.0],[-60+i*30,90,-.3]],15,BK);
  // short beard under the chin
  add(H,G.ball(.13,.12,.1),BK,0,-.47,.3,O);for(const s of[-1,1])add(H,G.ball(.09,.09,.09),BK,s*.14,-.44,.31,O);
  gl=glasses(H);mk_=new T.Group();H.add(mk_);const P=[];for(let i=0;i<=8;i++){const x=-.15+i*.0375,y=-.168-.03*Math.abs(Math.sin(i*PI/4+PI/2))*0-.022*(x/.15)**2;P.push([x,y,headZ(H,x,y)+.012])}add(mk_,G.tube(P,.03),'#ffffff',0,0,0,{rough:.3});for(const[x,y,r]of[[-.1,-.195,.026],[.07,-.197,.024],[.13,-.2,.02]])add(mk_,G.ball(r,r*1.3,r),'#ffffff',x,y,headZ(H,x,y)+.012,{rough:.3});
  ears(H,'#eef3fb',9);cuff(L,GO);rChain(up,GO,{y:112,r:26});add(up,G.box(.34,.04,.03,.01),'#ffffff',0,.1,.265,O)}}),p0=c.pose;
 c.pose=(p={})=>{p0.call(c,{mouth:'grin',mouthW:1.05,brow:.1,browUp:.5,...p});const s=p.shade||0;gl.visible=!p.nog;gl.position.set(0,-.2*s,.1*s);gl.rotation.x=.2*s;gl.crack(p.crack);mk_.visible=!!p.milk;return c};return c};
// the baby. pose extras: paci, glass
export const BABY=()=>{let pa,g,cu;const c=mk({skin:'#c98a64',nose:'#c86a52',hair:'#3a2420',browR:.024,browL:.07,top:'#f7f2e6',legs:'#f7f2e6',shoes:'#f7f2e6',sole:'#e9e0cf',w:.7,hip:.42,build({H,up}){
  cu=add(H,G.tube([[0,.52,.1],[.05,.66,.12],[.0,.74,.16],[-.08,.7,.2],[-.06,.62,.2]],.035),'#3a2420',0,0,0,O);for(const s of[-1,1]){add(H,G.cap(.02,.1),'#3a2420',s*.07,.545,.12,{...O,r:[.3,0,s*-.7]});add(H,G.ball(.075,.055,.03),'#f08a7a',s*.3,-.16,headZ(H,s*.3,-.16)-.008,{...O,...NS})}
  pa=new T.Group();H.add(pa);pa.position.set(0,-.25,headZ(H,0,-.25));add(pa,G.ball(.13,.085,.035),'#54c8fb',0,0,.02,{rough:.3});add(pa,G.ring(.05,.016),'#ffffff',0,-.03,.065,{rough:.3});
  for(const x of[-.16,.16])add(up,G.ball(.045,.045,.02),'#54c8fb',0,.3+x,.265,O);g=glasses(H)}}),p0=c.pose;c.curl=cu;
 c.pose=(p={})=>{p0.call(c,{mouth:'smile',brow:-.1,browUp:.2,...p});pa.visible=!!p.paci;g.visible=!!p.glass;g.crack(1);return c};return c};
export const WORK=()=>{let cp;const c=mk({skin:'#e8a583',nose:'#dc7a62',hair:'#8a4a2a',browR:.03,top:'#e0282e',legs:DK,shoes:'#fff',w:.78,build({H,up}){curlyTop(H,'#8a4a2a',{seed:4});cp=new T.Group();H.add(cp);add(cp,new T.SphereGeometry(1,32,14,0,PI*2,0,PI/2),'#e0282e',0,.2,0,{s:[.62,.46,.6],...O});add(cp,G.cyl(.34,.34,.05),'#ffd23c',0,.24,.42,{...O,r:[.12,0,0]});
  add(H,G.cap(.02,.3),'#23263a',-.5,-.2,.3,{...O,r:[1.0,0,.5]});add(H,G.ball(.045,.045,.045),'#23263a',-.3,-.33,.44,O);add(H,G.cyl(.13,.13,.07),'#23263a',-.58,0,0,{...O,r:[0,0,PI/2]});add(up,G.box(.42,.5,.04,.03),'#ffd23c',0,.34,.26,O)}}),p0=c.pose;c.pose=(p={})=>{p0.call(c,p);const k=p.fly||0;cp.position.set(-.5*k,1.1*k,-.5*k);cp.rotation.set(-1.4*k,0,.9*k);return c};return c};
// next guest: the widest pants in the world
export const HAMMER=['MC HAMMER',person({skin:'#8a5a48',nose:'#a06a54',hair:BK,browR:.04,top:'#f2bd3c',legs:'#f2bd3c'},({H,up,L,root})=>{rHair(H,BK);add(H,G.box(.84,.3,.76,.12),BK,0,.56,-.02,O);for(const s of[-1,1]){const g=new T.Group();H.add(g);g.position.set(s*48*U,4*HP,.53);g.rotation.y=s*.2;add(g,G.box(76*U,46*U,.05,.06),'#23263a',0,0,0,{rough:.3});add(g,G.box(66*U,36*U,.06,.05),'#3b5f9a',0,0,.006,{rough:.1,clear:1});
   add(root,G.ball(.46,.36,.34),'#f2bd3c',s*.4,.52,0,O);add(root,G.ball(.34,.2,.26),'#e0a82c',s*.34,.3,.02,O);for(let i=0;i<3;i++)add(root,G.cap(.02,.34),'#d99a20',s*(.24+.15*i),.52,.33-.05*i,{...O,...NS,r:[0,0,s*.12*i]})}
  onFace(H,G.box(20*U,8*U,.05,.01),'#23263a',0,6,{z:.08});grin(H,30,15);ears(H,'#eef3fb',8);cuff(L,GO);rChain(up,'#ffffff',{y:112,r:22})},{...SG,brow:.2})];
