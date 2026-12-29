s=open("ep1.html").read()
i=s.index("window.draw="); j=s.index("</script>",i)
s=s[:i]+r"""
const CX=540,CY=960;
const rays=(n,c,seed,r0=430)=>{const r=rng(seed);for(let i=0;i<n;i++){const a=(i+r(-.2,.2))/n*TAU,p=r0*r(.95,1.1);ink([[CX+Math.cos(a)*p,CY+Math.sin(a)*p],[CX+Math.cos(a)*900,CY+Math.sin(a)*900]],r(14,34),{a:.75,b:.02,nib:.05,col:c})}};
const P5=[
()=>{ // 1 globe + knife on red
 fillBg(T.red);rays(40,'#7c1a0e',4,455);const R=372,y=CY+50;enso(CX,y,R+40,60,INK,.1);globe(CX,y,R,-34,16,'light',0);globeHatch(CX,y,R,INK);ribbon(warp(S(el(CX,y,R,R,28),true)),17,{closed:true,id:5,nib:.6});
 for(let i=0;i<9;i++){const a=i*.7+.2,l=60+hs(i,8)*70;ink([[CX+20+Math.cos(a)*24,y-14+Math.sin(a)*16],[CX+20+Math.cos(a+.15)*l*.6,y-14+Math.sin(a+.15)*l*.5],[CX+20+Math.cos(a)*l,y-14+Math.sin(a)*l*.8]],9,{a:.02,b:.9,nib:.1})}at(CX+20,y-18,1.42,()=>blade(),.24);blob([[CX-30,y-16],[CX+20,y-30],[CX+70,y-14],[CX+36,y-2],[CX-10,y-2]],INK,0)},
()=>{ // 2 the face
 fillBg(T.blk);rays(46,'#c22d1b',7,455);at(CX,CY+4,3.05,()=>mask({cr:1,rim:12,pin:.72,lines:1.1,eK:1.16,str:false}),-.05)},
()=>{ // 3 the eye whose iris is the world
 fillBg(T.w1);rays(44,INK,9,500);
 const E=[[60,CY+10,1],[250,CY-190],[540,CY-285],[830,CY-190],[1020,CY+10,1],[830,CY+190],[540,CY+262],[250,CY+190]];
 const e=blob(E,CREAM,0,{edge:.2,ew:60});clip(e,()=>{const r=rng(3);for(let i=0;i<13;i++)for(const s of[-1,1]){const y=CY-120+i*20;ink([[CX+s*470,y],[CX+s*r(360,400),y+r(-20,20)],[CX+s*r(285,330),y+r(-30,30)]],r(4,9),{a:.02,b:.8,nib:.1,col:RED})}
  const R=232;blob(el(CX,CY,R+26,R+26,24),INK,0);globe(CX,CY,R,TG[0]-66,12,'light',0);globeHatch(CX,CY,R,INK);ribbon(warp(S(el(CX,CY,R,R,28),true)),10,{closed:true,id:5});
  blob(el(CX,CY,84,84,16),T.blk,0);blob(el(CX,CY,100,100,18),null,9,{col:RED});dot(CX+92,CY-104,34,42,CREAM);
  alpha(.5,()=>blob([[40,CY-20],[250,CY-200],[540,CY-300],[830,CY-200],[1040,CY-20],[830,CY-130],[540,CY-215],[250,CY-130]],T.w5))});
 ribbon(warp(S(E,true)),20,{closed:true,id:31,nib:.4});ink([[40,CY+30],[240,CY-196],[540,CY-292],[840,CY-196],[1040,CY+30]],46,{a:.15,b:.15,nib:.15});
 for(let i=0;i<11;i++){const k=i/10,a=lerp(-2.62,-.52,k),x=CX+Math.cos(a)*500,y=CY+40+Math.sin(a)*330;ink([[x,y],[x+Math.cos(a)*50,y-50],[x+Math.cos(a)*120,y-105]],26,{a:.02,b:.85,nib:.15})}},
()=>{ // 4 you, with the world behind your head
 fillBg(T.blk);const R=440;globe(CX,CY,R,-34,12,'light',0);globeHatch(CX,CY,R,INK);ribbon(warp(S(el(CX,CY,R+16,R+16,28),true)),26,{closed:true,id:5,nib:.4,col:RED});
 at(CX,CY-20,2.45,()=>you({age:1,wide:.8,brow:3,sm:-.5}))},
()=>{ // 5 seven | twenty-five
 const half=(x,f)=>{const q=new Path2D();q.rect(x,0,540,1920);g.save();g.clip(q);f();g.restore()};
 half(0,()=>{fillBg(T.paper);rays(40,'#c9b892',4,455);at(CX,CY-60,3.0,()=>you({age:1,wide:.35,brow:2,sm:.6}))});
 half(540,()=>{fillBg(T.red);rays(40,'#7c1a0e',4,455);at(CX,CY-60,3.0,()=>you({age:2,wide:.75,brow:5,sm:-.6}))});
 ink([[546,380],[532,640],[550,900],[530,1180],[544,1540]],17,{a:.01,b:.01,nib:.1})}];
window.draw=t=>{const n=Math.round(t)-1;g=main;U=1;SID=0;BO=1;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.globalCompositeOperation='source-over';g.save();P5[n]();g.restore();
 g.globalAlpha=1;g.globalCompositeOperation='multiply';g.drawImage(grainC,0,0);g.globalCompositeOperation='source-over';g.drawImage(speckC,0,0)};
"""+s[j:]
open("prof.html","w").write(s)
