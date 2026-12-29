// cast_em.js : people of the Eminem episode, plus three American rappers for the wheel
import {G,add} from './kit.js';
import {mk,headZ,shell,hood,HR,HAIR,DK} from './cast_rap.js';
import {person,rHair,rBeard,rShell,lerpL,grin,flatM,ears,cuff,rChain,onFace,strand,PXU as U,PXH as HP,SI,GO,BK,SG,NM} from './cast_reel.js';
const PI=Math.PI,SV={rough:.3,clear:.6};
export const EM=(top='#8d95a6',o={})=>{const HC='#f3d56a',c=mk({skin:'#f0bda6',nose:'#e39a83',hair:HC,brow:'#7c4a30',browR:.038,top,legs:'#39405a',shoes:'#ffffff',...o,build({H,up}){
  // short bleached crop, with a few soft tufts along the front
  shell(H,HC,{lo:a=>{const q=Math.abs(a);return q<.75?.335:q<1.35?.335-(q-.75)*.55:.005-(q-1.35)*.12},th:()=>.055,ed:.06});
  for(const[x,y,r]of[[-.3,.37,.5],[-.17,.4,.9],[-.03,.415,1.2],[.12,.405,1.6],[.26,.38,2.1]])add(H,G.cap(.045,.085),'#f8dd74',x,y,headZ(H,x,y)+.04,{r:[-.35,0,r],...HR});
  for(const s of[-1,1])add(H,G.ball(.036,.036,.036),'#eef3fb',s*.565,-.125,.03,SV);
  hood(up,top);for(const s of[-1,1])add(up,G.cap(.017,.13),'#f2f3f8',s*.13,.52,.268,{});
  // dog tags
  add(up,G.tube([[-.17,.78,.262],[-.09,.56,.274],[0,.45,.28],[.09,.56,.274],[.17,.78,.262]],.014),'#d5dbe8',0,0,0,SV);add(up,G.box(.085,.15,.025,.02),'#dfe5f0',-.02,.36,.285,{...SV,r:[0,0,.1]});add(up,G.box(.085,.15,.025,.02),'#c3cbd9',.035,.355,.295,{...SV,r:[0,0,-.14]})}}),p0=c.pose;
 c.pose=(p={})=>p0.call(c,{mouth:'flat',brow:.28,browUp:-.35,blink:.16,...p});return c};
const X=(sk,nose,top,b,pose={},o={})=>person({skin:sk,nose,hair:BK,browR:.042,top,...o},b,pose);
export const SWAP={
'DRAKE':['LIL NAS X',X('#7a4a3c','#8f5644','#f3f1f7',({H,up,L})=>{const P='#ff5fae',D='#d63a88',o={rough:.6};rHair(H,BK);
  add(H,G.ball(212*U,13*U,.78),P,0,92*HP,.04,{...o,r:[.06,0,0]});for(const s of[-1,1])add(H,G.ball(52*U,30*U,.55),P,s*176*U,108*HP,.02,{...o,r:[0,0,s*.75]});
  add(H,G.cyl(96*U,112*U,92*HP),P,0,142*HP,0,o);add(H,G.ball(98*U,30*HP,.45),P,0,186*HP,0,o);add(H,G.cyl(114*U,116*U,20*HP),D,0,108*HP,0,o);onFace(H,G.ball(12*U,12*U,.03),GO,0,110,{z:.1});
  grin(H,29,14);ears(H,GO,9);cuff(L,GO);rChain(up,GO)},{...NM,brow:.2,browUp:-.2})],
'CENTRAL CEE':['TYLER',X('#5c3a33','#74463a','#f4d35e',({H,up,L})=>{const Gn='#4fae6a',o={rough:.7};rHair(H,BK);rShell(H,Gn,lerpL([[0,66],[60,56],[90,36],[180,10]]),{k:1.15,ky:1.17,p:2.5,o});
  rShell(H,'#3d9257',lerpL([[0,58],[60,48],[90,28],[180,2]]),{k:1.17,ky:.98,p:2.5,o});add(H,G.ball(34*U,34*U,34*U),'#f7f3ea',0,158*HP,0,o);onFace(H,G.ball(15*U,15*U,.03),'#f7f3ea',0,78,{z:.11});
  grin(H,31,17);for(const s of[-1,1])add(up,G.box(24*U,118*U,.05,.02),'#4fae6a',s*52*U,.87-70*U,.265,{});rChain(up,'#f2f4fa');cuff(L,'#4fae6a')},{...NM,brow:-.1,browUp:.2})],
'DJ KHALED':['NELLY',X('#8a5540','#a2644a','#e9edf6',({H,up,L})=>{rHair(H,BK);rShell(H,'#c8282f',lerpL([[0,74],[60,60],[90,34],[180,0]]),{k:1.13,p:2.5,o:{rough:.6}});rBeard(H,'#8a5540');grin(H,26,12,'#fff',-60,.03);
  onFace(H,G.box(44*U,14*U,.022,.012),'#f7e3cf',-66,-36,{z:.02,r:[.1,-.55,-.35]});ears(H,'#eef3fb',9);cuff(L,SI);rChain(up)},{...NM,brow:.3})]};
