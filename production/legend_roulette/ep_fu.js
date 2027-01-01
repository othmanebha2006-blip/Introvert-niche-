// ep_fu.js : settings of "Rapper Drop: Future, You're In Love". Import before everything else.
import {EP} from './episode.js';import D from './fu_data.json';import {SWAP} from './cast_em.js';import {HAMMER} from './cast_lj.js';import {FUT} from './cast_fu.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'FUTURE',heroMake:()=>FUT(),swap:{...SWAP,'6IX9INE':['FUTURE',()=>FUT(),{}],'MEEK MILL':HAMMER},env:D.env,end:D.end,caps:D.caps,big:'FUTURE?!',hearts:false,zone:()=>747.9,hookEnd:6.23,glowFrom:1e9,arenaFrom:77.34,block:'DROP',
 // reveal: he only lowers his glasses a little. the face does not move
 heroPose:(h,f)=>{const k=ss(121,127,f),m=ss(128,133,f);h.pose({headOff:[0,-.04,0],hL:[.47,.05,.1],hR:[mx(-.47,-.3,k),mx(.02,1.16,k),mx(.06,.66,k)],pR:[-1,-.5,0],pinch:k>.5?'R':'',shade:.0+.55*m,look:[0,-.1],head:[.05*m,0,0],mouth:'flat',mouthW:.85})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*.82,
 chips:[[12.61,14.3,'9:00 AM'],[24.22,26.0,'11:00 AM'],[43.16,44.5,'2:00 PM'],[63.23,65.2,'5:00 PM'],[77.34,79.5,'10:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
