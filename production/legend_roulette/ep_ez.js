// ep_ez.js : settings of "Rapper Drop: Eazy-E, You Sat on His Hat". Import before everything else.
import {EP} from './episode.js';import D from './ez_data.json';import {SWAP} from './cast_em.js';import {EZ,LILJON} from './cast_ez.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'EAZY-E',heroMake:()=>EZ(),swap:{...SWAP,'6IX9INE':['EAZY-E',()=>EZ(),{}],'MEEK MILL':LILJON},env:D.env,end:D.end,caps:D.caps,big:'EAZY-E?!',hearts:false,zone:()=>747.9,hookEnd:6.6,glowFrom:1e9,arenaFrom:61.95,block:'DROP',
 // reveal: chin up, then he crosses his arms
 heroPose:(h,f)=>{const k=ss(121,129,f);h.pose({cap:1,headOff:[0,-.04,0],hL:[mx(.47,-.18,k),mx(.02,.5,k),mx(.06,.42,k)],pL:[1,-.2,.2],hR:[mx(-.47,.18,k),mx(.02,.44,k),mx(.06,.46,k)],pR:[-1,-.2,.2],head:[-.1*k,.05*k,.05*k],mouth:f>130?'smirk':'flat',mouthW:.95})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*.82,
 chips:[[10.1,11.7,'9:00 AM'],[19.67,21.1,'10:00 AM'],[27.28,29.1,'12:00 PM'],[45.65,47.1,'3:00 PM'],[62.0,64.1,'9:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
