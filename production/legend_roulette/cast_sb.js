// cast_sb.js : people of the Soulja Boy episode: him (with a moving mouth), the teacher, YOU in a space suit
import * as T from 'three';import {G,add,HX,HZ} from './kit.js';import {mk,curlyTop,HAIR,HR,DK,chain,onHead,gold,hood} from './cast_rap.js';
import {rHair,lerpL,ears,cuff,rChain,onFace,strand,PXU as U,PXH as HP,SI,GO,BK} from './cast_reel.js';
const PI=Math.PI,SH={rough:.12,clear:1};
// his eyes always stay behind the round glasses, so only mouth, head and hands act
export const SB=(o={})=>{const c=mk({skin:'#7a5149',nose:'#99503f',hair:BK,top:'#fcfcfe',sleeve:'#fdf3c4',legs:DK,shoes:'#ffffff',...o,build({H,up,L}){rHair(H,BK,{k:1.07,p:2.5,line:lerpL([[0,56],[45,50],[72,46],[95,30],[115,-10],[180,-55]])});
 for(const[c,h,y,r]of[['#fdfcf6',46,58,1.1],[GO,3.5,74,1.108],[GO,3.5,42,1.108]])add(H,new T.CylinderGeometry(HX*r,HX*(r-.005),h*HP,48,1,h<9),c,0,y*HP,0,{s:[1,1,HZ/HX*1.02]});
 const g=new T.Group();H.add(g);c0.gl=g;for(const s of[-1,1]){const q=new T.Group();g.add(q);const x=s*47*U,y=-4*HP;q.position.set(x,y,HZ*Math.sqrt(1-(x/HX)**2)+.095);q.rotation.y=s*.2;add(q,G.ring(31*U,3.6*U),GO,0,0,0,{rough:.35});add(q,G.cyl(30*U,30*U,.03,32),'#33343f',0,0,-.006,{r:[PI/2,0,0],...SH});add(q,G.box(16*U,2.6*U,.01,.003),'#dfe6f2',s*2*U,11*U,.016,{r:[0,0,s*.7],flat:1,cast:false});strand(g,[[s*78,1,.36],[s*108,2,.2],[s*117,1,0]],2.8,GO,{rough:.4})}
 onFace(g,G.box(34*U,5*U,.02,.008),GO,0,-1,{z:.11});ears(H,'#c4def0',7);cuff(L,SI);rChain(up)}}),p0=c.pose;
 c.gl=c0.gl;c.pose=(p={})=>{p0.call(c,{mouth:'flat',...p,blink:1,wink:0,brow:0,browUp:-3});return c};return c};const c0={};
export const TEACH=()=>{let tears=[];const HC='#b9bdca',c=mk({skin:'#d9a07e',nose:'#c97a5c',hair:HC,brow:'#8f93a3',browR:.03,top:'#3f8f7c',legs:'#4a3f5c',shoes:'#2b2438',w:.76,build({H,up}){curlyTop(H,HC,{seed:2});add(H,G.ball(.27,.23,.25),HC,0,.72,-.12,HR);add(H,G.ring(.19,.035),'#e0387c',0,.57,-.1,{r:[PI/2,0,0]});
 for(const s of[-1,1]){const g=new T.Group();H.add(g);g.position.set(s*.225,0,HZ*.93+.09);g.rotation.y=s*.25;add(g,G.ring(.175,.018),'#c23a5e',0,0,0,{rough:.35});strand(H,[[s*86,2,.36],[s*112,2,.18],[s*118,1,0]],2.6,'#c23a5e',{rough:.4});
  for(let i=0;i<3;i++){const d=add(H,G.ball(.036,.056,.03),'#7fd0ff',0,0,0,{rough:.1,clear:1});d.visible=false;tears.push([d,s,i])}}add(H,G.box(.1,.02,.02,.008),'#c23a5e',0,.01,HZ+.09,{});
 add(up,G.box(.5,.1,.06,.03),'#f4f1ea',0,.8,.25,{});for(let i=-3;i<4;i++)add(up,G.ball(.032,.032,.032),'#fbf6ee',i*.07,.7-.05*(1-(i/3.5)**2)*1.6,.275,SH)}});
 c.cry=(t,k)=>tears.forEach(([d,s,i])=>{const u=(t*1.15+i/3+(s>0?.17:0))%1,x=s*(.25+.06*u),y=-.12-.42*u;d.visible=k>.3;d.scale.setScalar(k*(u<.15?u/.15:1));d.position.set(x,y,.5*Math.sqrt(Math.max(.02,1-(x/.525)**2-(y/.545)**2))+.02)});return c};
export const ASTRO=()=>{const W='#eef1f8',c=mk({skin:'#b07452',nose:'#b05646',hair:HAIR,browR:.036,top:W,legs:W,shoes:'#c9cfdd',glove:'#f08a2c',w:.92,build({H,up}){curlyTop(H,HAIR,{top:1,tight:1});
 const g=add(H,G.ball(.86,.86,.84),new T.MeshPhysicalMaterial({color:'#cfe6ff',transparent:true,opacity:.13,roughness:.05,clearcoat:1,depthWrite:false,envMapIntensity:1.2}),0,.08,0,{cast:false,recv:false});g.renderOrder=6;c1.gl=g;
 const q=add(H,G.ball(.05,.2,.02),new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.6,depthWrite:false}),-.5,.42,.58,{r:[-.35,-.7,.5],cast:false,recv:false});q.renderOrder=7;
 add(up,G.ring(.5,.1),'#c9cfdd',0,.8,0,{r:[PI/2,0,0],rough:.4});add(up,G.box(.44,.3,.1,.05),'#c9cfdd',0,.42,.27,{});for(const[x,k]of[[-.12,'#ff5a4a'],[0,'#ffd23c'],[.12,'#54c8fb']])add(up,G.ball(.036,.036,.03),k,x,.45,.33,SH);add(up,G.box(.84,1,.4,.12),'#d5dae6',0,.5,-.42,{});add(up,G.box(.95,.1,.56,.04),'#1650b6',0,.12,0,{})}});return c};const c1={};
