// ep_snoop.js : settings of "Rapper Drop: Snoop Dogg, The Brownies". Import before everything else.
import {EP} from './episode.js';import D from './snoop_data.json';import {SNOOP,COUSINS} from './cast_snoop.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
Object.assign(EP,{hero:'SNOOP DOGG',heroMake:()=>SNOOP(),env:D.env,end:63.1,black:62.74,caps:D.caps,big:'SNOOP DOGG?!',hearts:false,zone:t=>t>=20.15&&t<23.3?880:747.9,hookEnd:5.64,glowFrom:26.27,arenaFrom:46.74,block:'DROP',crew:COUSINS,
 hookWarp:t=>t<4.37?t+.05:4.42+(t-4.37)*1.443,
 chips:[[5.66*24,7.3*24,'9:00 AM'],[26.27*24,27.9*24,'2:00 PM'],[46.74*24,48.4*24,'10:00 PM']],
 // reveal: one hand slides the shades down, then a wink
 heroPose:(h,f)=>{const k=ss(121,129,f),w=f>134&&f<144;h.pose({shade:{y:-.25*k,z:.03*k,r:.12*k},headOff:[0,-.02,0],hL:[.6-.12*k,.06+.98*k,.06+.5*k],hR:[-.6,.1,.08],pL:[1,-.8,-.2],pR:[-1,.1,-.4],head:[-.05*k,.06,.14*k],tilt:.03*k,look:[.05,.05],wink:w?'R':0,blink:0,browUp:.2+.5*k,brow:-.1,mouth:'smirk',mouthW:1.25})}});
