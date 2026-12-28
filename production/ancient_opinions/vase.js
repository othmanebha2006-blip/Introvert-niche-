// Style C: a painted pot that unrolls. Everything is flat 2D.
import {W,H,K,cl,ss,io,back,mix,bounce} from './common.js';
// red-figure pottery: O = black glaze (background and drawn lines), B = bare clay (figures)
const O='#170e0b',B='#e58d45',R='#b23420',CR='#f6e3bd',PI=Math.PI;let sd=11;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
export function makeVase(){
const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
const mk=(w,h,f)=>{const q=document.createElement('canvas');q.width=w;q.height=h;f(q.getContext('2d'));return q};
const tex=mk(W,H,x=>{for(let i=0;i<120;i++){const X=rnd()*W,Y=rnd()*H,r=80+rnd()*260,q=x.createRadialGradient(X,Y,0,X,Y,r),v=rnd()>.5?'255,205,140':'90,25,0';q.addColorStop(0,`rgba(${v},.07)`);q.addColorStop(1,`rgba(${v},0)`);x.fillStyle=q;x.fillRect(0,0,W,H)}
 for(let i=0;i<5200;i++){x.fillStyle=rnd()>.45?`rgba(60,20,5,${rnd()*.28})`:`rgba(255,225,180,${rnd()*.25})`;const r=rnd()*2.1;x.fillRect(rnd()*W,rnd()*H,r,r)}
 x.lineCap='round';for(let k=0;k<5;k++){let X=[60,1010,210,930,520][k],Y=[620,300,1900,1500,20][k],a=rnd()*6;x.strokeStyle='rgba(50,18,6,.4)';x.lineWidth=2;x.beginPath();x.moveTo(X,Y);for(let i=0;i<13;i++){a+=(rnd()-.5)*1.1;X+=Math.cos(a)*20;Y+=Math.sin(a)*20;x.lineTo(X,Y)}x.stroke()}
 const q=x.createLinearGradient(0,0,W,0);q.addColorStop(0,'rgba(45,12,0,.55)');q.addColorStop(.17,'rgba(45,12,0,.08)');q.addColorStop(.36,'rgba(255,225,170,.13)');q.addColorStop(.6,'rgba(45,12,0,0)');q.addColorStop(1,'rgba(45,12,0,.6)');x.fillStyle=q;x.fillRect(0,0,W,H)});
const st=(col,w)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap=g.lineJoin='round'};
const poly=(p,col,smooth=true)=>{g.beginPath();if(!smooth){p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q))}else{const n=p.length;for(let i=0;i<n;i++){const a=p[(i-1+n)%n],b=p[i],d=p[(i+1)%n],e=p[(i+2)%n];if(!i)g.moveTo(...b);g.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}}g.closePath();g.fillStyle=col;g.fill()};
const line=(p,col,w)=>{st(col,w);g.beginPath();p.forEach((q,i)=>i?(q.length>2?g.quadraticCurveTo(...q):g.lineTo(...q)):g.moveTo(...q));g.stroke()};
const limb=(x,y,L,a,w0,w1,col)=>{const X=x+Math.sin(a)*L,Y=y+Math.cos(a)*L,nx=Math.cos(a),ny=-Math.sin(a);g.fillStyle=col;g.beginPath();g.arc(x,y,w0,0,7);g.fill();g.beginPath();g.arc(X,Y,w1,0,7);g.fill();const mx=mix(x,X,.35),my=mix(y,Y,.35),wm=w0*1.08;g.beginPath();g.moveTo(x+nx*w0,y+ny*w0);g.quadraticCurveTo(mx+nx*wm,my+ny*wm,X+nx*w1,Y+ny*w1);g.lineTo(X-nx*w1,Y-ny*w1);g.quadraticCurveTo(mx-nx*wm,my-ny*wm,x-nx*w0,y-ny*w0);g.fill();return[X,Y,a]};
// patterned trouser segment (zigzags, like the eastern archers painted on real vases)
const trouser=(x,y,L,a,w0,w1)=>{g.save();g.translate(x,y);g.rotate(-a);const out=new Path2D();out.moveTo(-w0,-10);out.quadraticCurveTo(-w0*1.25,L*.5,-w1,L);out.lineTo(w1,L);out.quadraticCurveTo(w0*1.25,L*.5,w0,-10);out.closePath();g.fillStyle=CR;g.fill(out);g.save();g.clip(out);for(let i=-1;i<L/26+1;i++){g.beginPath();for(let k=-5;k<=5;k++)g[k==-5?'moveTo':'lineTo'](k*17,i*26+(k&1?13:0));st(i&1?R:O,8);g.stroke()}g.restore();st(O,5);g.stroke(out);g.restore();return[x+Math.sin(a)*L,y+Math.cos(a)*L]};
const shoe=(x,y,a,col=B)=>{g.save();g.translate(x,y);g.rotate(-a);poly([[-20,-8],[14,-10],[40,8],[66,14],[66,28],[-18,28],[-24,12]],col);g.restore()};
function legs(o,x,y){const F=[];for(const i of[0,1]){const[h,k]=o.legs[i];if(o.pants){const q=trouser(x+(i?12:-12),y,178,h,44,38);const e=trouser(q[0],q[1]-6,186,h-k,38,22);shoe(e[0],e[1]-2,h-k)}else{const q=limb(x+(i?10:-10),y,175,h,38,25,B);line([[q[0]-9,q[1]-12],[q[0],q[1]-2,q[0]+11,q[1]-12]],O,3);const e=limb(q[0],q[1],178,h-k,28,13,B);shoe(e[0],e[1],h-k,o.shoe||R)}}}
function armd(x,y,a,e,col=B){const q=limb(x,y,118,a,25,19,col);const w=limb(q[0],q[1],108,a+e,20,11,col);g.save();g.translate(w[0],w[1]);g.rotate(-(a+e));poly([[-12,-6],[12,-6],[15,18],[7,46],[-5,48],[-14,20]],col);line([[14,8],[27,24]],col,10);line([[-4,20],[-2,42]],O,2.5);line([[5,20],[4,41]],O,2.5);g.restore();line([[w[0]-9*Math.cos(a+e),w[1]+9*Math.sin(a+e)],[w[0]+9*Math.cos(a+e),w[1]-9*Math.sin(a+e)]],O,4);return w}
function head(o,x,y){g.save();g.translate(x,y);g.rotate(o.ht||0);g.scale(1.06,1.06);const op=o.mouth||0;
 poly([[-27,14],[-31,-34],[-64,-78],[-56,-132],[-12,-158],[34,-143],[45,-112],[70,-84],[54,-75],[60,-65],[51,-56],[56,-42+op*10],[46,-22+op*12],[20,-16+op*5],[24,14]],B);
 if(op>.15)poly([[30,-56],[62,-62],[58,-46+op*9],[32,-48+op*5]],O);else line([[36,-56],[56,-57]],O,3.5);
 if(o.hair==='wreath'){poly([[-30,-20],[-68,-70],[-62,-128],[-14,-164],[36,-146],[34,-126],[-4,-118],[-14,-84],[-14,-50]],'#5a2a18');st(O,3);for(let i=0;i<6;i++)line([[-52+i*11,-92-i*5],[-60+i*13,-112-i*6,-48+i*14,-134-i*3]],O,3);for(let i=0;i<8;i++){const a=i/7,X=mix(-60,42,a),Y=-96-Math.sin(a*PI*.9)*22-a*22;g.save();g.translate(X,Y);g.rotate(-.5-a*.3);g.fillStyle=CR;for(const s of[-1,1]){g.beginPath();g.ellipse(4,s*9,13,5.5,s*.6,0,7);g.fill()}g.restore()}}
 if(o.hair==='short'){for(let i=0;i<9;i++){g.fillStyle='#5a2a18';g.beginPath();g.arc(-60+i*11,-104-Math.sin(i/8*PI)*50,13,0,7);g.fill();st(O,2.5);g.beginPath();g.arc(-58+i*10.5,-102-Math.sin(i/8*PI)*44,6,0,5);g.stroke()}}
 if(o.hair==='wild'){poly([[-24,30],[-60,52],[-92,40],[-84,0],[-98,-40],[-88,-90],[-70,-138],[-30,-166],[10,-166],[40,-148],[42,-128],[8,-128],[-6,-96],[-10,-50]],R);for(let i=0;i<5;i++)line([[-14-i*4,-100-i*4],[-50-i*4,-70+i*14,-56+i*4,0+i*8]],O,3);
  poly([[58,-78],[74,-66],[80,-38],[74,-6],[62,-30],[50,-54],[34,-48],[24,-20],[14,16],[4,-14],[14,-50],[36,-72]],R);line([[54,-70],[68,-56,72,-24]],O,3);line([[40,-64],[22,-46,14,-8]],O,3)}
 if(o.hair==='helmet'){poly([[-38,18],[-60,-10],[-70,-90],[-50,-146],[-6,-166],[36,-152],[48,-118],[30,-112],[16,-104],[22,-60],[34,-26],[14,-14],[-4,-46],[-14,-20]],CR);st(O,4);g.stroke();poly([[52,-176],[20,-222],[-40,-232],[-96,-196],[-122,-120],[-118,-40],[-96,-34],[-92,-110],[-66,-160],[-20,-180],[24,-172]],R);for(let i=0;i<13;i++){const a=.35+i*.21;line([[-28+Math.cos(-a)*72,-108+Math.sin(-a)*78],[-28+Math.cos(-a)*104,-108+Math.sin(-a)*112]],O,3)}line([[-58,-108],[0,-122,44,-122]],O,4)}
 const wd=o.wide||0;g.save();g.translate(22,-103);g.beginPath();g.moveTo(-19,2);g.quadraticCurveTo(0,-13-wd*11,19,0);g.quadraticCurveTo(0,11+wd*9,-19,2);g.fillStyle=CR;g.fill();g.fillStyle=O;g.beginPath();g.arc(3+(o.lx||0)*6,-1+(o.ly||0)*6,7,0,7);g.fill();line([[-20,-18-wd*12],[2,-28-wd*12+(o.cross||0)*8,24,-18-wd*10+(o.cross||0)*12]],O,4.5);g.restore();line([[-20,-86],[-28,-98,-16,-104],[-8,-96,-16,-84]],O,3);g.restore()}
function man(o){g.save();g.translate(o.x,o.y||GY);g.rotate(o.rot||0);g.scale((o.dir||1)*(o.s||1),(o.s||1)*(o.sq||1));if(o.pivot)g.translate(0,420);
 const hy=-388,ln=o.lean||0;const A=o.arms||[[.2,.3],[-.2,.3]];g.save();
 if(o.top!==false){g.translate(0,hy);g.rotate(ln);g.translate(0,-hy);g.translate(0,o.topY||0);armd(26,-632,A[1][0],A[1][1]);g.restore();g.save()}
 legs({legs:[[-.08,.0],[.08,.0]],...o},0,hy);if(o.pants)poly([[-54,hy-44],[54,hy-44],[60,hy+22],[0,hy+40],[-60,hy+22]],CR,false),line([[-54,hy-44],[-60,hy+22],[0,hy+40],[60,hy+22],[54,hy-44]],O,5),line([[-56,hy-4],[-38,hy+10],[-20,hy-6],[0,hy+10],[20,hy-6],[38,hy+10],[56,hy-4]],R,7),line([[-56,hy-42],[56,hy-42]],B,20),line([[-10,hy-42],[10,hy-42]],CR,10);
 if(o.top!==false){g.translate(0,hy);g.rotate(ln);g.translate(0,-hy);g.translate(0,o.topY||0);
  poly([[-44,-660],[44,-660],[82,-634],[76,-560],[54,-470],[60,hy-10],[-58,hy-10],[-50,-470],[-72,-560],[-80,-634]],B);
  if(o.g==='toga'){const L=o.lift||0,by=mix(-34,hy+70,L),fw=mix(94,150,L),wv=Math.sin((o.t||0)*24)*8*L;poly([[-58,hy-90],[62,hy-90],[fw*.86,mix(hy,by,.45)],[fw+wv,by],[fw*.35,by+12],[-fw*.35,by+4],[-fw+wv,by+8],[-fw*.8,mix(hy,by,.45)]],o.col);for(let i=0;i<8;i++){const a=i/7-.5;line([[a*100,hy-70],[a*130,mix(hy,by,.5),a*fw*1.85+wv,by-4]],o.ink,3.2)}line([[-fw+wv,by-8],[0,by-2,fw+wv,by-14]],o.edge,8);
   poly([[14,-664],[66,-648],[70,-600],[34,-500],[-30,-420],[-70,-400],[-64,-470],[-40,-540]],o.col);for(let i=0;i<5;i++)line([[24+i*9,-652+i*7],[10+i*8,-540+i*16,-58+i*4,-462+i*14]],o.ink,3.2);line([[14,-662],[-10,-560,-66,-474]],o.edge,7)}
  if(o.g==='fur'){poly([[-52,-666],[52,-666],[98,-622],[92,-520],[60,hy-60],[70,hy+14],[-68,hy+14],[-56,hy-60],[-92,-520],[-96,-622]],B);for(let r=0;r<6;r++)for(let k=0;k<6;k++)line([[-60+k*22+(r&1)*10,-632+r*38],[-56+k*22+(r&1)*10,-618+r*38,-62+k*22+(r&1)*10,-608+r*38]],O,3.5);line([[-46,-656],[0,-628,46,-656]],CR,9);line([[-64,hy-2],[64,hy-2]],R,9)}
  if(o.g==='armor'){poly([[-60,-656],[60,-656],[80,-600],[60,-500],[62,hy-30],[-60,hy-30],[-56,-500],[-78,-600]],CR);for(let i=0;i<5;i++)line([[-60,-560+i*34],[0,-544+i*34,60,-560+i*34]],O,5);line([[0,-650],[0,-560]],O,4);poly([[-60,hy-40],[60,hy-40],[80,hy+90],[-78,hy+90]],R,false);for(let i=0;i<6;i++)line([[-48+i*19,hy-34],[-62+i*25,hy+86]],O,4)}
  head(o,4,-664);if(o.hand)o.hand(armd(-8,-630,A[0][0],A[0][1]));else armd(-8,-630,A[0][0],A[0][1])}
 g.restore();g.restore()}
const GY=1330;
const meander=(y,off,s=22,col=B)=>{st(col,s*.42);g.lineCap='butt';g.lineJoin='miter';const p=s*6;for(let x=-((off%p)+p)%p-p;x<W+p;x+=p){g.beginPath();[[0,4],[0,0],[5,0],[5,3.2],[2,3.2],[2,1.7],[3.4,1.7]].forEach((q,i)=>g[i?'lineTo':'moveTo'](x+q[0]*s,y+q[1]*s));g.moveTo(x-s*.2,y+4*s);g.lineTo(x+p,y+4*s);g.stroke()}};
const tongues=(y,off,h=54)=>{for(let x=-(((off%44)+44)%44)-44,i=0;x<W+44;x+=44,i++){g.fillStyle=B;g.beginPath();g.roundRect(x+5,y,34,h,[0,0,17,17]);g.fill();g.fillStyle=R;g.beginPath();g.roundRect(x+15,y,14,h-14,[0,0,7,7]);g.fill()}};
const WORDS=[[.95,'PANTS?',CR],[2.8,'BARBARIANS',CR],[5.18,'ILLEGAL',"#ff5a3c"],[6.0,'ROME',CR],[9.04,'KICKED OUT','#ff5a3c']];
const column=(x,h)=>{g.fillStyle=B;g.fillRect(x-36,GY-h,72,h);for(let i=0;i<4;i++)line([[x-24+i*16,GY-h+50],[x-24+i*16,GY-34]],O,5);g.fillRect(x-60,GY-h-28,120,34);g.fillRect(x-56,GY-26,112,26);for(const s of[-1,1]){st(B,12);g.beginPath();g.arc(x+s*50,GY-h+18,18,0,7);g.stroke()}line([[x-56,GY-h-8],[x+56,GY-h-8]],O,4)};
const CX=[[0,0],[5.95,0],[6.55,1500],[9.08,1500],[9.6,2330],[11,2330]];
return t=>{let i=0;while(i<CX.length-2&&t>CX[i+1][0])i++;const cx=mix(CX[i][1],CX[i+1][1],i==3?ss(CX[i][0],CX[i+1][0],t):io(CX[i][0],CX[i+1][0],t));
 const shk=(bounce(t,K.illegal,16,8)+bounce(t,K.kick,16,8)+bounce(t,9.72,15,8))*14;
 g.setTransform(1,0,0,1,0,0);g.fillStyle=O;g.fillRect(0,0,W,H);
 const z0=1+1.1*(1-ss(0,.75,t));const zoom=z0*(1+.05*ss(2.3,3.2,t)*(1-ss(4,4.6,t))+.03*Math.sin(t*.9));
 g.save();g.translate(W/2+shk,1010+shk*.6);g.scale(zoom,zoom);g.translate(-W/2,-1010);g.save();g.translate(W/2-cx,0);
 // ---- scene 1
 if(t<6.6){column(-470,760);column(470,760);
  const px=185,ph=GY-90;g.fillStyle=B;g.fillRect(px-130,GY-88,260,88);line([[px-112,GY-68],[px+112,GY-68]],O,5);line([[px-112,GY-20],[px+112,GY-20]],O,5);for(let k=0;k<7;k++){g.fillStyle=CR;g.beginPath();g.arc(px-96+k*32,GY-44,8,0,7);g.fill()}
  const has=t>2.5,q=cl((t-2.52)/.4),land=bounce(t,K.barb,7,6);const hop=t>3.15&&t<4.1?Math.abs(Math.sin((t-3.15)*8.5)):0;const pj=t<2.5?Math.abs(Math.sin(t*5))*.12:0;const up=back(5.36,5.5,t);
  man({x:px,y:ph-hop*36,dir:-1,s:.8,sq:1-land*.09,pants:true,top:has,topY:-(1-q*q)*900,g:'fur',hair:'wild',wide:up*.9,mouth:Math.max(hop*.8,up),legs:[[-.1-pj-hop*.12,-.0],[.1+pj+hop*.12,.0]],arms:[[mix(.5,2.6,up)+hop*.5,mix(1.6,.2,up)],[mix(-.6,-2.6,up)-hop*.5,mix(-1.2,-.2,up)]]});
  const ln=ss(.7,1.2,t)*(1-ss(2.45,2.8,t)),no=ss(2.95,3.2,t)*(1-ss(4.1,4.3,t)),th=back(4.45,4.95,t);
  man({x:-215,g:'toga',col:R,ink:O,edge:CR,hair:'wreath',lean:.17*ln-.08*no,ht:.12*ln+.07*no*Math.sin(t*13),wide:.5*no,cross:th,mouth:.8*ss(5.3,5.4,t)*(1-ss(5.8,5.95,t))+.5*no,t,arms:[[mix(mix(.35,1.05,ln),1.45,th)+no*.7,mix(mix(.9,.4,ln),.12,th)+no*.8],[-.25,.5]]});
  const xk=cl((t-K.illegal+.2)/.2);if(xk>0){g.save();g.translate(px,ph-215);const s=mix(4,1,xk*xk)*(1+bounce(t,K.illegal,9,8)*.1);g.scale(s,s);g.rotate((1-xk)*.8);g.globalAlpha=Math.min(1,xk*2);for(const a of[-1,1]){line([[-150,a*190],[150,-a*190]],O,74)}for(const a of[-1,1])line([[-150,a*190],[150,-a*190]],'#e2391f',54);g.restore()}
 }
 // ---- scene 2
 if(t>5.9){const X=1500;
  // city skyline
  g.globalAlpha=.32;for(const[x,w,h]of[[1090,150,430],[1290,120,560],[1470,190,380],[1690,130,610],[1850,120,460]]){g.fillStyle=B;g.fillRect(x-w/2,GY-h,w,h);poly([[x-w/2-18,GY-h],[x+w/2+18,GY-h],[x,GY-h-70]],B,false)}g.globalAlpha=1;
  // wall and gate
  const wx=2070;g.fillStyle=B;g.fillRect(wx-110,GY-900,220,900);for(let k=0;k<3;k++)g.fillRect(wx-128+k*92,GY-968,72,80);for(let r=0;r<13;r++){line([[wx-104,GY-880+r*68],[wx+104,GY-880+r*68]],O,4);for(let k=0;k<3;k++){const bx=wx-100+k*78+(r&1)*36;if(bx<wx+100)line([[bx,GY-880+r*68],[bx,GY-812+r*68]],O,4)}}g.fillStyle=CR;g.fillRect(wx-100,GY-720,200,86);g.fillStyle=R;g.font='72px Caesar';g.textAlign='center';g.textBaseline='middle';g.fillText('ROME',wx,GY-674);
  const go=back(K.spear-.25,K.spear+.12,t),off=ss(8.5,8.9,t),lift=back(K.reveal-.02,K.reveal+.25,t),fear=ss(K.reveal,K.reveal+.15,t);
  for(const d of[-1,1]){const sx=X+d*mix(980,d<0?345:330,go)+d*off*(d<0?720:0)+(d>0?0:0);man({x:sx,dir:-d,g:'armor',hair:'helmet',cross:1,legs:[[-.22*go-.2*Math.sin(t*13)*(1-go),0],[.2*go+.2*Math.sin(t*13)*(1-go),0]],arms:[[1.0,.45],[.9,.5]],hand:w=>{g.save();g.translate(w[0],w[1]);g.rotate(.03);line([[-190,0],[95,0]],B,13);line([[-190,0],[95,0]],CR,4);poly([[92,-17],[150,0],[92,17]],CR,false);line([[92,-17],[150,0],[92,17],[92,-17]],O,4);g.restore()}})}
  const hp=cl((t-K.house)/.7);if(hp<1){const hx=X+205,hy=GY-hp*hp*hp*1500-(t>K.house-.12&&t<K.house?8:0);g.save();g.translate(hx,hy);g.rotate(Math.sin(t*20)*.06*(hp>0));line([[0,-230],[0,-1800]],B,7);g.fillStyle=CR;g.fillRect(-92,-160,184,160);st(O,7);g.strokeRect(-92,-160,184,160);poly([[-124,-160],[124,-160],[0,-250]],R,false);line([[-124,-160],[124,-160],[0,-250],[-124,-160]],O,7);for(let k=-3;k<4;k++)line([[k*28,-168],[k*9,-228]],O,4);g.fillStyle=O;g.fillRect(-26,-92,52,92);g.fillRect(-76,-118,32,34);g.fillRect(44,-118,32,34);g.restore()}
  const hs=ss(K.house,K.house+.2,t);const A={g:'toga',col:CR,ink:O,edge:R,hair:'short',pants:true,lift,t};
  if(t<K.kick)man({...A,x:X-40+Math.sin(t*36)*3*fear,wide:fear,mouth:fear*.9,ht:-.28*hs*(1-ss(8.6,8.9,t)),ly:-hs,arms:[[mix(.3,2.1,fear),mix(.7,.8,fear)],[mix(-.2,-1.9,fear),mix(.3,-.9,fear)]]});
  else{const f=cl((t-K.kick)/.68);const lx=2560;if(f<1)man({...A,pivot:1,x:mix(X-40,lx,f),y:mix(GY-420,GY-260,f)-Math.sin(f*PI)*470,rot:f*(PI*3),wide:1,mouth:1,arms:[[2.2,.4],[-2,-.4]],legs:[[-.5+.3*Math.sin(t*30),-.4],[.5,.5]]});
   else{g.save();g.beginPath();g.rect(lx-500,-900,1000,GY+900);g.clip();const w=t-9.72;man({...A,top:false,x:lx,y:GY-300+35,s:.86,rot:PI,pivot:0,legs:[[-.32+.16*Math.sin(w*19),.25*Math.sin(w*15)],[.32+.16*Math.sin(w*19+2),-.25*Math.sin(w*15+1)]]});g.restore();poly([[lx-130,GY+4],[lx-90,GY-34],[lx-30,GY-46],[lx+40,GY-40],[lx+100,GY-28],[lx+136,GY+4]],B);for(let k=0;k<8;k++){const a=-PI*(k+.5)/8,d=Math.min(1,w*4)*170;g.globalAlpha=cl(1-w*1.6);g.fillStyle=B;g.beginPath();g.arc(lx+Math.cos(a)*d,GY-20+Math.sin(a)*d*.8,13,0,7);g.fill()}g.globalAlpha=1}
   for(const[x,h]of[[2330,210],[2790,300]]){line([[x,GY],[x+8,GY-h]],B,14);for(let k=0;k<7;k++){const y=GY-h+k*h/9;for(const s of[-1,1]){g.fillStyle=B;g.beginPath();g.ellipse(x+s*26,y,26,10,s*-.6,0,7);g.fill()}}}}
  // giant foot
  const a=ss(K.kick-.45,K.kick-.13,t),b=cl((t-K.kick+.12)/.12),re=ss(K.kick+.1,K.kick+.45,t);if(a>0&&re<1){g.save();g.translate(mix(X-900,mix(X-430,X-150,b*b),a)-re*500,mix(500,mix(780,985,b*b),a)-re*500);g.rotate(mix(.5,-.25,b));g.scale(1.25,1.25);poly([[-120,-900],[70,-900],[62,-420],[40,-190],[52,-90],[150,-30],[250,0],[262,40],[-70,44],[-96,0],[-76,-120],[-100,-420]],B);for(let k=0;k<4;k++)line([[-84+k*2,-250+k*56],[-10,-225+k*56,46+k*3,-262+k*56]],CR,13);line([[96,-58],[70,-10,90,36]],CR,13);line([[176,-28],[160,0,172,38]],CR,13);poly([[-88,40],[268,34],[272,62],[-88,68]],R,false);for(let k=0;k<4;k++)line([[214+k*13,0+k*7],[232+k*10,12+k*6]],O,3);g.restore()}
 }
 g.restore();
 // frieze borders (inside the zoom)
 g.fillStyle=B;g.fillRect(-1200,GY,3500,12);g.restore();
 // ---- fixed bands: word panel on top, pattern and caption field below
 const by=(GY-1010)*zoom+1010+shk*.6;g.fillStyle=O;g.fillRect(0,by+12,W,H-by);meander(by+34,cx*.5+t*20);g.fillStyle=O;g.fillRect(0,by+146,W,H);g.fillStyle=B;g.fillRect(0,by+140,W,7);tongues2(by+300,cx);
 g.fillStyle=O;g.fillRect(0,0,W,392);tongues(396,cx*.5+t*20);g.fillStyle=B;g.fillRect(0,376,W,8);g.fillRect(0,112,W,6);
 let cur=null;for(const w of WORDS)if(t>=w[0])cur=w;if(cur){const n=cur[1].length,fs=n>8?158:n>6?205:230;g.font=`${fs}px Caesar`;g.textAlign='center';g.textBaseline='middle';const ws=[...cur[1]].map(q=>g.measureText(q).width+6),tot=ws.reduce((a,b)=>a+b);let x=W/2-tot/2;[...cur[1]].forEach((q,k)=>{const p=back(cur[0]+k*.03,cur[0]+k*.03+.22,t);if(p>0){g.save();g.translate(x+ws[k]/2,250);g.scale(p,p);g.fillStyle=cur[2];g.fillText(q,0,0);g.restore()}x+=ws[k]})}
 g.drawImage(tex,0,0);return c};
function tongues2(y,cx){g.fillStyle=B;g.fillRect(0,y,W,6);for(let x=-(((cx*.5)%90)+90)%90-90;x<W+90;x+=90){g.beginPath();g.moveTo(x,y+110);g.lineTo(x+45,y+24);g.lineTo(x+90,y+110);g.closePath();g.fill()}g.fillRect(0,y+122,W,6)}
}
