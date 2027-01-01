// ep_rk.js : settings of "Celeb Drop: The Rock, The Eyebrow" (celebrity series: silver machine, white captions, blue for what matters). Import before everything else.
import {EP} from './episode.js';import D from './rk_data.json';import {CEL_ALL} from './cast_cel2.js';import {RK} from './cast_rk.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'THE ROCK',heroMake:()=>RK(),swap:CEL_ALL,env:D.env,end:D.end,caps:D.caps,big:'THE ROCK?!',hearts:false,zone:()=>747.9,hookEnd:6.44,glowFrom:1e9,arenaFrom:70.05,logoTop:'Celeb',block:'DROP',tone:{h:225,s:.1,l:1.2,turn:.1},capColor:'#3f9dff',
 // reveal: fists on the hips, then THE eyebrow goes up
 heroPose:(h,f)=>{const k=ss(119,126,f),e=ss(129,133,f);h.pose({headOff:[0,-.02,0],hL:[mx(.6,.58,k),mx(.1,.22,k),mx(.06,.2,k)],hR:[mx(-.6,-.58,k),mx(.1,.22,k),mx(.06,.2,k)],pL:[1,.1,-.5],pR:[-1,.1,-.5],head:[.04*e,-.14*e,.1*e],look:[.2*e,0],mouth:e>.5?'smirk':'flat',mouthW:1.05,brow:[mx(.2,.75,e),mx(.1,-.15,e)],browUp:[mx(0,-.45,e),mx(.1,1.25,e)]})},
 hookWarp:t=>t<4.47?Math.max(0,t-.05):4.42+(t-4.47)*.9,
 chips:[[19.12,21.0,'5:00 AM'],[31.46,33.5,'10:00 AM'],[41.04,42.9,'1:00 PM'],[60.72,62.6,'6:00 PM'],[70.08,72.0,'9:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
