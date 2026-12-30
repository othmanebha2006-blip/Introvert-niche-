// ep_fc.js : settings of "Rapper Drop: 50 Cent, It's Not Your Birthday". Import before everything else.
import {EP} from './episode.js';import D from './fc_data.json';import {SWAP} from './cast_em.js';import {FIF} from './cast_fc.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'50 CENT',heroMake:()=>FIF(),swap:SWAP,env:D.env,end:96.9,caps:D.caps,big:'FIFTY CENT?!',hearts:false,zone:()=>747.9,hookEnd:5.62,glowFrom:1e9,arenaFrom:59.88,block:'DROP',
 // reveal: stern look, then the open palm: he already wants his money
 heroPose:(h,f)=>{const k=ss(121,128,f),b=ss(130,134,f);h.pose({headOff:[0,-.02,0],hL:[mx(.47,.4,k),mx(.02,.72,k),mx(.06,.62,k)],pL:[1,mx(-.5,-.8,k),mx(-.6,0,k)],hR:[-.47,.02,.06],thumb:1,head:[.03*k,-.05*k,.07*k],mouth:'flat',mouthW:.9,brow:[.35,.35-.6*b],browUp:[-.2,-.2+.6*b],blink:.12,look:[0,0]})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*1.464,
 chips:[[10.34,12.0,'10:00 AM'],[17.2,18.9,'11:00 AM'],[31.74,33.4,'2:00 PM'],[42.52,44.1,'5:00 PM'],[59.9,61.6,'9:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
