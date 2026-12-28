// drake.js : entry. Audio-timed episode; each set/shot group lives in its own module
import {S,R,cam,key,P,ch,sets,LET,hide,END,initCore,newFrame,grd} from './core.js';import {hook,drawReel,reel,K} from './hook.js';import {initFinish,finish} from './finish.js';
import {DRAKE,GIRL,YOU,WR1,WR2,FAN} from './cast_rap.js';
import * as A from './street.js';import * as B from './kitchen.js';import * as CC from './studio.js';import * as DD from './studio_b.js';import * as E from './hall.js';import * as F from './arena.js';
const SHOTS=[A,B,CC,DD,E,F].flatMap(m=>m.SHOTS).sort((a,b)=>a[0]-b[0]);
window.init=async()=>{for(const[n,f]of[['Anton','Anton-Regular'],['Arch','Archivo'],['Pac','Pacifico-Regular']]){const a=new FontFace(n,`url(fonts/${f}.ttf)`,n=='Arch'?{weight:'100 900',stretch:'62% 125%'}:{});await a.load();document.fonts.add(a)}
 initCore();hook();A.street();B.kitchen();CC.studio();E.hall();F.arena();for(const k in sets)S.add(sets[k]);
 Object.assign(P,{you:YOU(),girl:GIRL(),dd:DRAKE(),dp:DRAKE('#5a2f9c','#5a2f9c'),dc:DRAKE('#262230','#262230'),w1:WR1(),w2:WR2(),f1:FAN('#d99a6c','#2a1c1a','#e8b52e',1),f2:FAN('#8a5638','#2a1c1a','#6a35a8',1)});for(const k in P)S.add(P[k].root);for(const m of[A,B,CC,DD,E,F])m.after?.();
 S.userData={red:grd([[0,'#2b0206'],[.18,'#8d0f16'],[.34,'#5d0a10'],[.82,'#3a0508'],[.88,'#150103'],[1,'#080001']]),sky:grd([[0,'#6fa9c4'],[.35,'#a3c8c8'],[.6,'#e6dcbc'],[1,'#f0dbb0']]),navy:grd([[0,'#1a2140'],[1,'#141a33']]),purple:grd([[0,'#2b1670'],[.5,'#4a24a0'],[1,'#1b1450']])};
 initFinish()};
window.frame=t=>{t=Math.min(t,END-.001);newFrame();for(const k in P){P[k].root.visible=false;P[k].root.rotation.order='XYZ'}for(const k in sets)sets[k].visible=false;for(const k of hide)ch[k].visible=false;ch.chair.rotation.y=0;for(const m of ch.crowd)m.visible=false;
 reel.visible=t<K.end;if(reel.visible)drawReel(t);else{let i=SHOTS.length-1;while(t<SHOTS[i][0])i--;const[a,st,f]=SHOTS[i],b=SHOTS[i+1]?.[0]??END;sets[st].visible=true;LET[st]();if(st=='arena')F.tick(t);f((t-a)/(b-a),t-a,t)}
 cam.updateProjectionMatrix();key.shadow.camera.updateProjectionMatrix();R.render(S,cam);return finish(t)};
window.cuts=()=>SHOTS.map(s=>s[0]);
