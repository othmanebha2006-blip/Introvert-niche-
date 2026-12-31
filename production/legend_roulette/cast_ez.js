// cast_ez.js : people and hats of the Eazy-E episode: him (hair that lifts off a hidden hat), the bodyguard, his grandma, next guest
import * as T from 'three';import {G,add,HX,HY,HZ} from './kit.js';import {ctex} from './reel.js';import {mk,shell,shades,onHead,curlyTop,studs,HAIR,DK} from './cast_rap.js';import {GUARD} from './cast_snoop.js';
import {person,rHair,lerpL,rShell,grin,ears,cuff,rChain,onFace,strand,PXU as U,PXH as HP,SI,GO,BK,SG} from './cast_reel.js';
const PI=Math.PI,O={rough:.6},NS={cast:false,recv:false},CB='#1b1b22',CB2='#2b2b35',word=(w,h,z,bg)=>ctex(w,h,c=>{if(bg){c.fillStyle=bg;c.fillRect(0,0,w,h)}c.fillStyle='#ffffff';c.font=`900 ${z}px Arch`;c.textAlign='center';c.textBaseline='middle';c.fillText('COMPTON',w/2,h*.54,w*.96)});
let W1;const wt=()=>W1??=word(1024,220,190);
// cap in its normal shape. sits on a head whose centre is the origin
export const capUp=(k=1,sq=1)=>{const g=new T.Group();const c=add(g,new T.SphereGeometry(1,40,18,0,PI*2,0,PI/2),CB,0,.17,0,{s:[HX*1.14*k,.5*sq,HZ*1.17*k],...O});c.material.side=T.DoubleSide;add(g,G.cyl(HX*1.15*k,HX*1.15*k,.09,48),CB2,0,.19,0,{s:[1,1,HZ/HX*1.02],...O});
 add(g,G.ball(.05,.03,.05),CB2,0,.17+.5*sq,0,O);const b=add(g,G.cyl(.43*k,.43*k,.05,40),CB2,0,.185,.40*k,{s:[1,1,1.0],r:[.1,0,0],...O});
 const cy=new T.CylinderGeometry(HX*1.165*k,HX*1.18*k,.27*Math.min(1,sq+.15),40,1,true,-.72,1.44),m=add(g,cy,new T.MeshBasicMaterial({map:wt(),transparent:true,toneMapped:false}),0,.17+.21*sq,0,{...NS,s:[.97,1,HZ/HX*1.03]});m.rotation.x=-.12;return g};
// the same cap after somebody sat on it: a pancake. front (with the word) looks along +z. bite = a piece is missing
export const capFlat=()=>{const g=new T.Group(),mk_=bite=>{const s=new T.Shape();const N=60;for(let i=0;i<=N;i++){const a=i/N*PI*2;let r=.44+.012*Math.sin(a*7);if(bite){const d=Math.abs(((a-.75+PI*3)%(PI*2))-PI);if(d<.36)r-=.21*Math.sqrt(1-(d/.36)**2)+.02*Math.abs(Math.sin(a*26))}const x=Math.cos(a)*r,y=Math.sin(a)*r*.9;i?s.lineTo(x,y):s.moveTo(x,y)}return add(g,new T.ExtrudeGeometry(s,{depth:.05,bevelEnabled:true,bevelSize:.025,bevelThickness:.025,bevelSegments:3}),CB,0,.08,-.05,O)};
 g.userData.whole=mk_(0);g.userData.bit=mk_(1);const b=new T.Shape();b.moveTo(-.36,0);b.quadraticCurveTo(-.36,-.33,0,-.36);b.quadraticCurveTo(.36,-.33,.36,0);b.quadraticCurveTo(0,.1,-.36,0);add(g,new T.ExtrudeGeometry(b,{depth:.04,bevelEnabled:true,bevelSize:.02,bevelThickness:.015,bevelSegments:3}),CB2,0,-.24,.01,O);
 add(g,new T.PlaneGeometry(.74,.17),new T.MeshBasicMaterial({map:wt(),transparent:true,toneMapped:false}),0,-.06,.035,NS);add(g,G.ball(.045,.045,.02),CB2,0,.2,.03,O);
 for(const[x,y,x2,y2]of[[-.3,.2,-.08,.12],[.1,.3,.22,.14],[-.1,.36,.0,.26]])add(g,G.tube([[x,y,.03],[(x+x2)/2+.02,(y+y2)/2+.03,.036],[x2,y2,.03]],.008),'#3d3d49',0,0,0,NS);
 const y=g.userData.syr=new T.Group();g.add(y);const Y={rough:.08,clear:1};for(const[a,c,r,q]of[[-.2,.28,.12,.1],[.05,.32,.14,.09],[.24,.1,.1,.12],[-.02,.16,.11,.1],[-.3,.08,.07,.12],[-.24,-.2,.05,.13],[.26,-.16,.05,.15]])add(y,G.ball(r,q,.03),'#c9761b',a,c,.035,Y);
 g.state=(bite,syr)=>{g.userData.whole.visible=!bite;g.userData.bit.visible=!!bite;g.userData.syr.visible=!!syr};g.state(0,0);return g};
// him. pose extras: lift 0..1 raises the hair, shade 0..1 slides the glasses down the nose, cap = cap on top of the hair
export const EZ=(o={})=>{let hg,sg,under,over;const c=mk({skin:'#9a6349',nose:'#8a4c38',hair:BK,browR:.036,top:'#20222c',legs:'#2a2d3d',shoes:'#ffffff',w:.84,...o,build({H,up,L}){
  hg=new T.Group();H.add(hg);const n=H.children.length,CU={rough:.3,clear:.7},CC='#1d1519';shell(H,CC,{lo:a=>{const q=Math.abs(a);return q<.7?.34:q<1.25?.34-(q-.7)*.8:-.1-(q-1.25)*.16},th:()=>.12,ed:.1,o:CU});
  let i=0;for(let r=0;r<4;r++)for(let k=0;k<[9,9,7,3][r];k++){const N=[9,9,7,3][r],a=-1.5+3*k/(N-1),y=.36+r*.1,p=onHead(H,r==3?a*1.6:a,Math.min(.5,y),.13);add(H,G.ball(.105,.1,.105),CC,p[0]*(1-.1*r),p[1]+.05*r,p[2]*(1-.22*r),CU);i++}
  // long shiny curls round the sides and the back
  for(let k=0;k<15;k++){const a=1.18+k/14*3.92,x=Math.sin(a)*.6,z=Math.cos(a)*.52-.03;for(let j=0;j<8;j++)add(H,G.ball(.082-.004*j,.075,.082-.004*j),j%2?CC:'#2a1f24',x*(1+.05*Math.sin(j*1.9+k)),.22-j*.115,z+.03*Math.cos(j*2.1+k*1.7),CU)}
  const L2=H.children.slice(n);for(const m of L2)hg.add(m);
  sg=new T.Group();sg.userData.surf=H.userData.surf;H.add(sg);shades(sg,'#0b0a12','#101018',.165);under=capUp(.985,.92);H.add(under);over=capUp(1.2,.95);H.add(over);over.position.y=.13;
  studs(H,GO,.045);add(H,G.tube([[-.15,-.2,.475],[0,-.175,.5],[.15,-.2,.475]],.014),HAIR,0,0,0,{});
  const wh=add(up,G.box(.34,.8,.06,.03),'#f6f6fb',0,.47,.25,O);for(const s of[-1,1])add(up,G.box(.05,.82,.05,.02),'#c9ccd6',s*.185,.46,.262,{rough:.3});add(up,G.cyl(.21,.24,.1),'#20222c',0,.87,0,O);cuff(L,GO);rChain(up,GO,{y:112,r:20})}}),p0=c.pose;
 c.pose=(p={})=>{p0.call(c,{mouth:'flat',mouthW:.9,brow:.2,browUp:.35,...p});const l=p.lift||0,s=p.shade||0;hg.position.set(0,.78*l,-.1*l);hg.rotation.x=-.18*l;under.visible=l>.02;over.visible=!!p.cap;sg.position.set(0,-.17*s,.1*s);sg.rotation.x=.2*s;return c};return c};
// the bodyguard: bald, crying behind his glasses
export const BIG=()=>GUARD();
// grandma, only seen in the photo
export const GRAN=()=>mk({skin:'#a86a4a',nose:'#94523c',hair:'#e9e9f0',browR:.026,top:'#c77ad0',legs:'#6a3a9a',shoes:'#fff',w:.78,build({H,up}){curlyTop(H,'#e9e9f0',{seed:7});for(const s of[-1,1]){add(H,G.ring(.17,.02),GO,s*.22,.01,.53,{rough:.3,r:[0,s*.22,0]});add(H,G.ball(.04,.04,.04),'#fff',s*.57,-.14,.04,{rough:.2,clear:1})}add(H,G.cap(.015,.06),GO,0,.02,.56,{r:[0,0,PI/2]});const c=capUp(1.26);H.add(c);c.position.y=.1;for(let i=-3;i<4;i++)add(up,G.ball(.04,.04,.04),'#fbf6ee',i*.08,.72-.05*(1-(i/3.5)**2)*1.6,.272,{rough:.2,clear:1})}});
// next guest: long locks and big glasses
export const LILJON=['LIL JON',person({skin:'#7a4a3c',nose:'#8f5644',hair:BK,browR:.042,top:'#7a3fd0'},({H,up,L})=>{rHair(H,BK);for(const s of[-1,1])[[96,40,.24,15],[112,48,.1,16],[122,44,-.06,16],[112,42,-.2,17]].forEach(([x,y,z,r])=>strand(H,[[s*x,y,z],[s*(x+12),-40,z+.02],[s*(x+8),-150,z+.03]],r,BK));
  const V=[];for(const s of[-1,1]){const g=new T.Group();H.add(g);g.position.set(s*50*U,6*HP,.53);g.rotation.y=s*.2;add(g,G.box(88*U,66*U,.06,.06),'#ffffff',0,0,0,{rough:.3});add(g,G.box(70*U,48*U,.07,.05),'#1a1622',0,0,.006,{rough:.1,clear:1})}onFace(H,G.box(20*U,10*U,.05,.01),'#fff',0,8,{z:.08});
  grin(H,34,20,'#ffd23c');ears(H,'#eef3fb',9);cuff(L,GO);rChain(up,GO,{y:112,r:26})},{...SG,brow:.2})];
