import {W,H,caption,ss,back,cl} from './common.js';
import {make3D} from './scene3d.js';
import {makeVase} from './vase.js';
window.init=async(style,words)=>{for(const [n,f] of [['Montserrat','Montserrat.ttf'],['Fredoka','Fredoka.ttf'],['Cinzel','Cinzel.ttf'],['Caesar','CaesarDressing.ttf']]){const q=new FontFace(n,`url(fonts/${f})`,{weight:'100 900'});await q.load();document.fonts.add(q)}
 const d=style==='C'?makeVase():make3D(style);const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
 window.frame=(t)=>{g.setTransform(1,0,0,1,0,0);g.drawImage(d(t),0,0,W,H);
  if(style==='A'){const q=g.createRadialGradient(W/2,H*.45,500,W/2,H*.5,1250);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(0,0,0,.62)');g.fillStyle=q;g.fillRect(0,0,W,H)}
  const k=caption(words,t);if(k){const p=back(k[1],k[1]+.14,t);g.save();g.translate(W/2,style==='C'?1545:1500);g.scale(.8+.2*p,.8+.2*p);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
   const F={A:['800 72px Montserrat','#fff','rgba(0,0,0,.85)',10],B:['700 84px Fredoka','#fff','#3a2418',20],C:['800 72px Montserrat','#fff3dc','#1d0f0a',18]}[style];g.font=F[0];if(style==='A'){g.shadowColor='rgba(0,0,0,.8)';g.shadowBlur=18;g.shadowOffsetY=6}else{g.strokeStyle=F[2];g.lineWidth=F[3];g.strokeText(k[0],0,0)}g.fillStyle=F[1];g.fillText(k[0],0,0);g.restore()}
  return c.toDataURL('image/jpeg',.94).slice(23)};return true}
