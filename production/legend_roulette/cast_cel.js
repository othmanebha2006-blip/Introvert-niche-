// cast_cel.js : celebrities for the wheel of the celebrity series (each one replaces a rapper's booth, see SWAP in cast_em.js)
import {G,add} from './kit.js';import {person,rHair,rBeard,rShell,lerpL,grin,flatM,ears,cuff,rChain,onFace,strand,PXU as U,PXH as HP,SI,GO,BK,NM} from './cast_reel.js';
const PI=Math.PI,HR={rough:.55,clear:.25},TT=.87;
const X=(sk,nose,top,b,pose={},o={})=>person({skin:sk,nose,hair:BK,browR:.042,top,...o},b,pose);
const curtain=(H,c,x,L,z0=.2)=>{for(const s of[-1,1])L.forEach(([dx,y0,y1,z,r])=>strand(H,[[s*(x+dx),y0,z],[s*(x+dx+8),(y0+y1)/2,z+.02],[s*(x+dx+5),y1,z+.04]],r,c,HR))};
const lips=(H,c,w=30)=>{grin(H,w,14,'#fff',-58,.02);onFace(H,G.tube([[-w*U,.004,0],[-w*.5*U,-.018,.012],[0,-.022,.016],[w*.5*U,-.018,.012],[w*U,.004,0]],3.4*U),c,0,-56,{z:.034,r:[.2,0,0]});onFace(H,G.tube([[-w*U,0,0],[-w*.55*U,-11*U,.01],[0,-14*U,.014],[w*.55*U,-11*U,.01],[w*U,0,0]],3.8*U),c,0,-59,{z:.03,r:[.2,0,0]})};
export const ROCK=['THE ROCK',X('#a8694a','#b9744f','#17181f',({H,up,L})=>{grin(H,33,16);
  // big arms, black vest, gold watch, tattoo on one shoulder
  for(const s of[-1,1])add(up,G.ball(.17,.15,.17),'#a8694a',s*.34,.74,0,{});const m=L.aL[0];for(const[y,a]of[[.12,.5],[.04,-.4],[-.04,.5],[-.12,-.4]])add(m,G.box(.15,.03,.012,.005),'#4a2a20',0,y,.116,{r:[0,0,a],cast:false});
  add(up,G.box(.3,.16,.05,.05),'#a8694a',0,TT-.05,.235,{});cuff(L,'#a8694a',.12);add(L.hR,G.cyl(.128,.128,.05),GO,.02,.1,0,{rough:.25});rChain(up,SI,{y:84,r:12})},{...NM,arm:1.5,brow:[.75,-.1],browUp:[.9,-.3]},{sleeve:'#a8694a',w:.98,brow:'#22130f',browR:.05})];
export const TAYLOR=['TAYLOR SWIFT',X('#fbd3bf','#f2b09a','#d8264f',({H,up,L})=>{const Y='#f0c95c',Y2='#f8dc82';rShell(H,Y,lerpL([[0,58],[38,52],[62,36],[80,0],[105,-70],[180,-150]]),{k:1.12,p:2.5,o:HR});
  curtain(H,Y,104,[[-6,60,-150,.2,18],[8,56,-176,.06,20],[2,44,-182,-.1,21],[-22,30,-176,-.24,22]]);
  for(let i=0;i<7;i++){const x=-69+i*23;onFace(H,G.cap(12.5*U,26*U),i%2?Y:Y2,x,56-Math.abs(x)*.05,{z:.05,r:[-.2,0,x*.004],...HR})}
  lips(H,'#d3142e',29);for(const s of[-1,1])onFace(H,G.box(21*U,4*U,.01,.004),'#1a1014',s*73,27,{z:.03,r:[0,s*.4,s*.5],cast:false});
  const P=[];for(let y=0;y<6;y++)for(let x=0;x<6;x++)add(up,G.ball(.014,.014,.01),(x+y)%2?'#ffb3c8':'#ffffff',(x-2.5+(y%2)*.5)*.085,.24+y*.1,.262,{cast:false,rough:.1,glow:.4});for(const s of[-1,1])cuff(L,'#ffd0dc',.128,.05)},{...NM,brow:.1,browUp:.1},{hair:'#f0c95c',brow:'#b98a3c',browR:.028,sleeve:'#fbd3bf',sleeve2:'#fbd3bf',legs:'#d8264f',shoes:'#d8264f',liner:1})];
export const BEAST=['MRBEAST',X('#f0bd9d','#e39a7c','#2fa8ea',({H,up,L})=>{const B='#6b4026';rHair(H,B,{k:1.09,p:2.6});for(let i=0;i<7;i++){const x=-72+i*24;onFace(H,G.ball(24*U,20*U,.11),i%2?B:'#7c4d30',x,78+8*Math.sin(i*.8),{z:.03,r:[-.3,0,-.35],...HR})}
  rBeard(H,'#f0bd9d',B);grin(H,27,14,'#fff',-61,.03);add(up,G.box(.36,.3,.03,.06),'#ff5fae',0,.5,.255,{});add(up,G.box(.29,.23,.034,.05),'#ffffff',0,.5,.257,{});add(up,G.ball(.075,.06,.02),'#2fa8ea',0,.5,.276,{});for(const s of[-1,1])add(up,G.cap(.017,.13),'#fff',s*.12,.72,.262,{})},{...NM,brow:.2,browUp:.3},{hair:'#6b4026',brow:'#54301b'})];
export const KIM=['KIM K',X('#d19a73','#c98662','#e9dcc8',({H,up,L})=>{rShell(H,'#15100f',lerpL([[0,96],[14,78],[40,54],[66,20],[88,-20],[110,-90],[180,-150]]),{k:1.11,p:2.6,o:{rough:.3,clear:.7}});curtain(H,'#15100f',106,[[-4,40,-180,.16,17],[8,46,-196,.02,20],[2,40,-198,-.12,21],[-20,30,-190,-.24,22]]);lips(H,'#b8605a',25);for(const s of[-1,1])onFace(H,G.box(21*U,4*U,.01,.004),'#120b0c',s*73,27,{z:.03,r:[0,s*.4,s*.5],cast:false});for(const s of[-1,1])cuff(L,GO,.128,.04)},{...NM,brow:.15},{browR:.03,liner:1,sleeve2:'#d19a73'})];
export const HART=['KEVIN HART',X('#74492f','#8a5a3a','#ff8a2b',({H,up,L})=>{rHair(H,BK,{k:1.05});rBeard(H,'#74492f');grin(H,31,18);for(const s of[-1,1])add(up,G.cap(.017,.13),'#fff',s*.12,.72,.262,{})},{...NM,brow:-.3,browUp:.6})];
export const CEL={'SNOOP DOGG':TAYLOR,'ICE SPICE':ROCK,'TRAVIS SCOTT':BEAST,'50 CENT':KIM,'DJ KHALED':HART};
