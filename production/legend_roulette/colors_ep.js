// colors_ep.js : settings for colors.js. The theme name is set in the page (window.THEME)
import {EP} from './episode.js';import {CEL,ROCK} from './cast_cel.js';
const ALL={purple:[{h:276,s:.95,l:1.12,turn:.45},'#ff7fe1'],gold:[{h:36,s:1.05,l:1.1,turn:.35},'#ffcf33'],green:[{h:148,s:.92,l:1.05,turn:.45},'#a4ff4d'],
 pink:[{h:326,s:1,l:1.15,turn:.4},'#ffe14d'],turquoise:[{h:180,s:.95,l:1.05,turn:.4},'#ffb02e'],orange:[{h:20,s:1.1,l:1.12,turn:.3},'#ffd23f'],silver:[{h:225,s:.1,l:1.2,turn:.1},'#ffe14d'],blue:[{h:222,s:1,l:1.15,turn:.4},'#ffe14d'],purpleyellow:[{h:276,s:.95,l:1.12,turn:.45},'#ffe14d']}[window.THEME];
Object.assign(EP,{hero:'THE ROCK',heroMake:ROCK[1],swap:CEL,caps:[[0,19,'YOU JUST','WON',281.7],[19,31,'A','DAY',285],[31,48,'WITH A','CELEBRITY!',282.7],[48,64,'AND','IT’S...',288.7],[65,80,'','IT’S...',287.3],[80,102,'','IT’S...',287.3],[105,150,'','THE ROCK?!',284]],hearts:false,logoTop:'Celeb',block:'DROP',...(ALL?{tone:ALL[0],capColor:ALL[1]}:{})});
