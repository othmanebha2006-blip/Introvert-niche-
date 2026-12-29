s=open("prof.html").read()
i=s.index("const P5=["); j=s.index("window.draw=",i)
s=s[:i]+r"""
const ball=(x,y,R,lon,w=16)=>{globe(x,y,R,lon,12,'light',0);globeHatch(x,y,R,INK);ribbon(warp(S(el(x,y,R,R,28),true)),w,{closed:true,id:5,nib:.6})};
const openEye=(x,y,a,b,lx=0,ly=0,pu=.42)=>{const e=el(x,y,a,b,14);const E=blob(e,CREAM,0,{edge:.14,ew:26});clip(E,()=>{dot(x+lx,y+ly,a*.62,a*.62,'#c22d1b');dot(x+lx,y+ly,a*pu,a*pu);dot(x+lx-a*.2,y+ly-a*.24,a*.15,a*.17,CREAM)});ribbon(warp(S(e,true)),15,{closed:true,id:40+(x|0)%50,nib:.4})};
const P5=[
()=>{ // 1 the world waking up: one eye open, one shut
 fillBg(T.red);rays(40,'#7c1a0e',4,470);const R=395;ball(CX,CY+6,R,-34,20);
 openEye(CX-140,CY-20,122,132,18,8);
 const L=[[CX+34,CY-16],[CX+90,CY+44],[CX+158,CY+60],[CX+226,CY+42],[CX+278,CY-20]];blob([[CX+34,CY-18,1],[CX+80,CY-104],[CX+158,CY-136],[CX+236,CY-104],[CX+278,CY-22,1],[CX+226,CY+42],[CX+158,CY+60],[CX+90,CY+44]],T.skin,14,{edge:.2});ink(L,24,{a:.1,b:.1});
 for(let k=0;k<5;k++){const x=CX+70+k*44,y=CY+34+Math.sin(k/4*Math.PI)*26;ink([[x,y],[x+(k-2)*9,y+44]],13,{a:.02,b:.8,nib:.1})}
 ink([[CX-270,CY-196],[CX-160,CY-238],[CX-40,CY-178]],34,{a:.2,b:.4});ink([[CX+50,CY-164],[CX+160,CY-196],[CX+262,CY-150]],34,{a:.3,b:.3});
 const mo=[[CX-44,CY+196],[CX+36,CY+168],[CX+112,CY+196],[CX+100,CY+276],[CX+36,CY+306],[CX-34,CY+276]];ribbon(warp(S(mo,true)),46,{closed:true,id:71,nib:.1,col:CREAM});blob(mo,T.blk,12,{inside:()=>blob(el(CX+36,CY+306,62,44,12),T.red,6)})},
()=>{ // 2 a map pin with an eye
 fillBg(T.paper);rays(44,'#c9b892',7,480);
 blob(el(CX,CY+392,190,34,16),T.blk,0);blob(el(CX,CY+392,120,18,14),T.w4,0);
 const p=[[CX,CY+396,1],[CX-120,CY+200],[CX-262,CY+20],[CX-292,CY-120],[CX-216,CY-306],[CX,CY-392],[CX+216,CY-306],[CX+292,CY-120],[CX+262,CY+20],[CX+120,CY+200]];
 blob(p,T.red,24,{edge:.28,ew:60,inside:()=>{fringe([[CX+300,CY-120],[CX+262,CY+20],[CX+120,CY+200],[CX+20,CY+380]],44,[-70,-6],8,5);ink([[CX-240,CY-160],[CX-180,CY-286],[CX-70,CY-346]],22,{col:'#f0b8a4',b:.6})}});
 const y=CY-100,E=[[CX-226,y,1],[CX-120,y-112],[CX,y-146],[CX+120,y-112],[CX+226,y,1],[CX+120,y+108],[CX,y+140],[CX-120,y+108]];
 const e=blob(E,CREAM,0,{edge:.16,ew:40});clip(e,()=>{const R=118;ball(CX,y,R,TG[0]-66,12);blob(el(CX,y,46,46,14),T.blk,0);dot(CX+46,y-52,19,23,CREAM)});ribbon(warp(S(E,true)),20,{closed:true,id:31,nib:.4});ink([[CX-240,y+8],[CX-124,y-118],[CX,y-152],[CX+124,y-118],[CX+240,y+8]],34,{a:.15,b:.15})},
()=>{ // 3 the world as an alarm clock
 fillBg(T.blk);rays(40,'#c22d1b',7,470);const y=CY+40,R=300;
 both_(0,s=>{limb([[CX+s*190,y+230],[CX+s*270,y+350]],30,40,CREAM);at(CX+s*212,y-300,1,()=>{blob([[-128,56,1],[-116,-22],[-60,-82],[0,-98],[60,-82],[116,-22],[128,56,1]],T.red,15,{edge:.25,ew:34,inside:()=>ink([[-84,14],[-56,-40],[-14,-66]],13,{col:'#f0b8a4',b:.6})});dot(0,-108,19,19,CREAM)},s*.6)});
 limb([[CX,y-300],[CX,y-376]],13,13,CREAM);blob([[CX-44,y-420],[CX+44,y-420],[CX+48,y-366],[CX-48,y-366]],CREAM,10);
 blob(el(CX,y,R+52,R+52,28),CREAM,16,{edge:.2,ew:36});ball(CX,y,R,-34,18);
 for(let k=0;k<12;k++){const a=k*TAU/12,b=k%3?R+16:R+10;ink([[CX+Math.cos(a)*b,y+Math.sin(a)*b],[CX+Math.cos(a)*(R+40),y+Math.sin(a)*(R+40)]],k%3?9:17,{a:.02,b:.02})}
 ribbon(warp([[CX,y],[CX-60,y-52],[CX-112,y-100],[CX-146,y-124]]),34,{nib:.1,col:'#c22d1b'});ribbon(warp([[CX,y],[CX+62,y-90],[CX+118,y-168],[CX+146,y-212]]),25,{nib:.1,col:'#c22d1b'});dot(CX,y,34,34,INK);dot(CX,y,15,15,CREAM)},
()=>{ // 4 a door that opens on another world
 fillBg(T.blk);const x0=CX-205,x1=CX+205,top=CY-385,bot=CY+300;
 blob([[x0,bot,1],[x1,bot,1],[x1+230,CY+620,1],[x0-230,CY+620,1]],T.w1,0);
 blob([[x0-34,bot,1],[x0-34,top-34,1],[x1+34,top-34,1],[x1+34,bot,1]],CREAM,0);
 const D=blob([[x0,bot,1],[x0,top,1],[x1,top,1],[x1,bot,1]],T.red,14);clip(D,()=>{const r=rng(3);for(let i=0;i<26;i++){const a=i/26*TAU;ink([[CX+Math.cos(a)*210,CY-100+Math.sin(a)*210],[CX+Math.cos(a)*620,CY-100+Math.sin(a)*620]],r(12,24),{a:.8,b:.02,col:'#7c1a0e'})}ball(CX,CY-120,178,-34,14)});
 blob([[x0-6,top-6,1],[x0-168,top+62,1],[x0-168,bot+96,1],[x0-6,bot+4,1]],T.w3,14,{edge:.25,inside:()=>{ink([[x0-132,top+110],[x0-40,top+72]],8);ink([[x0-132,CY-60],[x0-40,CY-70]],8);ink([[x0-132,top+110],[x0-132,CY-60]],8);ink([[x0-40,top+72],[x0-40,CY-70]],8)}});dot(x0-138,CY+40,15,18,CREAM);
 // you, from behind, on the doorstep
 const y=CY+96;alpha(.55,()=>blob([[CX-74,y+300,1],[CX+74,y+300,1],[CX+190,CY+620,1],[CX-190,CY+620,1]],T.w5,0));
 both_(0,s=>blob([[CX+s*8,y+130,1],[CX+s*78,y+130,1],[CX+s*72,y+318],[CX+s*14,y+318]],T.blk,8));
 const B=blob([[CX-52,y-14],[CX+52,y-14],[CX+112,y+24],[CX+124,y+150,1],[CX+84,y+160,1],[CX+80,y+190,1],[CX-80,y+190,1],[CX-84,y+160,1],[CX-124,y+150,1],[CX-112,y+24]],CREAM,0);clip(B,()=>{for(let i=0;i<6;i++)ink([[CX-140,y+14+i*32],[CX,y+20+i*32],[CX+140,y+14+i*32]],15,{a:.01,b:.01,nib:.05})});ribbon(warp(S([[CX-52,y-14],[CX+52,y-14],[CX+112,y+24],[CX+124,y+150,1],[CX+84,y+160,1],[CX+80,y+190,1],[CX-80,y+190,1],[CX-84,y+160,1],[CX-124,y+150,1],[CX-112,y+24]],true)),10,{closed:true});
 blob([[CX-24,y-40],[CX+24,y-40],[CX+28,y+4],[CX-28,y+4]],T.skin,6);both_(0,s=>blob(el(CX+s*78,y-86,17,24,9),T.skin,8));blob([[CX-80,y-80],[CX-66,y-150],[CX,y-178],[CX+66,y-150],[CX+80,y-80],[CX+54,y-34],[CX,y-24],[CX-54,y-34]],T.blk,8);ink([[CX-40,y-128],[CX-8,y-150],[CX+30,y-140]],6,{col:'#a99c82'})},
()=>{ // 5 the person who can be anyone: a globe for a head
 fillBg(T.red);rays(40,'#7c1a0e',4,470);const y=CY+300;
 blob([[CX-58,y-120,1],[CX+58,y-120,1],[CX+70,y+20],[CX-70,y+20]],T.skin,14,{inside:()=>fringe([[CX+66,y-110],[CX+70,y+10]],14,[-60,6],6,4)});
 const b=[[CX-96,y-34,1],[CX-250,y+4],[CX-390,y+70],[CX-450,y+330,1],[CX+450,y+330,1],[CX+390,y+70],[CX+250,y+4],[CX+96,y-34,1],[CX+58,y+18],[CX,y+34],[CX-58,y+18]];
 const B=blob(b,CREAM,0);clip(B,()=>{for(let i=0;i<5;i++)ink([[CX-500,y+104+i*64],[CX-220,y+76+i*64],[CX,y+94+i*64],[CX+220,y+76+i*64],[CX+500,y+104+i*64]],32,{a:.01,b:.01,nib:.05})});ribbon(warp(S(b,true)),18,{closed:true,id:61});
 const Y=CY-110,R=300;ball(CX,Y,R,-34,20);
 text('?',CX,Y+122,470,'#c22d1b',{k:1,out:46,b:0})}];
"""+s[j:]
open("prof2.html","w").write(s)
