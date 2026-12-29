/* ============ EP01 : THE FACE THAT NEVER BLINKS ============ */
const CAP=@@CAPS@@;
const LOW=[[9.9,11.27],[12.45,15.4],[54.05,56.5],[61.35,63.45],[64.85,66.1],[28.75,30.6]]; // shots whose caption sits lower
function captions(t){for(const[a,b,s]of CAP)if(t>=a-1e-6&&t<b){if(t>=48.85&&t<50)return;const k=lerp(.86,1,outBack((t-a+.034)/.13));const y=LOW.some(l=>a>=l[0]-.12&&a<l[1]-.05)?1430:1262;let z=96;g.font='700 96px Alm';const w=g.measureText(s).width;if(w>900)z=96*900/w;text(s,540,y,z,'#fffaf0',{k,out:20,b:1.5})}}
const RM=(t,m)=>{for(let i=1;i<m.length;i++)if(t<m[i][0]||i==m.length-1){const a=m[i-1],b=m[i];return a[1]+(t-a[0])*(b[1]-a[1])/(b[0]-a[0])}};
const fillBg=c=>{g.fillStyle=c;g.fillRect(-60,-60,1200,2040)};
const talk=t=>cl(.5+.5*Math.sin(t*23))*(.55+.45*Math.sin(t*9));
/* ---- you, facing camera. age 1 = fifteen, 2 = twenty-five ---- */
function you(o={}){const {age=1,lx=0,ly=0,bl=0,wide=0,glow=0,brow=0,sm=0,tilt=0}=o,A=age==2;
 const sw=A?1.22:1;
 both(s=>blob([[104*sw,240],[150*sw,236],[172*sw,340],[176*sw,460],[182*sw,740],[124*sw,740],[120*sw,440]],T.skin,6,{edge:.12}));
 blob([[-34,70],[34,70],[38,168],[74,206],[0,236],[-74,206],[-38,168]],T.skin,0,{edge:.1,inside:()=>{blob([[-44,70],[44,70],[46,140],[0,156],[-40,134]],T.w3);fringe([[-38,134],[0,156],[44,140]],12,[4,20],3,2)}});
 ink([[-35,100],[-37,160],[-60,196]],5.5,{a:.1,b:.4});ink([[35,100],[37,160],[60,196]],5.5,{a:.1,b:.4});if(A)ink([[-4,150],[2,164],[-3,176]],4,{a:.3,b:.5});
 const sh=[[-58,184,1],[-110*sw,200],[-150*sw,224],[-184*sw,330,1],[-126*sw,344,1],[-120*sw,460],[-126*sw,780,1],[126*sw,780,1],[120*sw,460],[126*sw,344,1],[184*sw,330,1],[150*sw,224],[110*sw,200],[58,184,1],[36,214],[0,226],[-36,214]];
 blob(sh,CREAM,0,{edge:.1,inside:()=>{for(let i=0;i<14;i++){const y=254+i*38;ink([[-240,y+14],[-110,y-4],[0,y+7],[110,y-4],[240,y+14]],17,{a:.01,b:.01,nib:.05,id:60+i})}alpha(.5,()=>{g.globalCompositeOperation='multiply';blob([[80*sw,210],[112*sw,330],[96*sw,440],[104*sw,780],[230*sw,780],[230*sw,200]],T.w2)})}});
 ink([[-58,184],[-36,214],[0,226],[36,214],[58,184]],9,{a:.1,b:.1,nib:.2});ribbon(warp(S(sh,true)),7,{closed:true,id:61});
 g.save();g.rotate(tilt);
 both(s=>{blob([[88,-14],[110,-20],[122,0],[116,28],[98,40],[84,26]],T.skin,6,{edge:.12});ink([[98,-4],[111,0],[107,18]],3.4,{a:.3,b:.6})});
 const H=sym(A?[[0,-104],[56,-92],[92,-48],[96,10],[88,66],[66,108],[34,132],[0,136]]:[[0,-104],[56,-91],[92,-44],[97,12],[84,66],[52,106],[22,122],[0,124]]);
 blob(H,T.skin,0,{edge:.12,ew:24,inside:()=>{alpha(.5,()=>blob([[110,-60],[80,-10],[82,50],[62,96],[14,122],[60,150],[130,70]],T.w3));fringe([[90,-20],[93,30],[80,80],[50,114]],24,[-26,-8],3,6);if(A)for(let i=0;i<46;i++){const a=.35+hs(i,1)*2.45,r=.72+hs(i,2)*.26,x=Math.cos(a)*88*r,y=30+Math.sin(a)*100*r;if(y>70||Math.abs(x)>62)ink([[x,y],[x+1.5,y+7]],2.6)}}});
 ribbon(warp(S(H,true)),7.5,{closed:true,id:62});
 if(A){blob([[-100,14,1],[-112,-44],[-88,-100],[-36,-130],[22,-132],[84,-104],[112,-46],[100,14,1],[90,-20],[84,-46],[52,-62],[8,-54],[-36,-66],[-74,-46],[-90,-18]],T.blk,3)}
 else blob([[-103,2,1],[-110,-46],[-86,-98],[-38,-126],[4,-130],[14,-150,1],[24,-128],[40,-142,1],[48,-122],[88,-94],[110,-44],[104,2,1],[92,-22],[88,-46,1],[70,-34],[50,-60,1],[26,-38],[2,-62,1],[-20,-38],[-46,-58,1],[-66,-32],[-78,-50,1],[-90,-24]],T.blk,3);
 alpha(.55,()=>{ink([[-76,-78],[-46,-106],[-8,-114]],3.6,{col:'#b9ab90'});ink([[-60,-78],[-34,-94],[-10,-100]],2.6,{col:'#b9ab90'});ink([[52,-102],[76,-84],[88,-62]],3,{col:'#b9ab90'})});
 g.translate(lx*22,ly*15);
 both(s=>{alpha(A?.55:.45,()=>blob([[18,22],[36,31],[56,22],[55,38],[38,48],[21,38]],T.w3));
  if(wide>.02){const e=el(37,10,16+wide*3,15+wide*9,9);const E=blob(e,CREAM,0);clip(E,()=>{dot(37+lx*5*s,10+ly*4,9.5,10.5);if(glow)alpha(glow,()=>dot(37+lx*5*s,10+ly*4,6.2,7,'#e23a22'));dot(34*s*s+lx*5*s,6+ly*4,2.6,2.8,CREAM)});ribbon(warp(S(e,true)),5,{closed:true,id:745})}
  else eye(37,12,9.5,14.5,bl,{s,lx,lid:A});
  ink([[20,-20-brow-wide*10],[38,-28-brow-wide*12],[58,-19-brow*.4-wide*7]],A?9:7.5,{a:.3,b:.5});ink([[27,37],[38,41],[49,36]],2.6)});
 ink([[-5,12],[-8,34],[4,42],[11,37]],4.2,{a:.6,b:.4});
 if(A)both(s=>blob([[0,56],[14,51],[32,58],[44,70],[28,68],[12,65],[0,64]],T.blk,2));else both(s=>{for(let i=0;i<4;i++)ink([[6+i*6,56+i*.8],[8+i*6.5,60+i]],2.2)});
 const my=A?80:76;ink([[-24,my-sm*4],[-9,my+2+sm*4],[8,my+2+sm*4],[24,my-sm*5]],5.4,{a:.3,b:.3,nib:.25});ink([[-9,my+13],[9,my+13]],3);
 g.restore()}
/* ---- props ---- */
function boat(o={}){ // side view, centre 0,0 = waterline
 blob([[-430,-92,1],[-330,-52],[-120,-34],[120,-34],[330,-54],[440,-100,1],[380,24],[260,64],[-240,64],[-370,24]],T.w4,8,{edge:.2,inside:()=>{ink([[-420,-60],[-200,-6],[0,0],[200,-6],[430,-66]],6,{col:'#241e19'});ink([[-400,-24],[-200,26],[0,32],[200,26],[400,-30]],5,{col:'#241e19'});fringe([[-300,60],[0,66],[300,58]],40,[6,-34],3.4,5)}});
 ink([[-430,-92],[-330,-54],[-120,-36],[120,-36],[330,-56],[440,-100]],10,{a:.1,b:.1})}
function ripples(cx,cy,w,n,t,seed,c='#f3e9d2'){for(let i=0;i<n;i++){const x=cx+(hs(i,seed)-.5)*w+Math.sin(t*1.3+i)*14,y=cy+i*20+hs(i,seed+1)*12,l=40+hs(i,seed+2)*110;ink([[x-l,y],[x,y+5],[x+l,y-2]],6,{col:i%2?c:'#2b241e',a:.4,b:.4})}}
function pot(o={}){blob([[-44,-70],[-62,-40],[-78,10],[-62,58],[0,72],[62,58],[78,10],[62,-40],[44,-70]],T.w3,7,{edge:.2,inside:()=>fringe([[60,-40],[76,10],[60,56]],20,[-34,6],3.4,5)});blob([[-52,-86],[0,-94],[52,-86],[50,-66],[0,-60],[-50,-66]],T.w2,6);if(o.honey){blob([[-40,-82],[0,-88],[40,-82],[30,-72],[20,-40],[12,-20],[4,-44],[-6,-66],[-20,-52],[-28,-70]],T.w1,4)}}
function bee(x,y,k,t,i){const a=t*(2+hs(i,1)*2)+i*2,X=x+Math.cos(a)*50+Math.sin(a*2.3)*22,Y=y+Math.sin(a*1.4)*34;at(X,Y,k,()=>{alpha(.6,()=>{const f=Math.sin(t*60+i)*6;blob([[0,-6],[-14,-26-f],[4,-28-f],[8,-8]],CREAM,2.4);blob([[4,-6],[10,-28+f],[24,-20+f],[12,-4]],CREAM,2.4)});blob([[-18,0],[-8,-10],[10,-10],[20,0],[10,10],[-8,10]],T.w2,3.4,{inside:()=>{ink([[-4,-14],[-5,14]],5.5);ink([[7,-14],[6,14]],5.5)}})},Math.sin(a)*.4)}
function hive(t,drip=0){limb([[-420,-250],[-120,-214],[160,-236],[460,-200]],46,30,INK);
 blob([[-230,-222],[-60,-214],[120,-226],[240,-214],[236,-60],[170,110],[60,230],[-10,262],[-90,214],[-190,80],[-240,-80]],T.w2,9,{edge:.22,ew:40,inside:()=>{for(let r=0;r<14;r++)for(let c=0;c<11;c++){const x=-250+c*50+(r%2)*25,y=-200+r*36,d=hs(r,c,3);blob([[x,y-17,1],[x+17,y-9,1],[x+17,y+9,1],[x,y+17,1],[x-17,y+9,1],[x-17,y-9,1]],d>.5?T.w3:d>.25?T.w1:T.w4,3.6)}}});
 if(drip>0){const d=drip;blob([[-34,236,1],[-14,300+d*60],[-20,350+d*190],[-6,380+d*200],[8,350+d*190],[4,300+d*60],[24,232,1]],T.w1,5,{edge:.15});ink([[-8,270],[-10,330+d*100]],4,{col:CREAM})}}
function pointArm(){ // finger tip at 0,0, arm goes right
 blob([[0,-2],[40,-20],[92,-24],[120,-52],[176,-62],[214,-40],[420,-34],[700,-60],[700,70],[420,58],[214,44],[150,56],[112,36],[100,12],[40,14],[4,12]],T.skin,7,{edge:.13,inside:()=>fringe([[214,44],[420,56],[640,66]],24,[6,-30],3,8)});
 ink([[104,12],[126,18],[150,12]],4,{b:.6});ink([[112,34],[134,38],[156,32]],4,{b:.6});ink([[92,-24],[112,-14],[104,6]],4.4,{b:.5});ink([[4,-1],[14,2],[6,9]],3)}
function phone(){}
function hut(x,y,k,lit=0,c1=T.w3,c2=T.w5){at(x,y,k,()=>{blob([[-150,-150],[150,-150],[154,60,1],[-154,60,1]],c1,7,{edge:.2});blob([[-36,-90],[34,-90],[36,62,1],[-38,62,1]],lit?T.w1:T.blk,5);if(lit)blob([[78,-96],[120,-96],[120,-50],[78,-50]],T.w1,4);blob([[0,-330],[70,-270],[210,-150],[190,-128],[0,-138],[-196,-126],[-214,-150],[-70,-270]],c2,7,{inside:()=>{for(let i=0;i<22;i++){const x=-190+i*18;ink([[x*.4,-300+Math.abs(x)*.5],[x,-140]],4,{col:'#8d8069',b:.6})}}})})}
/* ---- backgrounds ---- */
function forestFar(){fillBg(T.w3);alpha(.9,()=>blob(el(540,560,420,460,12),T.w2));alpha(.9,()=>blob(el(540,560,300,330,12),T.w1));
 for(let i=0;i<12;i++)mangrove(-40+i*105,960-hs(i,2)*40,.95+hs(i,3)*.4,'#8d8069',700+i,i%2?1:-1);
 for(let i=0;i<6;i++)mangrove([-20,150,300,800,950,1110][i],1080,1.5+hs(i,5)*.4,'#4b433a',720+i,i%2?1:-1);
 blob([[-60,1060],[400,1048],[700,1052],[1140,1064],[1140,2000,1],[-60,2000,1]],T.w3);mangrove(-20,1240,2.3,'#1c1713',740);mangrove(1110,1240,2.4,'#1c1713',741,-1);limb([[-40,120],[300,60],[640,140]],24,6,'#1c1713');clump(120,60,260,130,T.blk,742);clump(940,40,280,130,T.blk,743)}
function fogRiver(){paper();alpha(.8,()=>{blob([[-60,300],[500,240],[1140,320],[1140,520],[500,470],[-60,540]],T.w1)});for(let i=0;i<10;i++)clump(-20+i*125,700-hs(i,4)*40,110,64,'#cfc1a4',800+i,'#b9ab90',12);for(let i=0;i<8;i++)mangrove(i*150,790,.7,'#b9ab90',820+i,i%2?1:-1);
 blob([[-60,760],[1140,756],[1140,2000,1],[-60,2000,1]],T.w1);for(let i=0;i<20;i++){const x=hs(i,1)*1080,y=800+hs(i,2)*1000;ink([[x-90,y],[x,y+4],[x+90,y-2]],5,{col:'#a99c82'})}}
function nightRiver(){fillBg(T.w5);alpha(.7,()=>blob([[-60,200],[500,120],[1140,240],[1140,460],[500,380],[-60,470]],T.w4));blob(el(800,360,92,92,14),T.paper,0);alpha(.5,()=>blob(el(800,360,140,140,14),T.w4));blob(el(800,360,92,92,14),T.paper,0);
 for(let i=0;i<40;i++)dot(hs(i,31)*1080,60+hs(i,32)*560,2.5+hs(i,33)*3,2.5+hs(i,33)*3,'#d8cbb0');for(let i=0;i<10;i++)clump(-20+i*125,760-hs(i,4)*40,120,80,T.blk,840+i,INK,12);
 blob([[-60,820],[1140,816],[1140,2000,1],[-60,2000,1]],T.w4);for(let i=0;i<24;i++){const x=640+hs(i,1)*320,y=850+i*34;ink([[x-70,y],[x,y+4],[x+70,y-2]],7,{col:'#d8cbb0'})}}
function wall(c=T.w2){fillBg(c);const r=rng(3);for(let i=0;i<34;i++)ink([[r(-50,1080),i*58],[r(200,800),i*58+r(-14,14)],[r(300,1140),i*58+r(-10,10)]],r(4,9),{col:'#a3967e',a:.4,b:.6});for(let i=0;i<9;i++){const x=r(40,1040),y=r(60,1800);ink([[x,y],[x+r(-20,20),y+40],[x+r(-30,30),y+90]],4,{b:.8})}}
const yard=()=>layer('C',village);
/* ---- shots (t = video time, u = time since the cut) ---- */
// the globe stops dead at STOP, the knife falls at once and lands 0.40 s later; everything after runs SKIP s earlier
const SKIP=20/30,KLAND=4.39-SKIP,KSTOP=KLAND-.4;
const lonA=t=>TG[0]-1420*Math.pow(1-cl(t/KSTOP),1.8);
function shA(t){const q=1-cl(t/KSTOP),spd=cl(Math.pow(q,1.35)*1.5-.1)*.9;layer('A',()=>{paper();splat(GX,GY,660,46,3,INK)});
 cam(1+.014*t,GX,GY,()=>{enso(GX,GY,GR+42,58,INK,.05*t);globe(GX,GY,GR,lonA(t),12,'light',spd);globeHatch(GX,GY,GR,INK);ribbon(warp(S(el(GX,GY,GR,GR,28),true)),13,{closed:true,id:5,nib:.6});
  const tx=GX,ty=GY-GR*Math.sin((TG[1]-12)*Math.PI/180),up=0,dr=Math.pow(cl((t-KSTOP)/.4),1.6),y=lerp(ty-195+Math.sin(Math.min(t,KSTOP)*7)*7-up,ty,dr);
  if(dr>.2)for(let i=0;i<7;i++)ink([[tx-60+i*20,y-240-hs(i,2)*20],[tx-60+i*20,y-120-hs(i,3)*100]],6,{a:.7,b:.1,nib:.1});
  at(tx,y,1,()=>blade(),(1-dr)*(Math.sin(t*9)*.05+q*Math.sin(t*41)*.02)+dr*.2)});
 text('Where do you wake up',540,268,96,INK,{b:1.5});text('this time?',540,390,122,RED,{b:2})}
const sC1=t=>shotC1(RM(t,[[6.85,4],[7.72,4.87]])),sC2=t=>shotC2(RM(t,[[7.72,4.92],[8.9,5.95]]));
const sD=t=>shotD(RM(t,[[8.85,5.95],[9.22,6.36],[9.5,6.64]])),sE=t=>shotE(RM(t,[[9.5,6.76],[10.1,7.13],[10.42,7.37],[11.4,8.35]]));
const sF=t=>shotF(RM(t,[[11.27,8],[11.78,8.36],[12.08,8.68],[12.45,9.05]])),sG=t=>shotG(RM(t,[[12.45,9.05],[12.8,9.4],[13.4,10]]));
const reeds=(t,a,b,y0,h,w,seed,c1,c2)=>{for(let i=a;i<b;i++)reed(i*32-20,1980,h+hs(i,seed)*200-(y0||0),(hs(i,seed+1)-.5)*150,w,i%4?c1:c2,Math.sin(t*2.6+i*.7)*11)};
// but never if you're looking at it : he turns and stares, the tiger backs off
function sH(t,u){const a=cl((u-.72)/.2),f=ss(.9,1.15,u),sx=Math.cos(a*Math.PI);cam(1+.05*u,540,860,()=>{layer('H',forestFar);reeds(t,0,38,0,760,14,5,'#2b241e','#6d6353');
 const cr=ss(0,.6,u);at(400,690,1.72,()=>dadSide({msk:0,wide:lerp(0,1.3,f)}),.02+f*.03,Math.abs(sx)<.1?.1:sx);
 if(a>0&&a<1)for(let i=0;i<3;i++)ink([[250,560+i*60],[400,540+i*60],[560,566+i*60]],8,{col:CREAM,a:.4,b:.4});
 at(lerp(900,820,cr)+f*95+ss(1.2,1.9,u)*90,1080+Math.sin(u*9)*5*(1-f),1.5,()=>tigerSide({ear:f*.9,ly:lerp(0,-4,f)}),.04+f*.09);reeds(t,0,36,60,600,27,15,T.blk,'#53493d')})}
// so the face has big eyes : they pop open
function sI(t,u){const p=(t-16.12)/.16;cam((1+.05*u)*(p>0?1.05:1),540,800,()=>{layer('I',()=>wall(T.w4));if(p>0)burst(540,770,470,1050,40,PAPER,BO%3+20,out3(p));
 at(540,800,3.35,()=>{mask({str:true,rim:14,eO:p>0?1:.03,eK:p>0?1+.32*outBack(p,2.6):1,pin:p>0?.75:1,lines:.9})},Math.sin(t*3)*.012);
})}
// and it never blinks : staring contest
function sJ(t,u){cam(1+.05*u,540,800,()=>{layer('J',()=>{wall(T.w2);blob([[-60,1300,1],[1140,1290,1],[1140,2000,1],[-60,2000,1]],T.w3)});
 ink([[760,250],[690,520]],5);ink([[760,250],[846,520]],5);dot(760,246,12);at(770,640,2.15,()=>mask({rim:14,lx:-.75,ly:.25,eK:1.15,pin:.85}),Math.sin(t*1.6)*.02);
 at(300,900,2.0,()=>boy({lx:1,ly:-.5,bl:blink(t,[17.55,17.95,18.12,18.45]),tilt:.1,brow:9,sm:0}))})}
// your dad goes into the forest for honey
function sK(t,u){const st=u*8;cam(1+.045*u,540,760,()=>{layer('K',forestFar);
 at(800,430,.62,()=>hive(t,.2));for(let i=0;i<5;i++)bee(790,520,.8,t,i);reeds(t,0,36,0,560,14,5,'#2b241e','#6d6353');
 const k=lerp(1.5,1.12,cl(u/1.9)),x=430+u*20+Math.sin(st)*5,y=lerp(760,790,cl(u/1.9))-Math.abs(Math.sin(st))*9;
 at(x,y,k,()=>{dad();for(const[w,c]of[[7,INK],[3.4,'#f6edd8']])both(()=>ink([[46,8],[84,-13],[108,-18]],w,{a:.01,b:.01,nib:.1,col:c}));at(3,15,.5,()=>mask({rim:22,pin:.8,lines:1.4}),.06);at(-246,470,1.1,()=>pot());ink([[-196,300],[-222,380],[-240,400]],22,{a:.05,b:.05})},Math.sin(st)*.012);
 reeds(t,0,36,40,560,27,15,T.blk,'#53493d')})}
// and your mom takes off her red sari : it lands on the line
function sL(t,u){const f=outBack((t-22.0)/.42,1.3),gone=cl((t-21.75)/.2);cam(1+.05*u,540,800,()=>{yard();
 g.save();if(t>22.25){const c=new Path2D();c.rect(-100,-100,1280,890);g.clip(c)}at(540,590+Math.sin(u*4)*2,2.05,()=>mum({arm:0,bl:Math.max(blink(t,[21.2]),0),ly:gone*.9,tilt:gone*.05,plait:1}));g.restore();
 ink([[-40,770],[540,800],[1120,764]],9);if(t>21.95){const y=lerp(-1900,0,f),sway=Math.sin(t*5)*12*Math.exp(-(t-22.2)*1.2);g.save();g.translate(0,y);
  blob([[150,776],[540,792],[930,772],[950+sway,1200],[920+sway,1700,1],[740+sway,1740],[540+sway,1700],[340+sway,1746],[130+sway,1700,1],[136+sway,1200]],T.red,8,{edge:.25,ew:34,inside:()=>{for(let i=0;i<9;i++)ink([[200+i*86,780],[196+i*88+sway*.6,1200],[180+i*90+sway,1720]],10,{a:.1,b:.5,col:'#6d140c'});ink([[100+sway,1590],[540+sway,1640],[960+sway,1590]],54,{a:.01,b:.01,nib:.05,col:CREAM});for(let i=0;i<14;i++)dot(150+i*62+sway,1604+Math.sin(i/13*3.1)*28,11,11,RED)}});g.restore()}})}
function sM(t,u){const e=outBack(u/.3,1.2);cam(1+.05*u,540,800,()=>{yard();at(540,lerp(640,600,e),2.15,()=>mum({wh:1,veil:1,arm:0,plait:0,ly:lerp(1,.1,ss(.5,.8,u)),bl:u<.55?1:0,br:4}))})}
// here, white is for widows
const W1=(x,y,k,o)=>at(x,y,k,()=>mum({wh:1,veil:1,arm:0,plait:0,...o}));
function sN(t,u){cam(1+.05*u,540,800,()=>{layer('N',fogRiver);W1(215,760,1.65,{bl:1,ly:.9,tilt:.08});W1(865,760,1.65,{bl:1,ly:.9,tilt:-.08});W1(540,650,1.95,{ly:.8,bl:blink(t,[25.9]),br:5,tear:ss(.9,1.6,u)})})}
// but your dad is still alive
function sO(t,u){const b=Math.max(0,Math.sin((t-27.5)*9)),on=outBack((t-27.62)/.22,2.2);cam(1+.05*u,520,800,()=>{layer('H',forestFar);reeds(t,0,38,0,760,14,5,'#2b241e','#6d6353');const st=u*6;
 at(500-u*16,680-Math.abs(Math.sin(st))*7,1.95,()=>{dadSide({bl:blink(t,[27.4,28.4]),px:Math.sin(t*2)*.8});if(on>0)at(20,232,.62*on*(1+.14*b),()=>{blob([[0,62,1],[-30,32],[-56,2],[-58,-30],[-34,-48],[-12,-40],[0,-22,1],[12,-40],[34,-48],[58,-30],[56,2],[30,32]],T.red,8,{edge:.2});ink([[-34,-20],[-28,-34],[-16,-36]],6,{col:CREAM})})},Math.sin(st)*.01);reeds(t,0,36,40,600,27,15,T.blk,'#53493d')})}
// she wears it so he comes home : waiting with a lamp
function lamp(t){blob([[-62,0],[-40,-14],[40,-14],[62,0],[40,30],[-40,30]],T.w3,7);const f=Math.sin(t*17)*4;blob([[0,-96+f,1],[20,-50],[16,-22],[0,-14],[-16,-22],[-20,-50]],T.red,5);blob([[0,-60+f,1],[8,-34],[0,-22],[-8,-34]],CREAM,0)}
function dadBoat(o={},k=1.55){const c=new Path2D();c.rect(-900,-1400,1800,1390);g.save();g.clip(c);at(-20,-700,k,()=>dadSide(o));g.restore();if(o.pot)at(240,-110,1.25,()=>pot({honey:1}));boat()}
function sP(t,u){cam(1+.05*u,540,800,()=>{layer('P',nightRiver);const Y=1060,gl=g.createRadialGradient(660,Y,20,660,Y,560);gl.addColorStop(0,'rgba(246,230,190,.55)');gl.addColorStop(1,'rgba(246,230,190,0)');g.fillStyle=gl;g.fillRect(0,400,1200,1300);
 at(110+u*36,905,.24,()=>dadBoat());ripples(150,930,200,4,t,9);
 W1(690,620,1.85,{arm:2,lx:-.9*ss(.4,.7,u),ly:.1,bl:blink(t,[29.2]),br:4});at(690,Y+Math.sin(t*2)*3,1.3,()=>{both(s=>{blob([[40,16],[70,-10],[98,2],[150,90],[210,190],[150,250],[96,150],[54,60]],T.skin,6,{edge:.12});blob([[128,100],[196,70],[270,250],[250,420,1],[120,400,1],[110,220]],T.mask,6,{edge:.12,inside:()=>fringe([[196,70],[270,250],[250,400]],16,[-30,12],3,4)})});lamp(t)})})}
// days later, he does
function sQ(t,u){const e=out3(u/1.3),b=Math.sin(t*3)*5;cam(1+.05*u,540,800,()=>{layer('Q',riverBack);hut(150,840,1.05);at(lerp(1150,590,e),1150+b,1.02,()=>{dadBoat({bl:blink(t,[31.9]),px:.2,pot:1})},Math.sin(t*2)*.012);ripples(560,1215,900,9,t,3);})}
function sR(t,u){const p=(t-32.92)/.16;cam((1+.05*u)*(p>0?1.04:1),540,800,()=>{yard();if(p>0)burst(540,720,430,1050,40,T.red,BO%3+20,out3(p));
 if(p<=0)W1(540,600,2.1,{ly:.2,bl:0});else at(540,600,2.1*(1+.05*Math.exp(-p*2)*Math.cos(p*5)),()=>mum({arm:0,sm:1.3,bl:Math.max(0,blink(t,[33.6])),tilt:.03}))})}
function sS(t,u){cam(1.25*(1+.05*u),540,900,yard);cam(1+.05*u,540,850,()=>at(540,740,2.75,()=>you({age:1,bl:blink(t,[34.65]),brow:2,tilt:.02})))}
// every spring: the face, the white, the red
function sT(t,u){layer('T',()=>{fillBg(T.w5)});const P=[[36.11,'a'],[36.93,'b'],[37.65,'c']];cam(1+.018*u,540,740,()=>{for(let i=0;i<3;i++){const x=42+i*338,y=230,w=320,h=1350,q=(t-P[i][0]-.04)/.2;
  const pt=new Path2D();pt.rect(x,y,w,h);g.save();g.clip(pt);g.fillStyle=i==2&&q>0?T.paper:i==1&&q>0?T.w2:T.w1;g.fillRect(x,y,w,h);
  if(q<=0){const B=S([[x-20,y+760+i*30],[x+90,y+650],[x+200,y+560],[x+340,y+470]]);limb([[x-20,y+760+i*30],[x+90,y+650],[x+200,y+560],[x+340,y+470]],20,9,INK);for(let j=0;j<8;j++){const e=B[Math.floor((j+.5)/8*(B.length-1))],X=e[0]+(hs(j,i)-.5)*30,Y=e[1]+(j%2?-34:30);ink([[e[0],e[1]],[X,Y]],5);for(let a=0;a<5;a++)blob(el(X+Math.cos(a*1.257)*17,Y+Math.sin(a*1.257)*17,13,13,6),CREAM,3.4);dot(X,Y,7)}for(let j=0;j<5;j++){const v=(t*.35+hs(j,i,2))%1;blob(el(x+hs(j,i,3)*w+Math.sin(t*2+j)*20,y+500+v*820,11,7,6),CREAM,3)}}
  else{const k=lerp(.75,1,outBack(q,2));if(i==0)at(x+w/2,y+500,1.42*k,()=>mask({rim:12,pin:.85}));if(i==1)W1(x+w/2,y+470,1.28*k,{ly:.6,bl:1,br:3});if(i==2)at(x+w/2-6,y+470,1.28*k,()=>mum({arm:0,sm:1}))}
  g.restore();ribbon(warp([[x,y],[x+w,y],[x+w,y+h],[x,y+h]].flatMap((p,j,a)=>{const n=a[(j+1)%4];return[...Array(12)].map((_,m)=>[lerp(p[0],n[0],m/12),lerp(p[1],n[1],m/12)])})),10,{closed:true,id:900+i,nib:.2,col:PAPER})}})}
// then one spring the boat comes back without him
function sU(t,u){cam(1+.045*u,540,860,()=>{layer('U',fogRiver);const e=1-Math.pow(1-cl(u/2.7),2);at(lerp(960,520,e),940+Math.sin(t*1.8)*6,1.12,()=>{limb([[-250,-60],[60,-150],[400,-210]],13,11,INK);at(200,-70,.85,()=>pot(),1.25);blob([[-300,-70],[-200,-66],[-196,-40],[-300,-46]],T.w5,4);boat()},.035*Math.sin(t*1.3)+.02);ripples(560,1020,1000,14,t,5,'#f3e9d2');
 alpha(.55,()=>{for(let i=0;i<4;i++){const x=((i*420+t*30)%1700)-300;blob([[x,700+i*34],[x+220,672+i*34],[x+460,704+i*34],[x+220,730+i*34]],T.paper)}})})}
// they only give you the face
function sV(t,u){const e=out3(u/.55);cam(1+.05*u,540,800,()=>{layer('V',()=>{wall(T.w3);alpha(.5,()=>blob(el(540,760,520,620,12),T.w2))});at(540,lerp(1250,800,e),2.75,()=>{both(()=>handGrip(0));ink([[-91,-12],[-126,30],[-118,100],[-140,140]],4.5,{b:.3});ink([[91,-12],[120,16]],4.5,{b:.2});mask({cr:1,pin:.95,ly:.1,rim:10});both(()=>handGrip(1))},lerp(.1,.03,e))})}
function sW(t,u){cam(1+.10*u,540,740,()=>{layer('W',()=>fillBg(T.blk));at(540,860,5.0,()=>mask({cr:1,pin:.8,lines:.8,str:false}))})}
// never wears red again : the lid closes on it
function sX(t,u){const c=in3((t-45.45)/.42),ang=c;cam(1+.05*u,540,860,()=>{layer('X',()=>{wall(T.w2);blob([[-60,1180,1],[1140,1170,1],[1140,2000,1],[-60,2000,1]],T.w4)});
 const h=lerp(-330,60,ang);{const c=new Path2D();c.rect(-100,-100,1280,1000);g.save();g.clip(c);W1(540,300,1.35,{ly:.9,bl:ss(45.75,45.95,t),br:5,arm:2});g.restore()}if(h<0)blob([[180,820,1],[205,820+h,1],[875,820+h,1],[900,820,1]],T.w4,8,{edge:.2,inside:()=>{for(let i=0;i<4;i++)ink([[180,820+h*(i+.5)/4],[900,820+h*(i+.5)/4]],5)}});
 if(c<.98)blob([[190,820,1],[890,820,1],[880,980,1],[200,980,1]],T.blk,6);if(c<.98){blob([[230,800],[380,752],[560,764],[720,744],[850,800],[850,960],[230,960]],T.red,7,{edge:.25,inside:()=>{ink([[230,850],[540,820],[850,856]],9,{col:'#6d140c'});ink([[230,900],[540,874],[850,906]],9,{col:'#6d140c'});ink([[300,780],[420,770],[500,800]],7,{col:'#6d140c'});ink([[600,752],[604,860],[590,960]],40,{a:.01,b:.01,nib:.05,col:CREAM});for(let i=0;i<5;i++)dot(601,775+i*42,9,9,RED)}})}
 if(h>=0)blob([[168,820-h,1],[912,820-h,1],[900,850,1],[180,850,1]],T.w3,8,{edge:.2,inside:()=>ink([[180,800],[900,800]],5)});
 blob([[190,846,1],[890,846,1],[876,1180,1],[204,1180,1]],T.w3,9,{edge:.2,inside:()=>{for(let i=0;i<3;i++)ink([[180,930+i*84],[900,926+i*84]],6);both_(0,s=>0);for(const x of[270,810])ink([[x,846],[x,1180]],30,{a:.01,b:.01,nib:.05,col:'#2b241e'})}});blob([[500,850],[580,850],[576,930],[504,930]],T.w1,6);dot(540,886,9,12);
 if(c>=1){const q=(t-45.87)/.25;if(q<1)for(let i=0;i<8;i++){const s=i<4?-1:1,x=540+s*(370+out3(q)*90),y=790+(i%4)*24;ink([[x,y],[x+s*50*(1-q),y-14]],8*(1-q)+2,{b:.6})}}})}
const ARMS=[[-1,262,560,.18],[1,822,520,-.2],[-1,240,860,-.12],[1,844,840,.14]];
function blame(t,t0,step){for(const[i,a]of ARMS.entries()){const q=(t-t0-i*step)/.2;if(q<=0)continue;const e=outBack(q,1.5),j=Math.sin(t*14+i*2)*5;at(lerp(a[0]<0?-420:1500,a[1],e)+j,a[2],1.0,()=>pointArm(),a[0]<0?a[3]:a[3],a[0])}}
function sY(t,u){cam(1+.05*u,540,760,()=>{layer('Y',()=>wall(T.w3));W1(540,620,1.9,{lx:Math.sin(t*2.4)*.5,ly:.5,br:6,bl:blink(t,[47.1])});blame(t,46.85,.33)})}
function sZ(t,u){const a=(t-48.98)/.16,b=(t-49.34)/.16,sh=Math.exp(-(t-49.34)*9)*(b>0)*Math.sin(t*90)*9;cam(1+.05*u,540,760,()=>{g.translate(sh,0);layer('Z',()=>fillBg(T.blk));W1(540,960,1.9,{ly:1,bl:ss(.7,.8,u),br:7,tear:ss(.2,.9,u)});if(a>0)text('HUSBAND',540,390,205,'#e2452c',{k:lerp(1.7,1,out3(a)),b:3,ls:6,rot:-.03});if(b>0)text('EATER',540,600,235,'#e2452c',{k:lerp(1.7,1,out3(b)),b:3,ls:10,rot:.02})})}
function sAA(t,u){cam(1.25*(1+.05*u),540,900,yard);cam(1+.05*u,540,850,()=>at(540,690,2.7,()=>you({age:2,bl:blink(t,[50.7]),brow:1})))}
// no money : an empty tin, a moth
function sBB(t,u){const o=ss(.1,.35,u);cam(1+.05*u,540,850,()=>{layer('BB',()=>{wall(T.w2);blob([[-60,1180,1],[1140,1170,1],[1140,2000,1],[-60,2000,1]],T.w4)});
 blob([[292,812,1],[788,812,1],[800,lerp(800,520,o),1],[280,lerp(800,520,o),1]],T.w3,8,{edge:.2,inside:()=>{ink([[310,560],[540,554],[770,560]],5);ink([[310,770],[540,764],[770,770]],5)}});blob([[290,820],[540,770],[790,820],[540,870]],T.blk,6);blob([[290,820,1],[540,872],[790,820,1],[780,1180,1],[300,1180,1]],T.w2,9,{edge:.2,inside:()=>{fringe([[780,860],[784,1000],[776,1170]],30,[-60,8],4,5);text('RUPEES',540,1090,84,INK,{b:1})}});
 const f=cl((u-.35)/1.2);if(f>0){const x=540+Math.sin(f*7)*150,y=lerp(810,360,f),w=Math.abs(Math.sin(t*22));at(x,y,1.6,()=>{both(s=>{blob([[4,-6],[52*(.3+w*.7),-46],[70*(.3+w*.7),-14],[40*(.3+w*.7),8],[4,6]],T.w1,4,{edge:.15});});blob(el(0,0,7,20,8),T.w4,3);both(s=>ink([[2,-18],[12,-36]],3))},Math.sin(f*9)*.3)}})}
function sCC(t,u){cam(1+.05*u,540,800,()=>{layer('CC',()=>{forestFar();alpha(.45,()=>fillBg(T.w2))});at(540,680,1.75,()=>hive(t,ss(.3,1.4,u)));for(let i=0;i<9;i++)bee(300+hs(i,51)*480,420+hs(i,52)*560,1.5,t,i)})}
// your son ties the face to the back of your head
function sDD(t,u){const T0=54.85,LD=55.35;cam(1+.045*u,540,760,()=>{layer('E',riverBack);const m=out3((t-T0)/(LD-T0)),rel=out3((t-55.5)/.2),tug=t>55.75?Math.exp(-(t-55.75)*7)*Math.sin((t-55.75)*40)*7:0,K=.48,R=-.08;
 at(540,690,2.6,()=>{dad({you:1});if(t>=T0&&t<55.5)at(lerp(-330,2,m),lerp(130,15,m),lerp(.85,K,m),()=>{both(()=>at(0,22,.95,()=>handGrip(0)));mask({cr:1,pin:.95,lines:1.25,rim:26});both(()=>at(0,22,.95,()=>handGrip(1)))},lerp(-.35,R,m));
  else if(t>=55.5){at(2,15,K,()=>mask({cr:1,pin:.8,lines:1.35,rim:22}),R);for(const[w,c]of[[7,INK],[3.2,'#f6edd8']])both(s=>{const hx=2*s+91*K,hy=15-12*K-R*-40*K*s;ink([[hx,hy],[84,lerp(20,-13,rel)],[107,lerp(26,-20,rel)]],w,{a:.01,b:.01,nib:.1,col:c});ink([[107,lerp(26,-20,rel)],[lerp(110,132,rel),lerp(40,0,rel)],[lerp(100,150,rel)+tug,48]],w,{a:.01,b:.01,nib:.1,col:c})});both(()=>at(lerp(100,154,rel)+tug,lerp(64,50,rel),.58,()=>fist(),-.35))}})})}
function sD2(t,u){const e=out3(u/.4);cam(1+.05*u,540,800,()=>{yard();at(540,640,2.5,()=>boy({ly:.5*(1-ss(.5,.7,u)),bl:blink(t,[54.6]),brow:6,sm:0}));at(540,lerp(1500,1140,e),1.5,()=>{both(()=>handGrip(0));mask({cr:1,pin:.9});both(()=>handGrip(1))})})}
function sEE(t,u){cam(1+.05*u,540,800,()=>{layer('EE',()=>{wall(T.w3);blob([[210,180,1],[870,180,1],[884,2000,1],[196,2000,1]],T.w5,12);for(const x of[170,910])limb([[x,2000],[x+6,900],[x,160]],56,48,'#2b241e');limb([[90,176],[540,160],[990,176]],58,54,'#2b241e')});W1(540,620,2.05,{ring:1,ly:lerp(.8,0,ss(.45,.7,u)),bl:u<.5?1:blink(t,[57.6]),br:5,tear:ss(1.1,1.8,u)*.8})})}
function sFF(t,u){cam(1+.04*u,540,860,()=>{layer('H',forestFar);const st=u*5;at(540,960-Math.abs(Math.sin(st))*4,.85,()=>{dad({you:1});at(3,15,.5,()=>mask({cr:1,rim:22,pin:.85,lines:1.7}))});reeds(t,0,36,0,500,24,15,'#241e19','#6d6353');alpha(.5,()=>{for(let i=0;i<4;i++){const x=((i*430+t*24)%1750)-320;blob([[x,960+i*40],[x+240,930+i*40],[x+500,966+i*40],[x+240,996+i*40]],T.w1)}})})}
function sGG(t,u){cam(1+.05*u,540,800,()=>{layer('H',forestFar);at(540,680+Math.sin(u*4)*2,2.5,()=>you({age:2,sm:.9*ss(.7,1,u),bl:blink(t,[60.3]),lx:Math.sin(u*2.4)*.4}));reeds(t,0,36,0,300,27,15,T.blk,'#53493d')})}
function sHH(t,u){const lk=u<.75?-.7:u<1.35?.9:.1;cam(1+.05*u,600,800,()=>{layer('H',forestFar);reeds(t,0,38,0,760,14,5,'#2b241e','#6d6353');const st=u*6;at(470-u*14,690-Math.abs(Math.sin(st))*6,2.0,()=>dadSide({you:1,cr:1,bl:blink(t,[62.4]),px:lk,py:u<.75?-.2:.5,pin:.85}),Math.sin(st)*.01);
 for(let i=-1;i<2;i++)alpha(.75*cl(u*3),()=>ink([[850,656+i*26],[1010,650+i*90]],7,{col:INK,a:.2,b:.7}));reeds(t,0,36,40,560,27,15,T.blk,'#53493d')})}
function sII(t,u){const w=outBack((t-63.78)/.14,2);if(t>=64.02)return shotF(RM(t,[[64.02,8.3],[64.16,8.4],[64.6,8.5],[64.85,8.66]]));cam((1+.05*u)*(w>0?1.07:1),540,780,()=>{layer('II',()=>{forestFar();alpha(.72,()=>fillBg(INK))});at(540,740,3.4,()=>you({age:2,wide:cl(w,0,1.2),brow:cl(w)*5,sm:w>0?-.4:.3}))})}
// it's in front of you
function sJJ(t,u){cam(1+.06*u,480,860,()=>{layer('JJ',()=>{forestFar();alpha(.45,()=>fillBg(T.blk))});reeds(t,0,38,0,760,14,5,'#1c1713','#4b433a');
 at(690,660,1.7,()=>dadSide({you:1,cr:1,wide:1.1,px:.9}));at(lerp(60,140,out3(u/.35)),930,1.9,()=>tigerSide({ear:.4,ly:-3}),-.03,-1);reeds(t,0,36,60,470,27,15,T.blk,'#3a332c')})}
// silence: the face on the water
function sKK(t,u){cam(1+.05*u,540,860,()=>{layer('KK',()=>{fillBg(T.w5);for(let i=0;i<40;i++){const x=hs(i,1)*1080,y=hs(i,2)*1920;ink([[x-110,y],[x,y+5],[x+110,y-2]],7,{col:i%3?'#241e19':'#6d6353'})}});
 for(let i=0;i<4;i++){const v=(u*.5+i*.25)%1;alpha((1-v)*cl(v*6),()=>ribbon(warp(S(el(540,860,240+v*420,290+v*420,22),true)),lerp(11,4,v),{closed:true,id:950+i,nib:.35,col:'#d8cbb0'}))}
 at(540+Math.sin(t*1.7)*8,860+Math.sin(t*2.1)*6,2.1,()=>mask({cr:1,pin:.85,lx:0,ly:-.1}),.32+Math.sin(t*1.4)*.04);ink([[720,900],[800,960],[780,1050],[850,1110]],7,{col:'#f6edd8',b:.5});});if(u<.12)alpha(1-u/.12,()=>{g.fillStyle='#a3200f';g.fillRect(0,0,1080,1920)})}
// and the worst part? this is real.
function sLL(t,u){const li=t>68.5;cam(1+.05*u,540,860,()=>{layer('LL',()=>{nightRiver();blob([[-60,1000,1],[1140,990,1],[1140,2000,1],[-60,2000,1]],T.w5);});for(const[x,y,k]of[[180,1010,.8],[900,1000,.85],[520,960,.62]])hut(x,y,k,0,T.w4,T.blk);
 if(li){const a=cl((t-68.5)/.15);alpha(a,()=>{for(const[i,p]of[[190,1010],[890,1010],[540,960]].entries())W1(p[0],p[1],i==2?1.6:1.4,{ly:.2,br:4,bl:blink(t,[69.2+i*.1])})})}});const d=1-cl(u/.35);if(d>0)alpha(d,()=>{g.fillStyle='#0c0907';g.fillRect(0,0,1080,1920)})}
// three thousand
function widow(k){W1(0,0,k,{ly:.5,br:4})}
let WD=null;function sMM(t,u){const p=ss(0,1.0,t-69.75),n=Math.round(3000*p/50)*50,z=lerp(1.75,1,ss(0,2.4,u));if(!WD){WD=[0,1,2].map(i=>{const c=mk(330,640),o=g,uu=U,b=BO;g=c.getContext('2d');U=1;BO=i;SID=4000;at(165,110,.62,()=>mum({wh:1,veil:1,arm:2,plait:0,ly:.6,br:4,bl:i==2?1:0}));g=o;U=uu;BO=b;return c})}
 layer('MM',()=>fillBg(T.w5));cam(z,540,900,()=>{for(let r=0;r<13;r++)for(let c=0;c<9;c++){const X=-100+c*146+(r%2)*70,Y=360+r*122,d=hs(r,c,5);if(d>p*1.15+.06)continue;g.drawImage(WD[(d*30|0)%7==0?2:(BO+c)%2],X-112,Y-70,224,434)}});
 const gr=g.createLinearGradient(0,0,0,640);gr.addColorStop(0,'rgba(23,18,15,1)');gr.addColorStop(.68,'rgba(23,18,15,.92)');gr.addColorStop(1,'rgba(23,18,15,0)');g.fillStyle=gr;g.fillRect(0,0,1080,640);text(n>=1000?Math.floor(n/1000)+','+String(n%1000).padStart(3,'0'):String(n),540,400,270,'#e2452c',{b:3,ls:6,k:1+.07*Math.exp(-(t-71.35)*8)*(t>71.35)})}
function sNN(t,u){cam(1+.05*u,540,760,()=>{layer('Y',()=>wall(T.w3));W1(540,640,1.75,{ly:lerp(.6,0,ss(.8,1.1,u)),br:6,bl:blink(t,[73.6]),tear:ss(.3,1.1,u)});blame(t,73.05,.13)})}
// search
const SQ='tiger widows of the Sundarbans';
const rr_=(x,y,w,h,r)=>{const o=[];for(const[cx,cy,a]of[[x+w-r,y+r,-1.571],[x+w-r,y+h-r,0],[x+r,y+h-r,1.571],[x+r,y+r,3.1416]])for(let i=0;i<5;i++)o.push([cx+r*Math.cos(a+i*.3927),cy+r*Math.sin(a+i*.3927)]);const q=[];for(let i=0;i<20;i++){const a=o[i],b=o[(i+1)%20];q.push(a);if(i%5==4)for(let k=1;k<8;k++)q.push([lerp(a[0],b[0],k/8),lerp(a[1],b[1],k/8)])}return q};
function sOO(t,u){const n=Math.floor(cl((t-74.75)/1.5)*SQ.length);cam(1+.02*u,540,900,()=>{layer('OO',()=>{fillBg(T.w5);alpha(.5,()=>blob(el(540,960,560,760,12),T.w4))});
 blob(rr_(180,450,720,1160,70),T.blk,8);blob(rr_(208,490,664,1080,44),T.paper,5);blob(rr_(236,524,608,96,46),CREAM,7);ribbon(warp(S(el(284,568,17,17,9),true)),6,{closed:true});ink([[297,582],[312,599]],8);
 g.save();g.textAlign='left';g.textBaseline='middle';g.fillStyle=INK;g.font='700 34px Alm';g.fillText(SQ.slice(0,n)+(Math.floor(t*3)%2?'|':''),328,574);g.restore();
 const tile=(i,x,y,bg,f)=>{const q=(t-76.0-i*.12)/.2;if(q<=0)return;const k=outBack(q,1.6);at(x+146,y+200,k,()=>{const P=new Path2D();P.rect(-146,-200,292,400);g.save();g.clip(P);g.fillStyle=bg;g.fillRect(-146,-200,292,400);f();g.restore();ribbon(warp(rr_(-146,-200,292,400,14)),8,{closed:true,id:970+i})})};
 tile(0,238,652,T.w4,()=>at(0,0,1.15,()=>mask({cr:1,pin:.85})));tile(1,550,652,T.w5,()=>at(0,10,1.1,()=>tiger({lit:1})));tile(2,238,1074,T.w2,()=>W1(0,-40,1.1,{ly:.4,br:4}));tile(3,550,1074,T.w1,()=>{at(0,40,.29,()=>boat());ripples(0,70,220,5,0,3)});
 const o=in3((t-75.95)/.35);if(o<1)at(790+o*500,lerp(1500,650,out3(u/.45))+o*500+Math.sin(t*16)*5,1.0,()=>pointArm(),1.1)});
 text('Search',540,250,110,CREAM,{b:1.5});text(SQ,540,362,72,'#e2452c',{b:1.5})}
const SH=[[0,shA],[4.39,shotB],[6.85,sC1],[7.72,sC2],[8.85,sD],[9.5,sE],[11.27,sF],[12.45,sG],[13.4,sH],[15.4,sI],[17.1,sJ],[18.85,sK],[20.75,sL],[23.2,sM],[24.6,sN],[26.95,sO],[28.75,sP],[30.6,sQ],[32.4,sR],[34.0,sS],[35.2,sT],[38.45,sU],[41.35,sV],[43.1,sW],[44.45,sX],[46.48,sY],[48.85,sZ],[50.0,sAA],[51.05,sBB],[52.62,sCC],[54.05,sD2],[54.87,sDD],[56.55,sEE],[58.45,sFF],[59.7,sGG],[61.35,sHH],[63.45,sII],[64.85,sJJ],[66.1,sKK],[67.2,sLL],[69.5,sMM],[72.8,sNN],[74.3,sOO]];
window.SHOTS=SH.map(s=>s[0]);
window.ready=async()=>{const f=new FontFace('Alm','url(fonts/Almendra-Bold.ttf)',{weight:'700'});document.fonts.add(await f.load());textures();prepGlobe()};
window.draw=t=>{t=t<KLAND?Math.min(t,4.38):t+SKIP;g=main;U=1;SID=0;BO=Math.floor(t*7.5+1e-6)%6;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.fillStyle=PAPER;g.fillRect(0,0,1080,1920);
 let i=SH.length-1;while(i&&t<SH[i][0]-1e-4)i--;g.save();SH[i][1](t,t-SH[i][0]);g.restore();
 g.globalAlpha=1;g.globalCompositeOperation='multiply';g.drawImage(grainC,0,0);g.globalCompositeOperation='source-over';g.drawImage(speckC,0,0);captions(t)};
