// cast.js : who is on the wheel. Every person is built from the same rig in kit.js
import * as T from 'three';import {G,add,makeChar,ST} from './kit.js';
const gold='#f0b429',M={metal:1};
const mess=(H,col,list)=>{for(const[x,y,z,r]of list)add(H,G.ball(r,r*.92,r),col,x,y,z)};
const cap=(H,col,o={})=>ST=='C'?(add(H,G.box(1.1,.34,.98),col,0,.37,-.02),add(H,G.box(1.1,.62,.3),col,0,.0,-.36)):add(H,G.ball(.6,.5,.545),col,0,o.y??.14,o.z??-.075);
export const YOU=()=>makeChar({skin:'#f2b48c',nose:'#ee9a74',hair:'#5b3322',top:'#ffb81c',legs:'#3c5a8c',shoes:'#ffffff',sole:'#ff6b4a',build({H,up,C}){const h='#5b3322';cap(H,h);
 if(C){add(H,G.box(.3,.14,.12),h,-.3,.36,.47);add(H,G.box(.2,.22,.12),h,.1,.35,.47);add(H,G.box(.14,.12,.12),h,.42,.38,.47)}else{mess(H,h,[[-.4,.33,.22,.17],[-.2,.42,.33,.19],[.05,.45,.35,.2],[.28,.4,.29,.18],[.45,.28,.14,.15],[-.12,.58,.05,.22],[.2,.56,.02,.2]]);add(H,G.cap(.05,.14),h,.06,.76,.0,{r:[.2,0,-.5]})}
 // headphones resting on the neck: the introvert's uniform
 add(up,G.ring(.31,.045),'#2b2440',0,.87,-.02,{r:[Math.PI/2+.12,0,0]});for(const s of[-1,1])add(up,G.ball(.1,.14,.13),'#ff6b4a',s*.31,.85,.12);
 if(!C)for(const s of[-1,1])add(up,G.cap(.017,.17),'#ffffff',s*.09,.6,.262);else for(const s of[-1,1])add(up,G.box(.04,.2,.03),'#ffffff',s*.1,.6,.26);
 add(up,G.box(.46,.2,.06,.05),'#f0a300',0,.2,.245)}});
export const NAPOLEON=()=>makeChar({skin:'#f6c5a4',nose:'#ee9d80',hair:'#3b2418',browR:.04,top:'#233a8e',legs:'#fbf6ea',boots:'#1d1822',shoes:'#1d1822',cuff:'#d8263a',build({H,up,C,L}){const h='#3b2418';cap(H,h,{y:.1});
 if(C)add(H,G.box(.16,.2,.1),h,.12,.3,.47);else{add(H,G.ball(.07,.13,.05),h,.1,.27,.44,{r:[0,0,.5]});for(const s of[-1,1])add(H,G.ball(.07,.17,.1),h,s*.53,.02,.12)}
 const hat=new T.Group();H.add(hat);hat.position.set(0,.33,.02);hat.rotation.x=-.06;H.userData.hat=hat;const k='#241d33';
 if(C){for(const[w,y]of[[1.9,0],[1.6,.16],[1.2,.32],[.7,.48]])add(hat,G.box(w,.17,.62),k,0,y+.06,0);for(const[x,y,w]of[[-.87,.17,.18],[.87,.17,.18],[-.7,.33,.2],[.7,.33,.2],[-.47,.49,.26],[.47,.49,.26],[0,.64,.72]])add(hat,G.box(w,.06,.66),gold,x,y,0,{flat:1})}
 else{const s=new T.Shape();s.moveTo(-.98,.0);s.bezierCurveTo(-.8,.18,-.62,.62,0,.66);s.bezierCurveTo(.62,.62,.8,.18,.98,0);s.bezierCurveTo(.75,-.16,.5,-.03,0,-.02);s.bezierCurveTo(-.5,-.03,-.75,-.16,-.98,0);
  const g=new T.ExtrudeGeometry(s,{depth:.4,bevelEnabled:true,bevelSize:.06,bevelThickness:.09,bevelSegments:5,curveSegments:24});g.translate(0,.04,-.2);add(hat,g,k,0,0,0,{rough:.85,clear:0});
  add(hat,G.tube([[-.98,.05,.27],[-.76,.23,.29],[-.5,.52,.29],[0,.7,.29],[.5,.52,.29],[.76,.23,.29],[.98,.05,.27]],.032),gold,0,0,0,M)}
 const cz=C?.33:.31;for(const[r,c,z]of[[.15,'#e02a3c',0],[.105,'#ffffff',.022],[.06,'#2450c8',.044]])add(hat,C?G.box(r*1.9,r*1.9,.04):new T.CylinderGeometry(r,r,.04,28),c,.3,.33,cz+z,{r:C?[0,0,0]:[Math.PI/2,0,0],flat:1,noOut:z>0});
 // coat front, sash, medals, epaulettes
 add(up,G.box(.34,.84,.06,.03),'#fbf6ea',0,.43,.235);for(const s of[-1,1]){add(up,G.box(.1,.62,.05,.02),'#d8263a',s*.2,.54,.25,{r:[0,0,s*.09]});for(let i=0;i<3;i++)add(up,G.ball(.028,.028,.02),gold,s*.2,.3+i*.2,.285,{...M,noOut:1});
  add(up,G.cyl(.19,.21,.08),gold,s*.4,.84,0,M);if(!C)for(let i=0;i<7;i++){const a=i/7*6.283;add(up,G.cap(.022,.07),gold,s*.4+Math.cos(a)*.18,.76,Math.sin(a)*.18,{...M,noOut:1})}}
 add(up,G.box(.76,.09,.52,.04),'#d8263a',0,.08,0);add(up,G.box(.12,.13,.05,.02),gold,0,.08,.27,M)}});
const CLEO=()=>makeChar({skin:'#c98a5b',hair:'#17131f',top:'#fbf6ea',sleeve:'#c98a5b',legs:'#fbf6ea',shoes:gold,liner:1,build({H,up,C}){const h='#17131f';cap(H,h);if(C){for(const s of[-1,1])add(H,G.box(.16,1.05,.7),h,s*.56,-.12,-.06);add(H,G.box(1.04,.16,.1),h,0,.38,.47)}else{for(const s of[-1,1])add(H,G.box(.2,.98,.62,.1),h,s*.56,-.16,-.08);add(H,G.box(.86,.2,.2,.09),h,0,.34,.34)}
 add(H,C?G.box(1.18,.1,1.06):G.ring(.56,.045),gold,0,.44,-.03,{...M,r:C?[0,0,0]:[Math.PI/2,0,0]});add(H,G.cap(.045,.14),gold,0,.56,.5,M);add(H,G.ball(.07,.08,.05),'#1fa7a0',0,.68,.52);
 add(up,G.cyl(.3,.46,.16),gold,0,.8,0,M);add(up,G.cyl(.32,.49,.07),'#1fa7a0',0,.71,0);add(up,G.box(.77,.1,.53,.04),gold,0,.14,0,M)}});
const EINSTEIN=()=>makeChar({skin:'#f3c3a2',nose:'#ec9f80',hair:'#f3f1f4',brow:'#d9d6dd',browR:.045,top:'#7a5236',legs:'#5b5668',shoes:'#3a2a22',build({H,up,C}){const h='#f3f1f4';if(C){cap(H,h);for(const s of[-1,1]){add(H,G.box(.3,.5,.6),h,s*.66,.2,-.1);add(H,G.box(.2,.26,.4),h,s*.85,.34,-.1)}add(H,G.box(.8,.2,.6),h,0,.62,-.1)}else{cap(H,h,{y:.2,z:-.14});mess(H,h,[[-.55,.3,-.05,.26],[.55,.3,-.05,.26],[-.68,.08,-.08,.2],[.68,.08,-.08,.2],[-.32,.55,0,.25],[.32,.55,0,.25],[0,.62,-.02,.24],[-.72,.42,-.1,.14],[.72,.42,-.1,.14]])}
 for(const s of[-1,1])add(H,G.ball(.13,.065,.07),h,s*.1,-.19,C?.48:.46,{r:[0,0,s*-.2]});add(up,G.box(.3,.7,.06,.03),'#cfd8e6',0,.5,.24);add(up,G.box(.12,.5,.05,.025),'#c7384a',0,.56,.265)}});
const LINCOLN=()=>makeChar({skin:'#d9a07c',hair:'#231a1c',top:'#25222e',legs:'#25222e',shoes:'#15121a',build({H,up,C}){const h='#231a1c';cap(H,h,{y:.08});add(H,G.cyl(.74,.74,.07),'#1a1722',0,.4,-.02);add(H,G.cyl(.47,.44,.78),'#1a1722',0,.8,-.02);add(H,G.cyl(.475,.47,.13),'#6d2b3a',0,.5,-.02);
 if(C){for(const s of[-1,1])add(H,G.box(.14,.5,.3),h,s*.48,-.2,.34);add(H,G.box(1.0,.18,.2),h,0,-.46,.4)}else add(H,G.tube([[-.54,.08,.12],[-.5,-.22,.2],[-.28,-.47,.29],[0,-.53,.33],[.28,-.47,.29],[.5,-.22,.2],[.54,.08,.12]],.1),h);
 add(up,G.box(.28,.7,.06,.03),'#ffffff',0,.5,.24);for(const s of[-1,1])add(up,G.ball(.1,.06,.04),'#6d2b3a',s*.09,.79,.29)}});
const SHAKE=()=>makeChar({skin:'#f1bf9c',hair:'#6b3d22',top:'#8e2440',legs:'#3a2145',shoes:'#231726',build({H,up,C}){const h='#6b3d22';if(C)for(const s of[-1,1])add(H,G.box(.2,.85,.7),h,s*.56,-.05,-.12);else{for(const s of[-1,1])mess(H,h,[[s*.5,.2,-.1,.2],[s*.57,-.02,-.08,.19],[s*.56,-.24,-.06,.18]]);add(H,G.ball(.52,.5,.4),h,0,.0,-.18)}
 add(H,G.ball(.08,.11,.06),h,0,-.42,C?.47:.36);for(const s of[-1,1])add(H,G.ball(.09,.03,.04),h,s*.08,-.185,C?.47:.475,{r:[0,0,s*-.3]});
 if(C)add(up,G.box(1.05,.16,.85),'#ffffff',0,.88,0);else for(let i=0;i<16;i++){const a=i/16*6.283;add(up,G.ball(.12,.075,.12),'#ffffff',Math.cos(a)*.36,.88,Math.sin(a)*.32)}for(let i=0;i<4;i++)add(up,G.ball(.03,.03,.02),gold,0,.18+i*.17,.255,M)}});
const CAESAR=()=>makeChar({skin:'#e6aa84',hair:'#4a3023',top:'#fdf8ee',sleeve:'#e6aa84',legs:'#e6aa84',shoes:'#8a5530',build({H,up,C}){cap(H,'#4a3023',{y:.16});for(let i=0;i<9;i++)for(const s of[-1,1]){const a=.25+i*.27;add(H,G.ball(.06,.11,.03),gold,s*Math.sin(a)*(C?.6:.6),.36+(i%2)*.05,Math.cos(a)*(C?.55:.52)-.04,{...M,r:[0,s*a,s*.6]})}
 add(up,G.box(.2,1.05,.57,.06),'#c22338',.12,.42,0,{r:[0,0,.6]});add(up,G.box(.78,.34,.54,.08),'#fdf8ee',0,-.08,0);add(up,G.ball(.09,.09,.05),gold,-.24,.76,.27,M)}});
const WASH=()=>makeChar({skin:'#f5c8aa',nose:'#ec9f86',hair:'#f0ecec',brow:'#c9c2c4',top:'#24406e',legs:'#efdcae',boots:'#1d1822',shoes:'#1d1822',build({H,up,C}){const h='#f0ecec';if(C){cap(H,h);for(const s of[-1,1])add(H,G.box(.2,.3,.5),h,s*.62,-.12,-.05)}else{cap(H,h,{y:.2,z:-.12});for(const s of[-1,1])for(const y of[.02,-.2])add(H,G.cap(.1,.2),h,s*.6,y,-.03,{r:[Math.PI/2,0,0]})}
 add(up,G.box(.34,.86,.06,.03),'#efdcae',0,.43,.235);for(const s of[-1,1]){add(up,G.box(.1,.64,.05,.02),'#efdcae',s*.24,.52,.245);add(up,G.cyl(.17,.18,.07),gold,s*.4,.84,0,M)}add(up,G.box(.2,.24,.08,.05),'#ffffff',0,.76,.25)}});
const BEET=()=>makeChar({skin:'#efb996',hair:'#5a4a48',browR:.05,top:'#2c2a38',legs:'#54505f',shoes:'#17141c',build({H,up,C}){const h='#5a4a48';if(C){cap(H,h);for(const s of[-1,1])add(H,G.box(.24,.75,.7),h,s*.6,.02,-.1);add(H,G.box(.9,.2,.7),h,0,.6,-.05)}else{cap(H,h);mess(H,h,[[-.52,.25,.05,.22],[.52,.25,.05,.22],[-.6,-.02,-.05,.2],[.6,-.02,-.05,.2],[-.3,.5,.18,.22],[.05,.55,.2,.23],[.36,.46,.15,.2],[-.6,-.24,-.1,.17],[.6,-.24,-.1,.17]])}
 add(up,G.cyl(.24,.3,.2),'#ffffff',0,.86,0);for(const s of[-1,1])add(up,G.box(.14,.26,.07,.04),'#d8263a',s*.09,.68,.27,{r:[0,0,s*.35]})}});
export const REEL=[['CLEOPATRA',CLEO],['WASHINGTON',WASH],['SHAKESPEARE',SHAKE],['NAPOLEON',NAPOLEON],['EINSTEIN',EINSTEIN],['LINCOLN',LINCOLN],['CAESAR',CAESAR],['BEETHOVEN',BEET]];
