// ep_mh.js : settings of "Rapper Drop: MC Hammer, Can't Touch This". Import before everything else.
import {EP} from './episode.js';import D from './mh_data.json';import {SWAP} from './cast_em.js';import {HMR,FLAV} from './cast_mh.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'MC HAMMER',heroMake:()=>HMR(1),swap:{...SWAP,'6IX9INE':['MC HAMMER',()=>HMR(1),{}],'MEEK MILL':FLAV},env:D.env,end:D.end,caps:D.caps,big:'MC HAMMER?!',hearts:false,zone:()=>747.9,hookEnd:7.99,glowFrom:1e9,arenaFrom:54.67,block:'DROP',
 // reveal: one step to the side, arms pumping, big smile
 heroPose:(h,f)=>{const k=ss(119,124,f),q=(f-119)/24,s=Math.sin(q*9)*k;h.pose({headOff:[0,-.02,0],hL:[mx(.5,.58,k),mx(.05,.72,k)+.28*s,mx(.1,.4,k)],hR:[mx(-.5,-.58,k),mx(.05,.72,k)-.28*s,mx(.1,.4,k)],fL:[.205+.1*k,0,.02,0],fR:[-.205-.1*k,0,.02,0],bob:-.05*k+.02*Math.abs(s),tilt:.05*s,smile:f>119,sw:k*1.4,pt:q,head:[0,-.05*s,.06*s]})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*.82,
 chips:[[7.99,9.8,'9:00 AM'],[19.80,21.5,'11:00 AM'],[33.5,35.3,'3:00 PM'],[45.75,47.4,'5:00 PM'],[54.67,56.3,'10:00 PM'],[70.18,71.9,'12:00 AM']].map(([a,b,s])=>[a*24,b*24,s])});
