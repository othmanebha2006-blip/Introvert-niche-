// ep_tc.js : settings of "Actor Drop: Tom Cruise, Scared of Heights" (second series: silver machine, white captions, blue for what matters). Import before everything else.
import {EP} from './episode.js';import D from './tc_data.json';import {ACT,TC} from './cast_tc.js';
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
Object.assign(EP,{hero:'TOM CRUISE',heroMake:()=>TC(),swap:ACT,env:D.env,end:D.end,caps:D.caps,big:'TOM CRUISE?!',hearts:false,zone:()=>747.9,hookEnd:6.43,glowFrom:1e9,arenaFrom:1e9,logoTop:'Actor',block:'DROP',tone:{h:225,s:.1,l:1.2,turn:.1},capColor:'#3f9dff',
 // reveal: aviators go up, big white smile
 heroPose:(h,f)=>{const k=ss(119,125,f),m=ss(127,132,f);h.pose({headOff:[0,-.02,0],hL:[mx(.47,.56,k),mx(.05,.16,k),mx(.1,.12,k)],hR:[mx(-.47,-.36,k),mx(.02,mx(1.06,1.3,m),k),mx(.06,.62,k)],pL:[1,.1,-.5],pR:[-1,-.5,0],pinch:k>.5?'R':'',shade:m,smile:f>121,look:[0,0],head:[-.03*m,-.06*m,.07*m],browUp:.5*m})},
 hookWarp:t=>t<4.5?Math.max(0,t-.05):4.45+(t-4.5)*.9,
 chips:[[11.40,12.72,'8:00 AM'],[18.41,20.2,'12:00 PM'],[38.85,40.5,'8:00 PM']].map(([a,b,s])=>[a*24,b*24,s])});
