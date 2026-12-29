// ep_em.js : settings of "Rapper Drop: Eminem, I'm Having Fun". Import before everything else.
import {EP} from './episode.js';import D from './em_data.json';import {EM,SWAP} from './cast_em.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
Object.assign(EP,{hero:'EMINEM',heroMake:()=>EM(),swap:SWAP,env:D.env,end:64.4,caps:D.caps,big:'EMINEM?!',hearts:false,zone:()=>747.9,hookEnd:5.44,glowFrom:1e9,arenaFrom:44.06,block:'DROP',
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*1.71,
 chips:[[5.46,7.1,'9:00 AM'],[14.42,16.1,'11:00 AM'],[37.1,38.9,'3:00 PM'],[44.08,45.7,'10:00 PM'],[57.56,59.2,'12:00 AM']].map(([a,b,s])=>[a*24,b*24,s]),
 // reveal: everybody else on the wheel poses, he only stares; then one eyebrow
 heroPose:(h,f)=>{const k=ss(121,129,f),b=ss(135,139,f);h.pose({headOff:[0,-.02,0],hL:[.47,.02,.06],hR:[-.47,.02,.06],head:[.03*k,-.02,-.07*k],look:[.04,.02],blink:f>129&&f<131?1:.16,mouth:'flat',mouthW:.95,brow:[.28,.28-.35*b],browUp:[-.35,-.35+1.15*b]})}});
