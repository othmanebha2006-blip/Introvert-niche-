// ep_sb.js : settings of "Rapper Drop: Soulja Boy, I Did That First". Import before everything else.
import {EP} from './episode.js';import D from './sb_data.json';import {SWAP} from './cast_em.js';import {SB} from './cast_sb.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'SOULJA BOY',heroMake:()=>SB(),swap:SWAP,env:D.env,end:54.1,caps:D.caps,big:'SOULJA BOY?!',hearts:false,zone:()=>747.9,hookEnd:5.56,glowFrom:1e9,arenaFrom:1e9,block:'DROP',
 // reveal: arms down, then one hand to the glasses and a small grin
 heroPose:(h,f)=>{const k=ss(121,128,f),b=ss(133,137,f);h.pose({headOff:[0,-.02,0],hL:[mx(.47,.45,k),mx(.02,1.16,k),mx(.06,.42,k)],pL:[1,mx(-.5,-.8,k),mx(-.6,0,k)],hR:[-.47,.02,.06],thumb:1,head:[-.05*k,-.05*k,-.13*k],tilt:-.03*k,mouth:f<133?'flat':'smirk',mouthW:1+.25*b})},
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*1.538,
 // no clock times in this episode: the chips count YOUR attempts to beat him
 chips:[[14.62,16.6,'TRY 1'],[28.42,30.2,'TRY 2'],[36.62,38.4,'TRY 3']].map(([a,b,s])=>[a*24,b*24,s])});
