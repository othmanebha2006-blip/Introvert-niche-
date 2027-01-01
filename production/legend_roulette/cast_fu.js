// cast_fu.js : people of the Future episode: him (wide hat, big dark glasses, long locks, a face that never moves) and the sound engineer who never goes home
import * as T from 'three';import {G,add} from './kit.js';import {mk,curlyTop,beard,headZ,phones} from './cast_rap.js';
import {rHair,ears,cuff,rChain,strand,PXU as U,PXH as HP,GO,BK} from './cast_reel.js';
const O={rough:.6},NS={cast:false,recv:false};
// pose extra: shade 0..1 slides the glasses down the nose
export const FUT=(o={})=>{let gl;const TIP='#b9793c',HT='#15131b',c=mk({skin:'#6b4032',nose:'#82503f',hair:BK,browR:.036,top:'#e9dcc4',legs:'#23263a',shoes:'#ffffff',w:.84,...o,build({H,up,L}){rHair(H,BK);
  for(const s of[-1,1])[[98,40,.25,14],[112,46,.13,15],[120,42,-.01,16],[116,44,-.15,16],[102,46,-.29,16],[74,48,-.41,16],[36,50,-.47,16]].forEach(([x,y,z,r],i)=>{const e=-168-14*(i%2);strand(H,[[s*x,y,z],[s*(x+12),-40,z+.03],[s*(x+12),-110,z+.05],[s*(x+8),-140,z+.06]],r,BK);strand(H,[[s*(x+8),-138,z+.06],[s*(x+4),e,z+.07]],r-1,TIP);if(i%2)add(H,G.cyl((r+2)*U,(r+2)*U,.05),GO,s*(x+11)*U,-96*HP,z+.045,{rough:.35})});
  // hat: wide flat brim, tall crown with a pinch, pale band
  const h=new T.Group();H.add(h);h.position.set(0,82*HP,-.02);h.rotation.set(-.07,0,.03);add(h,G.cyl(.98,.98,.05,64),HT,0,0,0,O);add(h,G.ring(.97,.035),HT,0,.005,0,{...O,r:[Math.PI/2,0,0]});add(h,G.cyl(.5,.58,.5,48),HT,0,.26,0,O);add(h,G.ball(.5,.12,.5),HT,0,.5,0,O);add(h,G.cyl(.575,.59,.12,48),'#c9a25a',0,.08,0,{rough:.4});
  gl=new T.Group();H.add(gl);for(const s of[-1,1]){const q=new T.Group();gl.add(q);q.position.set(s*52*U,3*HP,.535);q.rotation.y=s*.2;add(q,G.box(98*U,76*U,.06,.1),'#0c0b12',0,0,0,{rough:.25,clear:1});add(q,G.box(82*U,60*U,.07,.09),'#241a2c',0,0,.006,{rough:.08,clear:1});for(const[x,w]of[[-.07,.022],[-.02,.01]])add(q,G.box(w,.16,.01,.004),'#d9dcea',x,.03,.046,{...NS,flat:1,r:[0,0,-.6]});add(gl,G.tube([[s*.46,.05,.44],[s*.54,.05,.3],[s*.58,.05,.1]],.024),'#0c0b12',0,0,0,O)}
  add(gl,G.box(22*U,9*U,.05,.01),GO,0,8*HP,.575,{rough:.3});
  // thin beard on the chin
  add(H,G.ball(.12,.075,.07),BK,0,-.42,.36,O);for(const s of[-1,1])add(H,G.cap(.022,.1),BK,s*.055,-.155,headZ(H,.06,-.155)+.005,{...O,r:[0,0,s*1.35]});
  ears(H,'#eef3fb',9);cuff(L,GO);rChain(up,GO,{y:112,r:26});
  // open coat: dark shirt in the middle
  add(up,G.box(.3,.62,.03,.01),'#1c1a26',0,.36,.262,O)}}),p0=c.pose;
 c.pose=(p={})=>{p0.call(c,{mouth:'flat',mouthW:.85,brow:0,browUp:-.1,...p});const s=p.shade||0;gl.position.set(0,-.19*s,.09*s);gl.rotation.x=.2*s;return c};return c};
// pose extra: old = long beard
export const ENG=()=>{let lb;const c=mk({skin:'#f1d3bf',nose:'#e0a48c',hair:'#6b4a34',browR:.036,top:'#8a93a8',legs:'#454b63',shoes:'#d9d4c8',w:.8,build({H,up}){curlyTop(H,'#6b4a34',{seed:7});beard(H,'#6b4a34','#f1d3bf',{});
  for(const s of[-1,1]){add(H,G.ball(.13,.04,.02),'#b58fa6',s*.2,-.135,headZ(H,.2,-.135)+.004,{...O,...NS});}
  lb=new T.Group();H.add(lb);for(const[x,y,r]of[[0,-.66,.27],[-.17,-.56,.2],[.17,-.56,.2],[0,-.9,.2],[.02,-1.08,.12]])add(lb,G.ball(r,r*1.1,r*.7),'#6b4a34',x,y,.28,O);
  const ph=new T.Group();H.add(ph);phones(ph);add(up,G.box(.3,.14,.02,.01),'#ffd23c',-.16,.45,.272,O);add(up,G.ball(.1,.07,.01),'#8a5a38',.14,.2,.272,{...O,...NS})}}),p0=c.pose;
 c.pose=(p={})=>{p0.call(c,{mouth:'flat',mouthW:.8,blink:.42,brow:-.5,browUp:.1,...p});lb.visible=!!p.old;return c};return c};
