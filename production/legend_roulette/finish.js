// finish.js : everything drawn in 2D on top: glow, rays, hearts, logo, captions, time chips. All numbers measured from the reference (576x1024, 24 fps)
import {W,HH,TAU,PI,sin,cl,lerp,ss,out,R,D} from './core.js';import {EP} from './episode.js';import {logo,reel} from './hook.js';import {TN} from './tone.js';
const CYAN=EP.capColor||'#54d9fb',INK='#0a0c18',Q=1.875,CAP=.86,HOOK=EP.hookEnd*24;let cv,cx,sm,sx,soft;
// [first frame, end frame, white words, coloured words, centre x]
export const CAPS=[
[0,19,"YOU JUST","WON",281.7],[19,31,"A","DAY",285.0],[31,48,"WITH A","RAPPER!",282.7],[48,64,"AND","IT’S...",288.7],
[65,80,"","IT’S...",287.3],[80,102,"","IT’S...",287.3],[110,123,"","DRAAAKE?!",284.0],[150,171,"NINE","A.M.",287.4],
[171,188,"DRAKE PULLS","UP",285.0],[188,200,"JUST AS","YOU’RE",285.3],[200,217,"HUGGING YOUR","GIRL",286.4],[217,228,"","GOODBYE.",286.4],
[230,245,"LOVE","YOU.",287.3],[248,260,"","WAIT.",285.7],[260,273,"HOW’D HE","GET",284.0],[273,283,"OVER","THERE?",284.0],
[285,305,"","DAMN.",287.6],[305,333,"WHERE MY HUG","AT?",283.3],[341,378,"I NEEDED","THAT.",287.7],[380,401,"DID HE JUST","KICK",284.0],
[401,424,"HIS LITTLE FOOT","UP?",285.0],[426,447,"","OKAY.",286.4],[447,460,"YOU","CAN",281.7],[460,477,"LET GO","NOW.",287.3],
[479,496,"I HATE","THAT",283.7],[496,513,"I SAW","THAT.",287.6],[518,539,"BACK AT","DRAKE’S",285.7],[539,554,"","MANSION,",288.0],
[554,568,"YOU’RE","HALFWAY",280.7],[568,589,"THROUGH BREAKFAST","WHEN—",282.7],[614,641,"WHAT’S HE","SNIFFING?",283.0],[644,667,"AN APPLE","PIE?",286.4],
[706,745,"HOLY","GUACAMOLE!",284.0],[766,777,"IS","THIS",285.7],[777,801,"","MOTHERFUCKER",285.4],[801,817,"","FLOATING?!",284.6],
[820,843,"TWO","P.M.",285.6],[843,862,"DRAKE TAKES","YOU",284.6],[862,877,"TO THE","STUDIO",283.6],[877,891,"TO MEET","HIS",283.7],
[891,909,"","SONGWRITER...",286.6],[932,950,"","WAIT.",285.7],[950,971,"THESE ARE","ALL",284.7],[971,1003,"HIS","SONGWRITERS?",284.7],
[1003,1034,"FOR ONE","SONG?",285.0],[1046,1063,"THE FIRST","GUY’S",283.3],[1063,1081,"FROM","JAMAICA.",287.3],[1082,1100,"WAH","GWAAN?",283.0],
[1101,1119,"WAH","GWAAN,",286.7],[1119,1140,"MI","GENERAL!",284.0],[1142,1174,"THIS ONE’S FROM","LONDON.",284.7],[1175,1204,"WHAT YOU TELLING ME,","BRO?",283.7],
[1205,1232,"SAFE, MY","BRUDDA.",286.3],[1232,1253,"YOU GOOD,","YEAH?",282.4],[1256,1277,"IS HE","COPYING",285.7],[1277,1299,"THEIR","ACCENTS?",282.7],
[1300,1325,"TRY SAYING","HOWDY.",285.0],[1328,1345,"","HOWDY.",287.3],[1346,1370,"WELL HOWDY,","PARTNER—",283.6],[1370,1402,"OH, FUCK","OFF.",286.4],
[1404,1423,"YOU SIT","IN",282.0],[1423,1446,"WHILE DRAKE","PITCHES",284.3],[1446,1462,"A LOVE","SONG.",289.0],[1465,1486,"","GUYS,",287.3],
[1486,1507,"PROMISE YOU","WON’T",284.0],[1507,1526,"MAKE IT","WEIRD.",287.7],[1529,1555,"I KINDA","SORTA",286.7],[1555,1578,"MAYBE HAVE","A",287.0],
[1578,1602,"TEENY","TINY",281.3],[1602,1621,"","CRUSH.",286.7],[1626,1640,"I KNOW","THIS",285.7],[1640,1659,"GROWN ASS","MAN",284.0],
[1659,1679,"DID NOT JUST","SAY",283.0],[1679,1696,"TEENY","TINY.",285.3],[1699,1739,"","STOP!",284.0],[1739,1753,"CAN I","GET",283.3],
[1753,1775,"A LITTLE","PRIVACY?",286.6],[1796,1826,"NAH, Y’ALL","STAY.",287.3],[1832,1844,"","HIM.",287.4],[1848,1870,"THEY WHEEL YOU","OUT",281.7],
[1870,1890,"IN THE","CHAIR!",284.6],[1892,1916,"TEN","P.M.",285.0],[1916,1939,"DRAKE PUTS","YOU",284.6],[1939,1967,"FRONT ROW AT HIS","SHOW.",286.6],
[1970,1999,"","TORONTO!",282.3],[1999,2017,"THIS NEXT","ONE’S",283.4],[2017,2041,"FOR THE GIRL IN","PINK",283.3],[2041,2063,"WHO GAVE ME A","HUG",284.3],
[2063,2091,"THIS","MORNING.",285.0],[2091,2111,"HER","BOYFRIEND’S",285.4],[2111,2141,"ACTUALLY HERE","TONIGHT.",287.7],[2141,2160,"I PUT","HIM",284.3],
[2160,2177,"FRONT","ROW.",287.3],[2184,2204,"GIMME A","HUG",285.7],[2204,2224,"GIMME A","HUG",285.7],[2224,2244,"GIMME A","HUG",285.7],
[2244,2264,"GIMME A","HUG",285.7],[2267,2295,"OH MY","GOD.",286.4],[2295,2312,"THAT’S WHY","THEY",281.3],[2312,2329,"KICKED YOU","OUT!",284.3]];
export const CHIPS=[[150,189,'9:00 AM'],[820,859,'2:00 PM'],[1892,1931,'10:00 PM']];
// Anton drawn with wide Impact-like proportions: per letter [width factor, advance, left shift] in cap heights
const GL={"!":[1.164,0.36,0.016],",":[1.085,0.24,-0.005],".":[0.834,0.234,-0.005],"?":[1.099,0.666,0.012],"A":[1.124,0.653,-0.005],"B":[1.172,0.72,0.011],"C":[1.181,0.718,0.012],"D":[1.17,0.72,0.01],"E":[1.014,0.533,0.016],"F":[1.03,0.512,0.014],"G":[1.169,0.72,0.008],"H":[1.158,0.72,0.012],"I":[1.164,0.371,0.019],"J":[0.77,0.425,-0.035],"K":[1.165,0.696,0.009],"L":[1.07,0.487,0.006],"M":[0.994,0.926,0.02],"N":[1.122,0.695,0.011],"O":[1.158,0.708,0.011],"P":[1.111,0.653,0.011],"R":[1.14,0.695,0.01],"S":[1.16,0.676,0.006],"T":[1.16,0.598,0.017],"U":[1.169,0.705,0.016],"V":[1.266,0.67,-0.018],"W":[1.296,1.054,-0.024],"X":[1.126,0.621,-0.015],"Y":[1.104,0.61,0.003],"’":[0.86,0.215,-0.03]," ":[1.0,0.229,0.0],"—":[2.0,1.25,0.0],"0":[1.1,0.67,0.01],"2":[1.1,0.67,0.01],"3":[1.1,0.67,0.01],"4":[1.1,0.67,0.01],"5":[1.1,0.67,0.01],"6":[1.1,0.67,0.01],"7":[1.1,0.67,0.01],"8":[1.1,0.67,0.01],"9":[1.1,0.67,0.01],"1":[1.08,0.5,0.01],":":[1.02,0.3,0.01],"Q":[1.158,0.708,0.011],"Z":[1.1,0.6,0.01],"-":[1.1,0.4,0.01],"&":[1.12,0.72,0.01],"$":[1.1,0.67,0.01],"%":[1.1,0.95,0.01],"'":[0.86,0.215,-0.03]};
// centre y of the capitals: hook, bottom, bottom (walk-in table shot), top
const ZONE=f=>f<HOOK?715:EP.caps?(EP.zone?.(f/24)??747.9):(f>=341&&f<417)||(f>=942&&f<1034)||(f>=1848&&f<1890)?186.8:f>=766&&f<817?793:747.9;
const POP=[.88,1.034,1.01,1],HUG=[47.2,55.9,55.13,55.47,56.54,57.97,59.84,62.57,59.85,57.99,56.51,55.47,54.64,54.04,53.62,53.33,53.09,52.86,52.78,52.62];
const at=(a,x)=>{x=cl(x,0,a.length-1);const i=Math.min(a.length-2,Math.floor(x));return lerp(a[i],a[i+1],x-i)};
const wide=s=>{let w=0;for(const c of s)w+=(GL[c]||GL.O)[1];return w};
// letters: cap height c, centre (x,y), sk = slant; f(char) paints one letter at the origin
function letters(s,c,x,y,sk,paint){let p=x-wide(s)*c/2,i=0;cx.font=`${c/CAP}px Anton`;cx.textAlign='left';cx.textBaseline='alphabetic';for(const ch of s){const g=GL[ch]||GL.O;if(ch!=' '){cx.save();cx.transform(g[0],0,-sk,1,p+g[2]*c,y);paint(ch,i,c/2);cx.restore()}p+=g[1]*c;i++}}
function caption(q,f){const t=(q[2]&&q[3]?q[2]+' ':q[2])+q[3],n0=q[2]?q[2].length+1:0,hook=f<HOOK,k=Math.floor(f)-q[0];let c=Math.min(49,444.5/wide(t))*(q[3]==EP.big?1.3:1)*at(POP,k);if(q[2]=='GIMME A')c=at(HUG,k);
 const y=(ZONE(f)-(t.includes(',')?.059*c:0))*Q,x=q[4]*Q;c*=Q;cx.lineJoin='round';cx.strokeStyle=INK;cx.fillStyle=INK;const b=c/CAP*.024;
 cx.lineWidth=b+c*.185;for(const o of[.135,.068,0])letters(t,c,x,y+o*c,.165,(ch,i,h)=>cx.strokeText(ch,0,h));
 cx.lineWidth=b;letters(t,c,x,y,.165,(ch,i,h)=>{cx.fillStyle=cx.strokeStyle=i<n0?'#fff':CYAN;cx.strokeText(ch,0,h);cx.fillText(ch,0,h)})}
function chip(s){const P=dy=>{cx.beginPath();cx.moveTo(42*Q,(143+dy)*Q);cx.lineTo(195.4*Q,(143+dy)*Q);cx.lineTo(187.9*Q,(191.5+dy)*Q);cx.lineTo(34.4*Q,(191.5+dy)*Q);cx.closePath()};cx.fillStyle=cx.strokeStyle='#021a3a';cx.lineWidth=2.4;cx.lineJoin='miter';for(const d of[1,2.5,4]){P(d);cx.fill();cx.stroke()}cx.fillStyle='#1a6edb';P(0);cx.fill();
 const c=Math.min(25.8,s.length>7?113/wide(s):99)*Q;cx.lineJoin='round';cx.fillStyle=cx.strokeStyle='#fff';cx.lineWidth=c/CAP*.034;letters(s,c,114.6*Q,166.4*Q,0,(ch,i,h)=>{cx.strokeText(ch,0,h);cx.fillText(ch,0,h)})}
// light beams from (288,579): [angle, strength, width, inner radius]
const RAYS=[[3.0,0.69,1,205],[21,1,1,200],[26.1,0.66,1,215],[30.1,0.76,1,215],[36.9,1,3.6,175],[40.8,1,5,165],[47.1,1,3,170],[53.2,1,1,150],[57.2,1,1,150],[62.6,1,1.5,165],[80.4,0.14,1,170],[84.4,0.41,1,185],[89.1,0.58,1,180],[111.4,0.47,1,160],[115.9,0.88,1,155],[134.3,1,1.2,150],[138.5,0.93,1,160],[142.8,1,1.2,180],[161.1,0.77,1,215],[165.6,0.51,1,230],[169.6,0.61,1,215],[187.7,1,1.5,195],[192.6,0.64,1,165],[196.6,0.55,1,170],[214,1,1.5,200],[219.6,0.89,1,205],[223.5,0.86,1,240],[229.3,1,1.6,150],[246.6,0.9,1,160],[250.5,0.5,1,165],[255.5,0.6,1,150],[273.6,0.39,1,170],[277.6,0.4,1,225],[282.2,0.49,1,185],[300.5,1,1,180],[304.7,1,1,180],[309,1,1.2,205],[327.4,0.76,1.2,150],[331.8,0.52,1,150],[335.9,0.67,1,225],[354.3,0.84,1.2,195],[358.9,0.56,1.4,205]];
function rays(a){cx.save();cx.translate(288*Q,579*Q);cx.scale(Q,Q);cx.globalCompositeOperation='screen';
 for(const[g,m,w,r0]of RAYS){const an=g*PI/180,c=Math.cos(an),s=sin(an),G=cx.createLinearGradient(c*r0,s*r0,c*(r0+150),s*(r0+150));const A=a*m;G.addColorStop(0,TN('rgba(255,120,100,0)'));G.addColorStop(.25,TN(`rgba(255,100,80,${.5*A})`));G.addColorStop(1,TN(`rgba(255,128,106,${A})`));cx.fillStyle=G;const h=w*.0024;cx.beginPath();cx.moveTo(c*r0,s*r0);cx.lineTo(Math.cos(an-h)*760,sin(an-h)*760);cx.lineTo(Math.cos(an+h)*760,sin(an+h)*760);cx.fill()}
 cx.globalCompositeOperation='source-over';const a0=236.85*PI/180,a1=239.35*PI/180,am=(a0+a1)/2,c=Math.cos(am),s=sin(am),G=(col,k)=>{const g=cx.createLinearGradient(c*200,s*200,c*400,s*400);[[0,0],[.2,.18],[.5,.62],[.8,.95],[1,1]].forEach(([o,v])=>g.addColorStop(o,TN(`rgba(${col},${v*k*a})`)));return g},P=(p,q,col,k)=>{cx.fillStyle=G(col,k);cx.beginPath();for(const[an,r]of[[p,195],[p,760],[q,760],[q,195]])cx.lineTo(Math.cos(an)*r,sin(an)*r);cx.fill()};
 P(a0-.012,a1+.014,'235,50,40',.28);P(a0,a1,'255,88,66',.93);P(a0,a0+.007,'255,170,150',.6);P(a1-.006,a1,'255,150,128',.45);cx.restore()}
// hearts: [first frame, size, tilt, sparkle dx, dy, fade-out frame, [frame,x,y]...]
const HEARTS=[[128.5,30,.2,-25,-42,143,[129,55,540],[131,56,508],[133,60,478],[135,64,450],[137,72,416],[139,75,385],[141,78,352],[143,79,322],[145,78,300]],
[124.5,44,.22,-26,-39,143,[125,75,614],[127,82,584],[129,88,552],[131,89,521],[133,88,490],[135,86,459],[137,82,429],[139,77,397],[141,71,367],[143,65,337],[145,59,312]],
[135,30,.1,-25,-42,199,[135,68,657],[137,65,626],[139,58,595],[141,53,564],[143,49,534],[145,49,504],[147,50,473],[149,53,442]],
[137,62,.2,-26,-40,199,[137,95,750],[139,94,718],[141,90,688],[143,84,656],[145,76,626],[147,67,597],[149,58,566]],
[130,30,-.2,23,-42,199,[130,523,670],[131,523,656],[133,523,628],[135,523,598],[137,521,567],[139,519,537],[141,516,507],[143,509,477],[145,506,446],[147,515,416],[149,524,386]],
[126.6,47,-.2,29,-40,148,[127,511,718],[128,508,706],[129,506,690],[131,501,658],[133,494,628],[135,486,598],[137,484,567],[139,484,536],[141,489,507],[143,496,476],[145,505,446],[147,515,417],[149,524,387]],
[130,63,-.17,29,-41,145,[130,488,558],[131,489,543],[133,492,515],[135,500,484],[137,507,454],[139,517,424],[141,524,392],[143,528,363],[145,531,333],[147,531,304],[149,530,275]]];
const heartP=(s)=>{cx.beginPath();cx.moveTo(0,s*.52);cx.bezierCurveTo(-s*.18,s*.3,-s*.5,s*.1,-s*.5,-s*.19);cx.bezierCurveTo(-s*.5,-s*.56,-s*.1,-s*.6,0,-s*.27);cx.bezierCurveTo(s*.1,-s*.6,s*.5,-s*.56,s*.5,-s*.19);cx.bezierCurveTo(s*.5,s*.1,s*.18,s*.3,0,s*.52);cx.closePath()};
const star=(r)=>{cx.beginPath();for(let i=0;i<8;i++){const a=i*PI/4,q=i%2?r*.095:i%4?r:r*.92;cx.lineTo(Math.cos(a)*q,sin(a)*q)}cx.closePath();cx.fill()};
function hearts(f){for(const[f0,s,tl,dx,dy,fe,...K]of HEARTS){if(f<f0)continue;let i=0;while(i<K.length-2&&f>K[i+1][0])i++;const u=(f-K[i][0])/(K[i+1][0]-K[i][0]),x=lerp(K[i][1],K[i+1][1],u),y=lerp(K[i][2],K[i+1][2],u),age=f-f0,a=cl((age-.2)/2.2)*(1-cl((f-fe)/5)),z=s*(.8+.2*cl(age/2.5));if(a<=0)continue;
 cx.save();cx.scale(Q,Q);cx.translate(x,y);cx.save();cx.rotate(tl+.05*sin(f*.22+s));cx.globalAlpha=a;cx.shadowColor='rgba(255,20,140,.95)';cx.shadowBlur=40;const g=cx.createLinearGradient(0,-z*.45,0,z*.5);g.addColorStop(0,'#ff7cc0');g.addColorStop(.22,'#fb3f9d');g.addColorStop(.42,'#ef1a86');g.addColorStop(1,'#ee1482');cx.fillStyle=g;heartP(z);cx.fill();cx.shadowBlur=20;cx.fill();cx.shadowBlur=0;
 for(const e of[-1,1]){const h=cx.createRadialGradient(e*z*.25,-z*.36,0,e*z*.25,-z*.33,z*.24);h.addColorStop(0,'rgba(255,205,232,.85)');h.addColorStop(.5,'rgba(255,150,205,.4)');h.addColorStop(1,'rgba(255,90,170,0)');cx.fillStyle=h;heartP(z);cx.fill()}cx.restore();
 cx.translate(dx,dy);cx.rotate(.3+.05*sin(f*.3+s));const p=cl((age+.6)/2)*(1-cl((f-fe)/5));cx.globalAlpha=p*.5;let g2=cx.createRadialGradient(0,0,0,0,0,14);g2.addColorStop(0,'rgba(255,255,255,.95)');g2.addColorStop(1,'rgba(255,190,240,0)');cx.fillStyle=g2;cx.fillRect(-14,-14,28,28);cx.globalAlpha=p;cx.fillStyle='#fff';star(31+4*sin(f*.9+s));cx.rotate(PI/4);cx.globalAlpha=p*.8;star(10);cx.restore()}}
// small bounce of the logo while the machine slips, frames 93..114
const LOGO=[0,-1,-2,-3,-4,-5,-6,-7,-8,-9,-9,-9,-10,-11,-13,-15,-16,-15,-12,-8,-2,0];
export function initFinish(){cv=document.createElement('canvas');cv.width=W;cv.height=HH;cx=cv.getContext('2d');sm=document.createElement('canvas');sm.width=W/6;sm.height=HH/6;sx=sm.getContext('2d')}
export function finish(t){const f=t*24+1e-4,hook=reel.visible,hf=EP.hookWarp(t)*24;
 cx.globalAlpha=1;cx.globalCompositeOperation='source-over';cx.drawImage(R.domElement,0,0);
 const gl=hook?.05:t>EP.arenaFrom?.07:t>EP.glowFrom?.1:0;if(gl){sx.filter='brightness(.9) contrast(1.6) blur(6px)';sx.drawImage(cv,0,0,sm.width,sm.height);cx.globalCompositeOperation='screen';cx.globalAlpha=gl;cx.imageSmoothingQuality='high';cx.drawImage(sm,0,0,W,HH);cx.globalAlpha=1;cx.globalCompositeOperation='source-over'}
 // soft ambient haze: the reference never goes to pure black and its skin is less saturated
 cx.globalCompositeOperation='screen';cx.fillStyle=hook?'#070808':t>EP.arenaFrom?'#000203':t>EP.glowFrom?'#040507':'#080a0d';cx.fillRect(0,0,W,HH);cx.globalCompositeOperation='source-over';
 if(D.rays>0)rays(D.rays);if(hook&&EP.hearts)hearts(f);
 if(hook&&hf<94){cx.fillStyle='#ffe03a';cx.strokeStyle='#140204';cx.lineWidth=11;cx.lineJoin='miter';for(const[y,s]of[[430,1],[1624,-1]]){cx.beginPath();cx.moveTo(W/2-33,y);cx.lineTo(W/2+33,y);cx.lineTo(W/2,y+28.5*s);cx.closePath();cx.stroke();cx.fill()}cx.globalAlpha=1}
 if(D.logo)cx.drawImage(logo,W/2-370,78+at(LOGO,hf-93)*Q,740,329);
 if(D.flash>0){cx.fillStyle=`rgba(255,243,240,${D.flash})`;cx.fillRect(0,0,W,HH)}
 if(t>=EP.black){cx.fillStyle='#000';cx.fillRect(0,0,W,HH)}
 EP.over?.(cx,t,W,HH,cv);
 const q=(EP.caps||CAPS).find(q=>f>=q[0]&&f<q[1]);if(q)caption(q,f);
 for(const[a,b,s]of EP.chips||CHIPS)if(f>=a&&f<b)chip(s);
 return cv.toDataURL('image/jpeg',.94).split(',')[1]};
