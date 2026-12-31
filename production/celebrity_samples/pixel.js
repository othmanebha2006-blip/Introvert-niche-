// pixel.js : sample style 4, "Pixel Game". Drawn on a 180x320 grid and enlarged six times, 15 steps a second. Hook: who is inside the moving truck?
import VO from 'voice/c.json';
const Q=6,W=180,H=320,TAU=Math.PI*2,sin=Math.sin,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},f=Math.floor;
const mk=(w,h)=>{const x=document.createElement('canvas');x.width=w;x.height=h;const c=x.getContext('2d');c.imageSmoothingEnabled=false;return[x,c]};let out,o,lo,g,sp,s;
const INK='#1b1430';let k;const r=(x,y,w,h,c)=>{k.fillStyle=c;k.fillRect(f(x),f(y),f(w),f(h))};
const pe=(cx,cy,rx,ry,c)=>{k.fillStyle=c;for(let y=-ry;y<=ry;y++){const w=f(rx*Math.sqrt(Math.max(0,1-(y/(ry+.35))**2))+.5);k.fillRect(f(cx-w),f(cy+y),w*2,1)}};
const line=(x0,y0,x1,y1,w,c)=>{const n=Math.max(Math.abs(x1-x0),Math.abs(y1-y0),1);for(let i=0;i<=n;i++)r(x0+(x1-x0)*i/n-w/2+.5,y0+(y1-y0)*i/n-w/2+.5,w,w,c)};
const shade=(c,d)=>'#'+[1,3,5].map(i=>cl(f(parseInt(c.slice(i,i+2),16)*d),0,255).toString(16).padStart(2,'0')).join('');
// ---- people, about 52 x 86 pixels. drawn on their own sheet, then given a dark outline and a shadow side
const LOOK={
 TAYLOR:{skin:'#ffd2b8',hair:'#f2c84e',top:'#e23b6d',leg:'#ffd2b8',shoe:'#c22550',lip:'#e01e37',eye:'#3b83d8',iris:1},
 ROCK:{skin:'#b9794c',top:'#26263a',leg:'#4a5578',shoe:'#1d1a28',big:1,lip:'#8a4a34',eye:'#3a2115'},
 HART:{skin:'#7b4c33',hair:'#1c1218',top:'#ff8a2b',leg:'#2e3b62',shoe:'#fff',small:1,eye:'#2a1712'},
 YOU:{skin:'#e8a77c',hair:'#6b3a24',top:'#3fbf8f',leg:'#7a86c8',shoe:'#fff2dc',eye:'#2a1712'}};
const person=(n,x,y,p={},z=1)=>{const L=LOOK[n],b=p.bob||0;s.clearRect(0,0,120,130);const K=k;k=s;const X=60,Y=20+(L.small?8:0)+b,sk=L.skin,d=shade(sk,.8),ht=shade(L.hair||sk,.76),hl=shade(L.hair||sk,1.18),w=L.big?19:12;
 if(n=='TAYLOR'){pe(X,Y+20,24,24,L.hair);r(X-24,Y+18,48,36,L.hair);r(X-24,Y+50,10,6,L.hair);r(X+12,Y+50,12,6,L.hair);for(const q of[-21,-17,17,21])r(X+q,Y+20,1,32,ht)}
 // legs
 const st=p.step||0;for(const e of[-1,1]){const lx=X+e*(L.big?8:6)-4,ly=Y+66;r(lx,ly,8,15-(L.small?5:0)-Math.max(0,e*st),L.leg);r(lx-(e<0?2:0),ly+13-(L.small?5:0)-Math.max(0,e*st),10,5,L.shoe)}
 // body
 r(X-w,Y+42,w*2,26,L.top);r(X-w-1,Y+44,w*2+2,12,L.top);r(X-4,Y+38,8,5,d);if(n=='TAYLOR'){r(X-14,Y+60,28,9,L.top);r(X-16,Y+66,32,4,L.top);for(let i=0;i<12;i++)r(X-11+(i*7)%23,Y+45+(i*5)%22,1,1,(i+(p.tw||0))%3?'#ff9cc0':'#fff')}if(n=='YOU'){for(let i=0;i<4;i++)r(X-w,Y+46+i*6,w*2,1,'#8ae6c2');r(X-1,Y+43,2,24,'#2b9a70')}if(n=='ROCK'){r(X-5,Y+42,10,4,sk);r(X-w-1,Y+45,4,1,'#5c5f86')}if(n=='HART')r(X-1,Y+44,2,18,'#ffd9a0');
 // arms: angle of the hand
 for(const e of[-1,1]){const a=(e<0?p.aL:p.aR)??0,sx=X+e*(w+1),sy=Y+47,R=L.small?13:17,hx=sx+e*sin(a)*R+e*2,hy=sy+Math.cos(a)*R,ww=L.big?9:6;line(sx,sy,(sx+hx)/2,(sy+hy)/2,ww,L.big||n=='TAYLOR'?sk:L.top);line((sx+hx)/2,(sy+hy)/2,hx,hy,ww-1,n=='YOU'||n=='HART'?L.top:sk);pe(hx,hy+1,L.big?4:3,3,sk);if(L.big&&e>0)for(let i=0;i<3;i++)r(sx-3+i*2,sy+i*2,3,1,'#5b3522')}
 // head
 pe(X-20,Y+24,3,4,d);pe(X+20,Y+24,3,4,d);pe(X,Y+20,20,20,sk);r(X-17,Y+22,34,12,sk);pe(X,Y+31,16,9,sk);
 const lx=(p.look||0)*2,bl=p.blink;for(const e of[-1,1]){const ex=X+e*9;if(bl)r(ex-4,Y+23,8,2,INK);else{const wd=p.wide?1:0;r(ex-4,Y+18-wd,8,10+wd*2,'#fff');r(ex-3,Y+17-wd,6,12+wd*2,'#fff');r(ex-2+lx,Y+19,4,8,L.eye);r(ex-1+lx,Y+21,2,4,INK);r(ex-2+lx,Y+19,2,2,'#fff')}if(n=='TAYLOR'){r(ex-4,Y+17,8,1,INK);r(ex+(e<0?-6:4),Y+18,2,2,INK)}const by=Y+(p.wide?10:n=='TAYLOR'?13:12)-(n=='ROCK'&&e>0?3:0);r(ex-(n=='TAYLOR'?3:5),by,n=='TAYLOR'?6:10,n=='ROCK'?3:n=='TAYLOR'?1:2,n=='TAYLOR'?'#b98a30':'#2a1712')}
 pe(X,Y+29,2,1,d);if(n=='TAYLOR'||n=='YOU'){r(X-15,Y+29,4,2,'#ff9f98');r(X+11,Y+29,4,2,'#ff9f98')}
 const m=p.m||'smile';if(m=='open'){r(X-5,Y+32,10,6,'#6b1020');r(X-4,Y+32,8,2,'#fff');if(L.lip&&n=='TAYLOR'){r(X-6,Y+31,12,1,L.lip);r(X-5,Y+38,10,1,L.lip);r(X-7,Y+30,1,1,L.lip);r(X+6,Y+30,1,1,L.lip)}}else if(m=='o')pe(X,Y+35,3,3,'#6b1020');else{r(X-5,Y+33,10,2,L.lip||'#7a2f28');r(X-6,Y+32,1,1,L.lip||'#7a2f28');r(X+5,Y+32,1,1,L.lip||'#7a2f28')}
 if(n=='HART'){r(X-13,Y+36,26,4,L.hair);r(X-8,Y+30,16,1,L.hair);r(X-15,Y+28,3,10,L.hair);r(X+12,Y+28,3,10,L.hair)}
 // hair
 if(n=='TAYLOR'){pe(X,Y+7,21,8,L.hair);r(X-21,Y+7,42,6,L.hair);for(let i=0;i<7;i++)r(X-20+i*6,Y+12,5,4-(i%2),L.hair);r(X-22,Y+8,5,28,L.hair);r(X+17,Y+8,5,28,L.hair);r(X-12,Y+2,12,2,hl);r(X-16,Y+5,6,2,hl)}
 if(n=='HART'){pe(X,Y+6,19,7,L.hair);r(X-20,Y+7,40,5,L.hair);r(X-20,Y+10,3,10,L.hair);r(X+17,Y+10,3,10,L.hair)}
 if(n=='YOU'){pe(X,Y+6,20,8,L.hair);r(X-21,Y+6,42,6,L.hair);for(const[a,c]of[[-18,4],[-9,7],[0,5],[8,8],[15,4]])r(X+a,Y+2-c+3,6,c+4,L.hair);r(X-21,Y+10,4,8,L.hair);r(X+17,Y+10,4,8,L.hair);r(X-10,Y+2,9,2,hl)}
 if(n=='ROCK'){r(X-11,Y+4,9,2,'#e2a477');r(X-13,Y+6,4,2,'#e2a477')}
 if(p.guitar){const a=p.guitar;pe(X+2,Y+58,11,8,'#c9702e');pe(X-8,Y+57,8,6,'#c9702e');pe(X+1,Y+58,4,3,'#5a2a14');line(X+10,Y+54,X+31,Y+43,3,'#7a4321');r(X+30,Y+39,5,5,'#5a2a14');line(X-6,Y+58,X+30,Y+43,1,'#ffe9c0');pe(X+22+a,Y+50,3,3,sk);pe(X-1,Y+58+a*2,3,3,sk)}
 if(p.box){r(X-15,Y+50,30,20,'#c98d4f');r(X-15,Y+50,30,3,'#e0a868');r(X-2,Y+50,4,20,'#f0cf94');pe(X-15,Y+60,3,3,sk);pe(X+15,Y+60,3,3,sk)}
 // shadow side
 s.globalCompositeOperation='source-atop';s.fillStyle='rgba(40,16,70,.2)';s.fillRect(X+10,Y+40,40,60);s.globalCompositeOperation='source-over';k=K;
 const dx=f(x-60*z),dy=f(y-104*z);const [t2,c2]=person.t||=mk(120,130);c2.clearRect(0,0,120,130);c2.drawImage(sp,0,0);c2.globalCompositeOperation='source-in';c2.fillStyle=p.sil||INK;c2.fillRect(0,0,120,130);c2.globalCompositeOperation='source-over';
 for(const[a,b2]of[[-1,0],[1,0],[0,-1],[0,1]])k.drawImage(t2,dx+a*z,dy+b2*z,120*z,130*z);if(!p.sil)k.drawImage(sp,dx,dy,120*z,130*z)};
// ---- the street
const cloud=(x,y)=>{pe(x,y,14,5,'#fff');pe(x-8,y+2,9,4,'#fff');pe(x+10,y+2,10,4,'#fff');r(x-16,y+5,36,2,'#cfe8fb')};
const tree=(x,y)=>{r(x-3,y-22,6,22,'#8a5230');r(x+1,y-22,2,22,'#6b3c22');pe(x,y-34,16,14,'#2f9a4c');pe(x-4,y-38,10,8,'#4cc065')};
const house=(x,y,w,c,rf)=>{r(x,y-70,w,70,c);r(x+w-6,y-70,6,70,shade(c,.84));for(let i=0;i<8;i++)r(x,y-64+i*8,w,1,shade(c,.92));for(let i=0;i<26;i++)r(x-6+i*1.1,y-70-i,w+12-i*2.2,1,i%5==4?shade(rf,.8):rf);r(x-8,y-71,w+16,3,shade(rf,.7))};
const win=(x,y,on)=>{r(x-1,y-1,20,20,'#fff4e0');r(x,y,18,18,on?'#ffe27a':'#6fc3ef');r(x+2,y+2,5,8,on?'#fff6c8':'#b8e6ff');r(x+8,y,2,18,'#fff4e0');r(x,y+8,18,2,'#fff4e0')};
const street=(t,ev=0)=>{const B=ev?['#ff9b73','#ffb887','#ffd3a0','#ffe6bd']:['#4aa8f0','#63baf6','#85cdfa','#b0e2fd'];B.forEach((c,i)=>r(0,i*42,W,42,c));r(0,168,W,160,'#6cc65a');cloud(30+(t*3)%240-20,34);cloud(140-(t*2)%60,58);for(let i=0;i<10;i++)pe(i*22,168,15,9,'#4aa650')};
const truck=(x,y,open,who,t)=>{ // side opening looks at us
 r(x+2,y+2,122,4,'rgba(20,10,40,.25)');r(x,y-92,96,86,INK);r(x+1,y-91,94,84,'#ff5a4f');r(x+1,y-91,94,8,'#ff8a72');r(x+1,y-14,94,7,'#c93a3a');r(x+97,y-62,28,56,INK);r(x+97,y-61,27,54,'#ffd23f');r(x+103,y-54,17,18,INK);r(x+104,y-53,15,16,'#9fdcff');r(x+106,y-51,4,8,'#e4f7ff');r(x+120,y-20,6,6,'#fff6c0');
 r(x+7,y-80,82,68,INK);const h=66,o_=f(h*open);r(x+8,y-79,80,h,'#ffe98a');for(let i=0;i<9;i++)if(i%2)r(x+8+i*9,y-79,9,h,'#fff3b8');if(who){k.save();k.beginPath();k.rect(x+8,y-79,80,h);k.clip();person(who,x+48,y+2,{sil:'#2a1748'},.75);k.restore()}
 for(let i=0;i<h-o_;i++)r(x+8,y-79+i,80,1,(i+o_)%6==5?'#8f96ae':(i+o_)%6==0?'#e8ecf6':'#c3c9da');if(open<.95){k.fillStyle=INK;k.fillRect(f(x+40),f(y-79+h-o_-5),16,3)}
 for(const wx of[18,76,110]){pe(x+wx,y-4,10,10,INK);pe(x+wx,y-4,4,4,'#c3c9da')}};
const fence=y=>{for(let i=-1;i<23;i++){r(i*8+1,y-20,6,22,'#fff');r(i*8+2,y-22,4,2,'#fff');r(i*8+6,y-20,1,22,'#c9d3ea')}r(0,y-14,W,2,'#e4eaf8');r(0,y-5,W,2,'#e4eaf8')};
// ---- text sits on the same grid
const txt=(str,x,y,size,col,al='left',sh=INK)=>{o.font=`${size*Q}px PS2`;o.textBaseline='top';o.textAlign=al;if(sh){o.fillStyle=sh;for(const[a,b]of[[-1,0],[1,0],[0,-1],[0,1],[1,1],[1,2],[0,2]])o.fillText(str,(x+a)*Q,(y+b)*Q)}o.fillStyle=col;o.fillText(str,x*Q,y*Q)};
const box=(L,t0,t,hot)=>{const y=222,R=(a,b,w,h,c)=>{o.fillStyle=c;o.fillRect(a*Q,b*Q,w*Q,h*Q)},h=18+L.length*16;R(7,y,166,h,INK);R(6,y+1,168,h-2,INK);R(8,y+1,164,h-2,'#fff');R(9,y+2,162,h-4,'#2b3a8f');R(9,y+2,162,3,'#4358bf');let n=f((t-t0)*34);L.forEach((l,i)=>{const u=l.slice(0,Math.max(0,n));n-=l.length;const sz=l.length>17?8:l.length>14?9:10;const X=90-l.length*sz/2;txt(u,X,y+10+i*16,sz,i==hot?'#ffe14d':'#fff','left','#141b52')});if(f(t*4)%2)R(160,y+h-9,6,2,'#fff'),R(161,y+h-7,4,2,'#fff'),R(162,y+h-5,2,2,'#fff')};
const notes=(t,x0,w)=>{for(let i=0;i<6;i++){const u=(t*.7+i/6)%1,x=(i%2?x0+w*(.02+.16*((i*.37)%1)):x0+w*(.82+.14*((i*.37)%1)))+sin(t*4+i)*4,y=150-u*95,c=['#ff5a8a','#ffe14d','#6fe3ff'][i%3];r(x,y,2,9,INK);r(x+1,y,2,9,c);r(x+1,y,6,3,c);pe(x-1,y+9,3,2,c)}};
window.init=async()=>{const a=new FontFace('PS2','url(fonts/press-start-2p-latin-400-normal.woff2)');await a.load();document.fonts.add(a);[out,o]=mk(W*Q,H*Q);[lo,g]=mk(W,H);[sp,s]=mk(120,130);k=g};
const [C0,C1,C2,C3,C4,C5,C6]=VO.map(v=>v[0]);
window.frame=t0=>{const t=f(t0*15+1e-6)/15,n=Math.round(t*15);k=g;let hud=()=>{};const bk=n%38<2;
 if(t<C3){street(t);tree(12,196);house(66,196,88,'#ffe0a8','#c9503f');win(74,142);win(128,142);r(101,160,20,36,'#fff4e0');r(103,162,16,34,'#8a4a2c');r(115,178,2,3,'#ffd23f');r(0,196,W,22,'#a3a7ba');r(0,196,W,3,'#d9dce8');r(0,218,W,102,'#565b78');for(let i=0;i<5;i++)r(((i*48-t*(t<.9?90:0))%240+240)%240-30,262,26,4,'#ffe9a0');
  const sl=1-ss(0,.95,t),x=50+sl*170,op=t<C1-.18?0:t<C1+.32?.8*ss(C1-.18,C1,t):t<C2-.02?.8*ss(C1+.32,C1+.36,C1+.68-t+.32):.8;const q=t<C2-.1?'ROCK':'HART',l2=t>C2+.42;
  const o1=t<C1+.45?.85*ss(C1-.15,C1+.05,t):t<C2-.12?.85*(1-ss(C1+.45,C2-.12,t)):t<C2+.42?.85*ss(C2-.12,C2+.05,t):.85*(1-ss(C2+.42,C2+.56,t)),jit=l2?(n%2?2:-2):0;truck(x+jit,216,o1,o1>.05?q:null,t);if(sl>.02)for(let i=0;i<3;i++)pe(x+132+i*9,206-i*3,5-i,4-i,'#fff');
  person('YOU',25,220,{aL:.3,aR:.4+.15*sin(t*9),look:1,m:l2?'o':'smile',wide:t>C1,blink:bk,bob:n%8<4?0:1});if(t>C1-.1){r(30,108,14,16,INK);r(31,109,12,14,'#fff');r(35,124,4,4,INK)}
  hud=()=>{if(t>C1-.1)txt('?',33,111,10,'#e0282e','left',null);if(t<C1-.05)box(['A CELEBRITY','JUST MOVED IN'],.05,t,0);else box(["AND IT'S..."],t<C2?C1-.05:C2,t,9);txt('NEW NEIGHBOR',90,22,10,'#fff','center')}}
 else if(t<C4-.06){const u=t-C3,B=['#ff6fa5','#ff94bd'];for(let y=0;y<H;y+=2)for(let x=0;x<W;x+=2){const a=Math.atan2(y-140,x-90)+t*.5;r(x,y,2,2,B[f((a/TAU+8)*16)%2])}for(let i=0;i<14;i++){const a=i/14*TAU+t*.4,R=60+((i*37)%50)+u*14,x=90+Math.cos(a)*R,y=130+sin(a)*R*1.2,q=(n+i)%4<2?2:1;r(x-q,y,q*2+1,1,'#fff');r(x,y-q,1,q*2+1,'#fff')}
  pe(90,206,62,9,'#d9457c');const b=u<.14?1:0;person('TAYLOR',90,208+(b?6:0),{aL:.35,aR:1.95+.3*sin(t*14),m:'open',tw:n>>1,wink:1,blink:u>.55&&u<.68},2);if(u<.1){k.fillStyle='rgba(255,255,255,.85)';k.fillRect(0,0,W,H)}
  hud=()=>{txt('NEW NEIGHBOR!',90,16,12,'#ffe14d','center');box(['TAYLOR SWIFT?!'],C3,t,0)}}
 else if(t<C5-.03){street(t);house(100,196,90,'#ffe0a8','#c9503f');win(112,142);win(150,142);tree(8,192);r(0,190,W,140,'#7ad465');for(let i=0;i<24;i++)r((i*41)%178,194+(i*17)%24,2,1,'#57b84a');const wv=2.55+.4*sin(t*22);person('YOU',44,222,{aR:wv,aL:.2,m:'smile',look:1,blink:bk});person('TAYLOR',132,222,{box:1,aL:.5,aR:.5,look:-1,m:t>C4+.45?'open':'smile',tw:n>>1});const h=t-C4-.5;if(h>0){const y=112-h*16;for(const[a,b,w]of[[-5,0,4],[1,0,4],[-6,1,12],[-5,3,10],[-4,5,8],[-2,7,4]])r(132+a,y+b,w,2,'#ff3f6e')}
  hud=()=>box(['YOU WAVE AT HER','ONCE'],C4,t,1)}
 else{const d=t-C5,ev=ss(0,.45,d),song=t>=C6;const sky=song?['#7b3fd0','#a24fd8','#e26bc4','#ff9fb2']:['#ff9b73','#ffb887','#ffd3a0','#ffe6bd'];sky.forEach((c,i)=>r(0,i*44,W,44,c));if(!song){pe(34,120-ev*70,15,15,'#fff3a0');pe(34,120-ev*70,12,12,'#ffd93f')};r(0,176,W,150,'#6cc65a');
  const hy=196;house(28,hy,124,'#ffe0a8','#c9503f');win(40,hy-52,1);win(122,hy-52,1);r(80,hy-38,20,38,'#8a4a2c');
  if(song){const u=t-C6,bb=-20+ss(0,.25,u)*28;r(18,bb-2,144,34,INK);r(20,bb,140,30,'#2b1460');for(let i=0;i<24;i++)r(20+i*6,bb+((n>>1)+i)%2,2,2,i%2?'#ffe14d':'#ff5a8a'),r(20+i*6,bb+28,2,2,i%2?'#ff5a8a':'#ffe14d');for(const e of[-1,1]){k.fillStyle='rgba(255,240,160,.28)';k.beginPath();k.moveTo(90+e*84,40);k.lineTo(90+e*(16+10*sin(t*5)),134);k.lineTo(90+e*(-20+10*sin(t*5)),134);k.fill()}
   person('TAYLOR',90,136+(n%6<3?0:-2),{guitar:sin(t*24)>0?1:-1,m:n%6<3?'open':'smile',tw:n>>1});notes(t,10,160);for(const x of[8,154]){r(x,hy-20,18,30,INK);pe(x+9,hy-11,5,5,'#8f96ae');pe(x+9,hy+2,6-(n%4<2?1:0),6-(n%4<2?1:0),'#8f96ae')}
   for(let i=0;i<9;i++){const x=6+i*21,j=(n+i*3)%8<4?0:3,c=['#ff8a2b','#3fbf8f','#5a7be0','#ff5a8a'][i%4];pe(x,212-j,6,6,['#6b3a24','#1c1218','#f2c84e'][i%3]);r(x-7,217-j,14,14,c);line(x+6,218-j,x+8,204-j,3,'#e8a77c');r(x+6,198-j,5,7,INK);r(x+7,199-j,3,5,'#8fe4ff')}}
  if(!song)person('YOU',90,230,{aL:2.7,aR:2.7,m:'o',blink:d<.35,bob:0});else person('YOU',90,238,{aL:2.35,aR:2.35,m:'open',wide:1,bob:n%2});
  hud=()=>{if(song){const u=t-C6;if(u>.22){txt('#1 SONG IN THE WORLD',90,13,7,'#ffe14d','center',null);txt('"HE WAVED"',90,25,10,'#fff','center',null)}box(["THERE'S A SONG",'ABOUT YOU!'],C6,t,1)}else{txt('7:00 AM',90,20,12,'#fff','center');box(['BY MORNING...'],C5,t,9)}}}
 o.imageSmoothingEnabled=false;o.drawImage(lo,0,0,W*Q,H*Q);hud();return out.toDataURL('image/jpeg',.96).split(',')[1]};
