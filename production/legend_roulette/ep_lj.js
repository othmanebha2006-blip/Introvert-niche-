// ep_lj.js : settings of "Rapper Drop: Lil Jon, The Baby Is Asleep". Import before everything else.
import {EP} from './episode.js';import D from './lj_data.json';import {SWAP} from './cast_em.js';import {LJ,HAMMER} from './cast_lj.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'LIL JON',heroMake:()=>LJ(),swap:{...SWAP,'6IX9INE':['LIL JON',()=>LJ(),{}],'MEEK MILL':HAMMER},env:D.env,end:D.end,caps:D.caps,big:'LIL JON?!',hearts:false,zone:()=>747.9,hookEnd:6.53,glowFrom:1e9,arenaFrom:60.1,block:'DROP',
 // reveal: both hands go up, then he screams
 heroPose:(h,f)=>{const k=ss(121,128,f),m=ss(128,131,f),n=m*Math.sin(f*2.1);h.pose({headOff:[0,-.04,0],hL:[mx(.47,.62,k),mx(.02,1.12,k),mx(.06,.38,k)],pL:[1,-.5,0],hR:[mx(-.47,-.62,k),mx(.02,1.12,k),mx(.06,.38,k)],pR:[-1,-.5,0],head:[-.12*m,0,.035*n],mouth:m>.1?'shout':'grin',open:.3+.9*m,mouthW:1+.35*m})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*.82,
 chips:[[13.15,15.1,'7:00 AM'],[20.3,22.0,'10:00 AM'],[41.77,43.7,'2:00 PM'],[60.13,62.2,'9:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
