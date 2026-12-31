// colors.js : still pictures of the spin machine in other colours (window.THEME = one of the names below)
import {EP} from './episode.js';import './colors_ep.js';
import {S,R,cam,key,sets,initCore,newFrame,D,C,light,rim,sin,PI} from './core.js';import {hook,reel,tease,drawReel} from './hook.js';import {initFinish,finish} from './finish.js';
window.init=async()=>{for(const[n,f]of[['Anton','Anton-Regular'],['Arch','Archivo'],['Pac','Pacifico-Regular']]){const a=new FontFace(n,`url(fonts/${f}.ttf)`,n=='Arch'?{weight:'100 900',stretch:'62% 125%'}:{});await a.load();document.fonts.add(a)}initCore();hook();initFinish()};
window.frame=t=>{newFrame();reel.visible=true;drawReel(t);cam.updateProjectionMatrix();key.shadow.camera.updateProjectionMatrix();R.render(S,cam);return finish(t)};
