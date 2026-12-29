// =============== palettes ===============
const INK='#0a0506',AM='#ffb84d',AMH='#ffe6a8',TE='#35d6c4',TEH='#c6fff2',CR='#ff4a34',CRH='#ffc2a4',HR='#060304',SK='#241009',CL='#3a170e';
const PA={hi:AMH,mid:'#c0621f',low:'#7a3413',sk:'#3b1d12',cl:'#200c08',hr:'#060304',f0:'#4f2a1a',f1:'#351a10',lt:'#8a4e2e'},PT={hi:TEH,mid:'#1f8f88',low:'#125a5a',sk:'#33211b',cl:'#08242a',hr:'#050708',f0:'#46302a',f1:'#2b1d1a',lt:'#7a5a4c'};
// warm skin: directional gradient + soft planes, always clipped to the shape
const skin=(g,x0,x1,a,b,y0=0,y1=0)=>{const q=g.createLinearGradient(x0,y0,x1,y1);q.addColorStop(0,a);q.addColorStop(1,b);return q};
function planes(g,s,L){g.save();g.clip(s.p);for(const[x,y,rx,ry,c,a]of L){g.save();g.translate(x,y);g.scale(1,ry/rx);g.globalAlpha=a;g.fillStyle=rad(g,0,0,0,rx,0,c+'ff',.45,c+'88',1,c+'00');g.fillRect(-rx,-rx,2*rx,2*rx);g.restore()}g.restore()}
// natural almond eye: lid line, crease, big iris, no ring
function almond(g,x,y,w,h,o={}){const{lx=0,ly=0,blink=0,f=1,dk='#120706',wh='#efe1cf',iris='#5a2d14'}=o;g.save();g.translate(x,y);g.scale(f,1);const u=1-blink,I=[-w/2,h*.16],O=[w/2,-h*.1],top=[[-w*.22,lerp(h*.2,-h*.4,u)],[w*.12,lerp(h*.24,-h*.5,u)],[w*.36,lerp(h*.12,-h*.36,u)]];
 if(u>.15){const e=sh([[...I,1],...top,[...O,1],[w*.24,h*.36],[-w*.16,h*.42]]);g.fillStyle=wh;g.fill(e.p);g.save();g.clip(e.p);const ix=lx*w*.17*f,iy=ly*h*.27-h*.02,r=h*.5;g.fillStyle=iris;g.beginPath();g.arc(ix,iy,r,0,TAU);g.fill();g.fillStyle='#0c0504';g.beginPath();g.arc(ix,iy,r*.62,0,TAU);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(ix-r*.34*f,iy-r*.38,r*.2,0,TAU);g.fill();g.fillStyle='#1a090666';g.fillRect(-w,-h,2*w,h*.68);g.restore()}
 stroke(g,[I,...top,[O[0]+w*.06,O[1]-h*.04]],[2,h*.13,h*.17,h*.13,1],dk);if(u>.5)stroke(g,[[-w*.3,-h*.62],[w*.1,-h*.76],[w*.42,-h*.54]],[1,3,1],dk+'99');g.restore()}
// =============== C1 : the child, face to camera ===============
function childFront(g,x,y,s,t,o={}){const{lx=0,ly=0,blink=0,br=0,p=PA,body=true}=o,two=(k=1,a=1)=>[...rim(8*k,5*k,p.hi,a),...rim(-8*k,5*k,p.hi,a)];g.save();g.translate(x,y);g.scale(s,s);
 if(body){g.save();g.translate(0,br*3);
  const sk=sh([[-46,120],[-48,196],[-78,236],[-150,262],[-196,306],[-216,400],[-226,560],[-236,1100,1],[236,1100,1],[226,560],[216,400],[196,306],[150,262],[78,236],[48,196],[46,120]]);
  const tee=sh([[-92,236,1],[-150,258],[-200,304],[-226,400],[-238,500,1],[-196,520],[-160,512,1],[-164,640],[-170,1100,1],[170,1100,1],[164,640],[160,512,1],[196,520],[238,500,1],[226,400],[200,304],[150,258],[92,236,1],[64,286],[0,312],[-64,286]]);
  sil(g,sk,p.sk);sil(g,tee,p.cl);sil(g,join(sk,tee),null,two());
  stroke(g,[[-92,238],[-64,288],[0,314],[64,288],[92,238]],[5,7,7,7,5],p.mid);for(const d of[-1,1]){stroke(g,[[d*160,512],[d*154,450],[d*166,390]],[7,5,1],p.hr);stroke(g,[[d*234,496],[d*196,514],[d*162,506]],[3,5,3],p.mid);stroke(g,[[d*96,330],[d*84,420],[d*104,560]],[1,5,1],p.low)}
  planes(g,sk,[[0,176,70,46,p.hr,.75]]);g.restore()}
 const ear=[[128,-16],[156,-40],[182,-26],[180,18],[160,56],[132,64]];const head=sh(mir([[0,176],[50,166],[100,120],[132,46],[138,-50],[114,-140],[60,-186],[0,-196]]),ear,flip(ear));
 const hair=sh([[-138,16,1],[-154,-60],[-150,-128],[-126,-180],[-90,-208],[-72,-234,1],[-46,-220],[-6,-230],[30,-256,1],[44,-230],[84,-222],[120,-230,1],[118,-200],[144,-158],[168,-142,1],[156,-104],[152,-50],[138,16,1],[130,-46],[108,-88,1],[74,-60],[28,-38,1],[22,-72],[-18,-46],[-60,-30,1],[-58,-68],[-92,-48],[-116,-24,1],[-124,-46]]);
 sil(g,head,skin(g,0,0,p.f0,p.f1,-60,180));planes(g,head,[[-74,78,58,50,p.lt,.55],[84,78,48,46,p.lt,.6],[11,52,17,46,p.lt,.6],[10,80,20,13,p.lt,.7],[10,150,34,18,p.lt,.35],[0,-30,120,46,p.f1,.6],[-48,24,44,28,p.f1,.6],[62,24,40,28,p.f1,.6]]);for(const d of[-1,1])stroke(g,[[d*160,-22],[d*167,6],[d*152,34]],[1,6,1],p.mid);
 g.fillStyle='#00000055';g.save();g.translate(3,12);g.clip(head.p);g.fill(hair.p);g.restore();sil(g,hair,p.hr);sil(g,join(head,hair),null,two());
 for(const q of[[[-66,-214],[-78,-150],[-66,-84]],[[-20,-222],[-14,-150],[-28,-80]],[[36,-236],[44,-160],[20,-84]],[[90,-212],[104,-160],[88,-104]],[[-112,-180],[-128,-120],[-122,-66]]])stroke(g,q,[1,6,1],p.low);
 // features turned a touch to the right; far (right) side slightly narrower
 const T=9,dk=p.hr;for(const d of[-1,1])almond(g,T+d*(d>0?53:58),24,d>0?60:66,38,{lx,ly,blink,f:d,dk});
 stroke(g,[[T-94,-10],[T-68,-23],[T-30,-15]],[2,9,5],dk);stroke(g,[[T+88,-10],[T+62,-23],[T+28,-15]],[2,9,5],dk);
 g.fillStyle=dk+'aa';g.fill(sh([[T-17,85],[T-6,83],[T+2,88],[T+12,83],[T+20,85],[T+13,92],[T+2,94],[T-10,92]]).p);
 stroke(g,[[T-30,117],[T-12,120],[T+1,123],[T+14,120],[T+30,117]],[1,5,4,5,1],dk);stroke(g,[[T-14,140],[T+1,143],[T+15,140]],[1,5,1],dk+'66');g.restore()}
function shotC1(t){const k=t-4,z=1.02+k*.07;put(X,'spC');cam(X,z,.45,g=>{fog(g,960,330,'#ffd28a',.5,t*26);put(g,'c_far');fog(g,1050,300,'#ffb45a',.65,-t*34+300)});cam(X,z,.7,g=>{put(g,'c_hut');fog(g,1230,360,'#ff9a3c',.42,t*40+100,1.9)});
 flies(X,t,3,12,'#ffd27a',[60,500,1020,1300]);
 cam(X,z,1.25,g=>childFront(g,540,880,1.12,t,{lx:0,ly:lerp(.1,-.05,io(ph(t,4.1,4.3))),blink:Math.max(bell(t,4.42,.08)),br:Math.sin(t*3)}),540,900);
 cam(X,z,1.8,g=>frame(g,t));finish(t,.5,.55)}
function frame(g,t,n='c_lv'){for(const[d,x,y]of[[1,0,0],[-1,W,0]]){g.save();g.translate(x,y);g.scale(d,1);g.rotate(Math.sin(t*1.3+d)*.012);put(g,n,-60,-60);g.restore()}}
// =============== C2 : mother and child ===============
function mum(g,x,y,s,t,o={}){const{open=0,lx=0,ly=0,blink=0,tilt=0,arm=0}=o;g.save();g.translate(x,y);g.scale(s,s);const R=rim(9,5,AMH,1),R2=rim(8,6,AM,.8);
 // body wrapped in sari
 const body=sh([[-34,100],[-30,190],[-62,238],[-128,276],[-172,350],[-184,470],[-170,620],[-196,800],[-214,1300,1],[330,1300,1],[322,800],[300,560],[276,400],[226,300],[140,244],[86,196],[72,90]]);
 // far arm + open hand
 g.save();g.translate(-128,360);g.rotate(lerp(.55,0,arm)+Math.sin(t*6)*.02*arm);
 const fa=sh([[30,-50],[-20,10],[-60,96],[-88,150],[-60,188],[-20,170],[34,90],[80,30]]);
 g.save();g.translate(-74,160);g.rotate(lerp(-1.35,.84,arm)+Math.sin(t*9)*.035*arm);
 const fore=sh([[10,-34],[-60,-52],[-128,-84],[-150,-98],[-166,-128],[-170,-152],[-158,-158],[-146,-134],[-138,-122],[-160,-120],[-206,-134],[-246,-138],[-262,-130],[-256,-118],[-224,-112],[-262,-108],[-276,-98],[-266,-88],[-226,-90],[-258,-80],[-264,-70],[-252,-62],[-214,-70],[-178,-66],[-150,-54],[-100,-12],[-40,28],[10,36]]);
 sil(g,fore,PA.sk,rim(3,8,AMH,1));for(let i=0;i<3;i++)stroke(g,[[-122+i*14,-86+i*6],[-126+i*14,-62+i*7],[-114+i*14,-28+i*9]],[4,6,4],i==1?AM:'#c96a24');g.restore();sil(g,fa,PA.sk,R2);g.restore();
 sil(g,body,grad(g,200,1100,0,'#1b0b08',1,'#2a100a'),R);
 // sari: pallu over the shoulder, border and folds
 const pal=sh([[-20,196],[60,214],[150,262],[222,330],[262,470],[280,700],[290,1300,1],[120,1300,1],[96,820],[40,560],[-60,400],[-150,322],[-128,276],[-62,238]]);sil(g,pal,grad(g,200,1100,0,'#2c0f0a',1,'#35120b'),rim(5,-6,'#d9742a',.55));
 stroke(g,[[-150,330],[-62,408],[36,566],[90,820],[112,1300]],[5,8,9,9,9],'#e28a35');stroke(g,[[-140,352],[-66,424],[20,570],[72,820],[92,1300]],[2,3,3,3,3],'#a8541f');
 for(const q of[[[-30,240],[60,330],[132,520],[168,800]],[[40,240],[140,350],[196,540],[226,820]],[[-90,290],[10,390],[84,560],[128,800]]])stroke(g,q,[1,6,4,1],'#6b2f16');
 // head
 g.save();g.translate(10,96);g.rotate(tilt);g.translate(-10,-96);const j=open;
 const bun=sh([[92,-60],[128,-78],[178,-64],[206,-14],[196,44],[152,72],[104,56],[78,10]]);sil(g,bun,'#070304',rim(6,7,AM,.9));for(const q of[[[104,-40],[150,-30],[176,10],[164,48]],[[98,-8],[136,2],[146,40]]])stroke(g,q,[1,5,1],'#8a431b');
 const head=sh([[10,-168],[-56,-152],[-104,-108],[-121,-66],[-119,-40],[-117,-26],[-133,2],[-156,30],[-150,42],[-128,48],[-127,56],[-141,68],[-138,77],[-104,82+j*3,1],[-134+j*7,88+j*16],[-137+j*8,97+j*18],[-122+j*7,108+j*17],[-128+j*8,128+j*18],[-116+j*8,148+j*17],[-84+j*6,156+j*13],[-42,146+j*4],[-32,190],[-20,260],[80,260],[80,110],[104,40],[118,-30],[96,-112],[56,-154]]);
 sil(g,head,skin(g,-140,90,'#60331f','#341910'));planes(g,head,[[-72,48,46,44,'#8a4e2e',.6],[-124,14,20,30,'#8a4e2e',.5],[-78,-22,50,30,'#2c140c',.55],[10,190,90,46,'#1c0b07',.75]]);
 const hair=sh([[16,-176],[-52,-162],[-100,-120],[-116,-84,1],[-72,-86],[-34,-56],[-14,-6],[-4,40],[22,64],[58,70],[96,52],[118,0],[124,-60],[98,-126],[60,-164]]);sil(g,hair,HR);sil(g,join(head,hair),null,R);
 for(const q of[[[-84,-118],[-20,-104],[40,-50],[88,20]],[[-50,-148],[30,-126],[82,-66],[108,-10]],[[-60,-92],[-6,-56],[24,10],[60,50]]])stroke(g,q,[1,5,1],'#7a3a18');
 // ear, jhumka, bindi, nose pin
 stroke(g,[[2,18],[22,6],[34,26],[22,54],[8,62]],[2,6,6,3],'#a8541f');const sw=Math.sin(t*4)*3;g.fillStyle=AM;g.beginPath();g.arc(12,74,7,0,TAU);g.fill();g.fill(sh([[12+sw*.4,82,1],[30+sw,108],[32+sw,114,1],[-6+sw,114,1],[-4+sw,108]]).p);
 g.fillStyle='#ff3a24';g.beginPath();g.ellipse(-108,-64,10,12,.1,0,TAU);g.fill();g.fillStyle=AMH;g.beginPath();g.arc(-126,36,4.5,0,TAU);g.fill();
 eye(g,-79,-18,58,38,{lx,ly,blink,f:-1,pr:.38,ang:-.08});stroke(g,[[-108,-50],[-84,-57],[-46,-44]],[2,5,1],'#050203');stroke(g,[[-106,-30],[-84,-40],[-58,-32],[-34,-38]],[3,8,7,1],'#050203');g.restore();
 stroke(g,[[-30,196],[10,222],[64,204]],[3,6,3],AM);g.restore()}
function kid(g,x,y,s,t,o={}){const{lx=0,ly=0,blink=0,tilt=0}=o;const L=rim(-8,5,AMH,1);g.save();g.translate(x,y);g.scale(s,s);
 const body=sh([[40,110],[36,170],[72,206],[128,250],[150,350],[148,520],[164,1400,1],[-210,1400,1],[-196,520],[-190,340],[-164,250],[-92,204],[-56,170],[-58,90]]);sil(g,body,PA.cl,L);
 const arm=sh([[-96,232],[-40,240],[-8,310],[4,440],[2,600],[10,1400,1],[-160,1400,1],[-160,560],[-158,360],[-140,262]]);sil(g,arm,'#2c120b',rim(-6,2,'#d9742a',.45));stroke(g,[[-156,470],[-80,486],[2,462]],[4,6,4],PA.mid);
 stroke(g,[[-60,196],[-10,226],[44,204]],[3,7,3],'#e28a35');stroke(g,[[60,240],[56,330],[70,440]],[1,5,1],'#6b2f16');
 g.save();g.translate(-10,110);g.rotate(tilt);g.translate(10,-110);
 const head=sh([[-6,-160],[62,-146],[110,-98],[124,-42],[118,-14],[122,6],[146,30],[142,42],[122,48],[121,56],[133,66],[130,74],[118,78,1],[128,84],[127,95],[113,104],[115,122],[98,142],[58,148],[34,142],[34,220],[-60,220],[-66,110],[-100,60],[-116,-20],[-92,-112],[-54,-146]]);sil(g,head,skin(g,130,-90,'#60331f','#341910'));planes(g,head,[[74,52,44,40,'#8a4e2e',.6],[126,26,18,24,'#8a4e2e',.5],[78,-8,48,30,'#2c140c',.5],[-10,180,80,44,'#1c0b07',.75]]);
 const hair=sh([[-66,100,1],[-100,66],[-128,6],[-134,-60],[-120,-116],[-108,-142,1],[-78,-150],[-40,-176],[-14,-202,1],[4,-180],[44,-182],[78,-196,1],[88,-164],[118,-132],[142,-112,1],[132,-78],[112,-60,1],[92,-84],[56,-48,1],[40,-72],[4,-46],[-10,-14,1],[-30,-22],[-36,24,1],[-56,46]]);sil(g,hair,HR);sil(g,join(head,hair),null,L);
 for(const q of[[[-10,-150],[40,-134],[80,-96]],[[-50,-134],[-20,-100],[-6,-60]],[[-96,-70],[-84,-10],[-62,40]]])stroke(g,q,[1,5,1],'#7a3a18');
 const ear=sh([[-34,-2],[-14,-20],[10,-6],[8,28],[-10,56],[-28,46]]);sil(g,ear,'#4a2516',rim(-4,4,'#d9742a',.8));stroke(g,[[-16,0],[-4,12],[-14,36]],[1,4,1],'#a8541f');
 eye(g,80,-8,62,52,{lx,ly,blink,pr:.36,ang:.03});stroke(g,[[46,-48],[84,-58],[114,-46]],[2,8,3],'#050203');g.restore();g.restore()}
function shotC2(t){const k=t-4.9,z=1+k*.06;put(X,'spC');cam(X,z,.45,g=>{fog(g,960,330,'#ffd28a',.5,t*26);put(g,'c_far');fog(g,1050,300,'#ffb45a',.65,-t*34+300)});cam(X,z,.7,g=>{put(g,'c_hut');fog(g,1230,360,'#ff9a3c',.42,t*40+100,1.9)});
 flies(X,t,3,12,'#ffd27a',[60,500,1020,1300]);
 const talk=t<5.44?Math.abs(Math.sin((t-5)*13)):t<5.95?.25+.75*Math.abs(Math.sin((t-5.42)*15)):.2;
 cam(X,z,1.2,g=>{mum(g,775,625,1.12,t,{open:cl(talk)*io(ph(t,4.98,5.06)),lx:1,ly:.75,blink:bell(t,5.72,.08),tilt:-.07-.05*io(ph(t,5,5.4)),arm:back(ph(t,5.02,5.4),1.3)});
  kid(g,212,975,.94,t,{lx:lerp(.1,1,io(ph(t,5.02,5.16))),ly:lerp(0,-.8,io(ph(t,5.02,5.16))),blink:bell(t,5.08,.07),tilt:lerp(.02,-.2,io(ph(t,5.02,5.3)))})},540,860);
 cam(X,z,1.8,g=>frame(g,t));finish(t,.5,.55)}
// =============== D : the face ===============
// upper arm S -> elbow E -> wrist W ; tapered, soft bend
function limb(S,E,W,w){const L=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k)],q=(k)=>{const a=L(S,E,k),b=L(E,W,k);return L(a,b,k)};
 const p=[S,L(S,E,.45),L(S,E,.8)],m=[(L(S,E,.9)[0]+L(E,W,.1)[0])/2*.55+E[0]*.45,(L(S,E,.9)[1]+L(E,W,.1)[1])/2*.55+E[1]*.45];return new Sh().add(brushPts([...p,m,L(E,W,.2),L(E,W,.42),L(E,W,.72),W],w))}
function arms(g,mx,my,s,c,ch){// child's raised arms, elbows out, palms behind the mask
 for(const d of[-1,1]){const Wx=mx+d*246*s,Wy=my+205*s,E=[Wx+d*62,Wy+400],S=[540+d*108,Math.max(1860,E[1]+240)];
  const a=limb(S,E,[Wx,Wy],[150,138,122,118,122,116,88,74]),pl=sh([[Wx-d*40,Wy+20],[Wx-d*58,Wy-60],[Wx-d*56,Wy-150],[Wx-d*20,Wy-205],[Wx+d*24,Wy-190],[Wx+d*40,Wy-110],[Wx+d*42,Wy-30],[Wx+d*36,Wy+20]]),u=join(a,pl);
  sil(g,u,skin(g,0,0,'#43291f','#1d1716',Wy-100,Wy+640),[...rim(6,5,ch,1),...rim(-6,5,ch,.9)]);stroke(g,[[Wx-d*39,Wy+34],[Wx,Wy+47],[Wx+d*41,Wy+32]],[4,8,4],'#e0463a')}}
function fingers(g,mx,my,s,c,ch,rot=0){for(const d of[-1,1]){g.save();g.translate(mx,my);g.rotate(rot);g.scale(d*s,s);
 for(const[y,l,w,a]of[[166,56,32,-.26],[126,78,37,-.12],[84,86,38,.02],[42,72,35,.18]]){g.save();g.translate(246,y);g.rotate(a);const f=sh([[24,-w*.55],[-l*.4,-w*.5],[-l*.85,-w*.42],[-l,0],[-l*.85,w*.42],[-l*.4,w*.5],[24,w*.55]]);sil(g,f,'#3a241c',rim(3*d,5,ch,1));stroke(g,[[-l*.95,-w*.2],[-l*.8,-w*.3],[-l*.66,-w*.2]],[1,4,1],c);g.restore()}g.restore()}}
function strings(g,x,y,s,t,c,amp=1){for(const d of[-1,1]){const p=[];for(let i=0;i<9;i++){const u=i/8;p.push([x+d*s*(181+u*95+Math.sin(u*5+t*7+d)*16*u*amp),y+s*(-104+u*300-Math.sin(u*Math.PI)*50)])}stroke(g,p,[7,6,5],c)}}
function shotD(t){const k=t-5.95,z=1+k*.07,up=back(ph(t,5.98,6.36),1.2),pop=t>6.36?Math.exp(-(t-6.36)*9)*Math.sin((t-6.36)*26)*.09+.05*io(ph(t,6.36,6.45)):0;put(X,'spD');cam(X,z,.5,g=>{fog(g,820,420,'#8ff5e2',.3,t*36);put(g,'d_far');fog(g,1150,360,'#35d6c4',.5,-t*40+200)});
 const y=lerp(1560,745,up),s=1.2*(1+pop),rot=.05*Math.sin(t*5)*(1-ph(t,6.2,6.4))+lerp(.1,0,ph(t,5.95,6.3));
 cam(X,z,1,g=>{const g2=io(ph(t,6.28,6.42));glow(g,540,y,700,'#bffff0',.35*g2);if(g2>0){g.save();g.globalCompositeOperation='lighter';g.translate(540,y);g.rotate(k*.25);for(let i=0;i<14;i++){g.rotate(TAU/14);g.fillStyle=rad(g,0,0,260,820,0,'#7ff5e0'+'1c',1,'#7ff5e000');g.beginPath();g.moveTo(-30,-200);g.lineTo(-74,-840*g2);g.lineTo(74,-840*g2);g.lineTo(30,-200);g.fill()}g.restore()}
  arms(g,540,y,1.2,TE,TEH);childFront(g,540,1510,1.1,t,{p:PT,lx:0,ly:-1,blink:bell(t,6.66,.06)});
  // child's head from the front, looking up at it
  
  mask(g,540,y,s,{rot,lx:0,ly:0,th:20,lit:g2});strings(g,540,y,s,t,'#f1d9a8');fingers(g,540,y,1.2,TE,TEH,rot);
  const q=ph(t,6.36,6.6);if(q>0&&q<1){for(const d of[-1,1])star(g,540+d*106-16,y-68,46*Math.sin(q*Math.PI),q*1.2)}},540,860);
 flies(X,t,17,14,'#7ff5e0',[60,400,1020,1500]);finish(t,.42,.5)}
function star(g,x,y,r,a){if(r<1)return;g.save();g.translate(x,y);g.rotate(a);g.globalCompositeOperation='lighter';g.fillStyle='#fff';for(let i=0;i<2;i++){g.rotate(Math.PI/2);g.beginPath();g.moveTo(-r,0);g.quadraticCurveTo(0,0,0,-r*.09);g.quadraticCurveTo(0,0,r,0);g.quadraticCurveTo(0,0,0,r*.09);g.quadraticCurveTo(0,0,-r,0);g.fill()}g.restore();glow(g,x,y,r*.9,'#ffffff',.5)}
// =============== E : the back of dad's head ===============
// head from behind, turned a little: hair whorl, ear from the back, cheek + nose just visible
function dadHead(g,RR,mid,low){
 const hd=sh([[0,-232],[70,-226],[124,-190],[158,-140],[174,-100],[180,-78],[166,-54],[172,-34],[212,10],[208,22],[184,28],[186,44],[196,56],[186,70],[184,96],[160,142],[118,172],[92,214],[-92,214],[-112,150],[-146,70],[-164,-10],[-160,-90],[-136,-160],[-76,-216]]);
 const hair=sh([[-8,-250],[54,-248],[84,-232],[122,-206],[150,-164],[160,-122,1],[136,-114],[120,-84],[124,-40,1],[106,-34],[98,-4],[102,40],[102,50,1],[88,66],[78,86],[56,99],[26,105],[-6,106],[-38,105],[-70,98],[-94,82],[-106,58],[-130,30],[-150,10],[-168,-6],[-168,-84],[-148,-150],[-108,-206],[-58,-236],[-34,-256,1]]);
 sil(g,hd,skin(g,-160,190,'#4c2617','#683a23'));planes(g,hd,[[178,34,40,50,'#8a4e2e',.5]]);sil(g,hair,HR);g.save();g.clip(hair.p);const w=[-34,-150];for(let i=0;i<19;i++){const a=.35+i/19*TAU,L=[190,240][i%2]*(1+.45*Math.max(0,Math.sin(a))),q=[];for(let j=0;j<5;j++){const u=.08+j/4*.82,b=a+u*.7;q.push([w[0]+Math.cos(b)*L*u*.86,w[1]+Math.sin(b)*L*u*(Math.sin(b)<0?.42:1.1)])}stroke(g,q,[1,i%3?5:7,1],i%3?low:mid)}g.restore();sil(g,join(hd,hair),null,RR());
 g.save();g.clip(hd.p);stroke(g,[[130,-76],[154,-92],[186,-84]],[1,10,6],HR);stroke(g,[[160,-46],[172,-42],[182,-46]],[2,5,3],HR);stroke(g,[[150,44],[176,40],[200,56]],[2,14,8],HR);g.restore();stroke(g,[[152,74],[148,104],[122,138]],[1,6,1],low);
 const ear=sh([[96,-22],[116,-52],[144,-44],[152,-8],[138,32],[124,64],[104,66],[98,30]]);sil(g,ear,'#5a2e1b',RR(.8));stroke(g,[[112,-28],[130,-26],[134,2],[118,34]],[2,7,7,2],mid);stroke(g,[[110,0],[118,14],[112,40]],[1,6,1],HR);
}
function dadBack(g,x,y,s,t,o={}){const{c=AM,ch=AMH,mid='#a8541f',low='#6b2f16',nod=0,br=0}=o;const RR=(k=1,a=1)=>[...rim(9*k,5*k,ch,a),...rim(-9*k,5*k,ch,a)];g.save();g.translate(x,y);g.scale(s,s);
 const torso=sh(mir([[0,250],[60,262],[118,296],[214,336],[330,374],[414,446],[446,570],[462,1300,1],[0,1300,1]]));g.save();g.translate(0,br*4);sil(g,torso,grad(g,260,1000,0,PA.sk,1,'#1a0a08'));
 const vest=sh([[-196,322],[-126,300],[-110,420],[0,470],[110,420],[126,300],[196,322],[214,440],[262,560],[330,640],[340,1300,1],[-340,1300,1],[-330,640],[-262,560],[-214,440]]);sil(g,vest,PA.cl);sil(g,torso,null,RR());for(const d of[-1,1])stroke(g,[[d*198,326],[d*216,440],[d*264,560],[d*332,640],[d*340,900]],[4,7,7,7,5],mid);
 stroke(g,[[0,470],[-5,640],[0,900]],[1,8,2],low);for(const d of[-1,1])stroke(g,[[d*210,520],[d*180,620],[d*150,760]],[1,7,1],low);
 for(const d of[-1,1])stroke(g,[[d*330,470],[d*300,520],[d*312,580]],[1,6,1],low);g.restore();
 g.save();g.translate(0,240);g.rotate(nod);g.translate(0,-240);
 const neck=sh(mir([[0,60],[92,80],[92,190],[100,260],[136,330],[0,350]]));sil(g,neck,skin(g,0,0,'#55301d','#3a1c11',120,310),RR());planes(g,neck,[[-62,215,34,70,'#7a4426',.45],[60,215,34,70,'#7a4426',.45]]);
 stroke(g,[[-34,206],[-30,250],[-40,304]],[1,9,2],low);stroke(g,[[26,206],[24,250],[32,304]],[1,9,2],low);stroke(g,[[-4,214],[-4,280]],[1,7],HR);
 const ear0=sh([[-150,-6],[-170,-34],[-190,-26],[-188,16],[-170,50],[-150,50]]);sil(g,ear0,'#4c2617',RR());
 dadHead(g,RR,mid,low);g.restore();
 // gamcha rolled round the neck, one end down the back
 g.save();g.translate(0,br*4);
 const tail=sh([[96,330],[196,352],[214,480],[206,640],[220,784,1],[92,796,1],[98,640],[84,480]]);sil(g,tail,'#5c1a10',rim(5,3,ch,.55).concat(rim(-6,3,ch,.9)));
 const ck=(cx)=>{};for(const i of[0,1,2])stroke(g,[[116+i*32,350],[118+i*32,500],[116+i*32,640],[118+i*34,786]],[2,4,4,3],mid);for(const i of[0,1,2,3,4])stroke(g,[[92,440+i*66],[150,450+i*66],[208,438+i*66]],[2,4,2],i%2?c:mid);for(let i=0;i<9;i++)stroke(g,[[98+i*14.5,788],[96+i*14.5+Math.sin(i*2)*3,826]],[4,1],ch);
 const roll=sh([[-168,306],[-150,262],[-96,264],[0,292],[96,264],[150,262],[168,306],[226,346],[242,396],[190,412],[96,404],[0,410],[-96,404],[-190,412],[-242,396],[-226,346]]);sil(g,roll,'#5c1a10',rim(4,9,ch,1).concat(rim(-6,5,ch,.8)));
 for(const q of[[[-196,350],[-90,326],[0,336],[90,322],[180,336]],[[-216,384],[-110,360],[0,372],[110,360],[214,376]]])stroke(g,q,[1,7,8,7,1],mid);for(let i=-5;i<=5;i++)stroke(g,[[i*36-4,296+Math.abs(i)*2-(i?0:-2)],[i*40+4,350],[i*42,402]],[1,4,1],i%2?low:mid);
 g.restore();g.restore()}
function fist(g,x,y,rot,d,s,c,ch,ax,ay){// small hand pinching a string, forearm runs to (ax,ay)
 const ex=540+d*Math.min(486,Math.abs(x-540)+262),E=[ex,y+455],a=limb([540+d*500,Math.max(2020,y+960)],E,[x+d*4*s,y+22*s],[186,172,150,142,140,126,76*s,70*s]);
 sil(g,a,skin(g,0,0,'#4a2516','#24100a',y,y+900),rim(-6*d,5,ch,.9).concat(rim(6*d,5,ch,.6)));{const u=.2,bx=lerp(x,E[0],u),by=lerp(y,E[1],u),q=Math.hypot(E[0]-x,E[1]-y),nx=-(E[1]-y)/q*46,ny=(E[0]-x)/q*46;stroke(g,[[bx-nx,by-ny],[bx+6*d,by+12],[bx+nx,by+ny]],[4,8,4],c)}
 g.save();g.translate(x,y);g.scale(-d*s,s);g.rotate(rot);// local: string goes +x (towards the head)
 const pal=sh([[-34,-34],[0,-48],[32,-42],[48,-26],[44,-8],[50,6],[42,22],[34,38],[8,46],[-26,36],[-44,4]]);sil(g,pal,'#4a2516',rim(5*-d*-1,6,ch,1));for(const v of[-20,0,20])stroke(g,[[46,v],[26,v+2],[8,v+3]],[1,5,1],c);
 const th=sh([[-22,-30],[4,-58],[40,-66],[66,-56],[66,-42],[42,-40],[18,-24],[-4,-6]]);sil(g,th,'#55301d',rim(3,6,ch,1));g.restore()}
function shotE(t){const k=t-6.76,z=1+k*.05,HIT=7.36,PL=7.64,hit=t-HIT,th=hit>0?Math.exp(-hit*9)*Math.sin(hit*38):0,jerk=t>PL?Math.exp(-(t-PL)*11)*Math.sin((t-PL)*46):0;put(X,'spE');
 cam(X,z,.5,g=>{fog(g,900,360,'#ffd28a',.45,t*30);put(g,'e_far');fog(g,1080,320,'#ff9a3c',.55,-t*36+500)});flies(X,t,23,12,'#ffd27a',[60,380,1020,1300]);
 cam(X,z,1.15,g=>{const cx=530+th*5,cy=730,HX=cx-36;dadBack(g,cx,cy,1.22,t,{nod:-th*.02+jerk*.014+Math.sin(t*2)*.006,br:Math.sin(t*2.6)});
  const m=1-(1-ph(t,7.06,HIT))**2.2,mx=lerp(660,HX,m),my=lerp(2250,cy-26,m),ms=lerp(1.15,.56,m)*(1+th*.05),rot=lerp(.34,-.07,m),edge=lerp(46,24,m);
  if(t<7.05)return;
  const pull=back(ph(t,7.42,PL),1.5),hx=d=>cx+d*lerp(170,338,pull),hy=d=>cy+lerp(70,-104,pull)+(d>0?0:22);
  if(hit<.05)strings(g,mx,my,ms,t,'#f1d9a8');
  mask(g,mx,my,ms,{rot,sh:1,ly:.1,th:edge});
  if(hit<.06){for(const d of[-1,1]){const px=mx+d*196*ms*Math.cos(rot)+(d>0?edge*ms:0),py=my+d*Math.sin(rot)*196*ms+64*ms;grip(g,px,py,d,ms*.95,AM,AMH,540+d*430,Math.max(1960,py+620),ph(hit,0,.06))}}
  else{const sl=1-cl(pull);for(const d of[-1,1]){const c=Math.cos(rot),s=Math.sin(rot),lx=d*181*ms,ly=-104*ms,x0=mx+lx*c-ly*s,y0=my+lx*s+ly*c,x1=hx(d),y1=hy(d),p=[];for(let i=0;i<9;i++){const u=i/8;p.push([lerp(x0,x1,u),lerp(y0,y1,u)+Math.sin(u*Math.PI)*(sl*110+jerk*9)])}stroke(g,p.map(q=>[q[0]+2,q[1]+6]),[9,9],'#00000099');stroke(g,p,[8,8],'#f9e4b8');
    fist(g,x1,y1,0,d,1.12,AM,AMH,540+d*lerp(430,520,pull),1960)}
   const q=ph(t,PL-.02,PL+.2);if(q>0&&q<1)for(const d of[-1,1])for(let i=0;i<3;i++){const a=-.6+i*.6,r0=70+q*40,r1=r0+46*(1-q),x=hx(d),y=hy(d)-20;stroke(g,[[x+d*Math.cos(a)*r0,y+Math.sin(a)*r0-20],[x+d*Math.cos(a)*r1,y+Math.sin(a)*r1-20]],[1,6],AMH)}}
 },540,800);finish(t,.48,.5)}
function grip(g,x,y,d,s,c,ch,ax,ay,off=0){// hand seen from behind, thumb resting on the front of the mask
 x+=d*off*30;const ex=540+d*Math.min(486,Math.abs(x-540)+262),E=[ex,y+455],a=limb([540+d*500,Math.max(2020,y+960)],E,[x+d*4*s,y+22*s],[186,172,150,142,140,126,84*s,78*s]);
 sil(g,a,skin(g,0,0,'#4a2516','#24100a',y,y+900),rim(-6*d,5,ch,.9).concat(rim(6*d,5,ch,.6)));{const u=.2,bx=lerp(x,E[0],u),by=lerp(y,E[1],u),q=Math.hypot(E[0]-x,E[1]-y),nx=-(E[1]-y)/q*46,ny=(E[0]-x)/q*46;stroke(g,[[bx-nx,by-ny],[bx+6*d,by+12],[bx+nx,by+ny]],[4,8,4],c)}
 g.save();g.translate(x,y);g.scale(d*s,s);const p=sh([[-14,52],[-34,10],[-30,-40],[-8,-92],[14,-104],[36,-96],[52,-60],[58,0],[46,56],[16,76]]);sil(g,p,'#4a2516',rim(-5*d,6,ch,1));for(const v of[0,1,2])stroke(g,[[6+v*15,-96+v*8],[2+v*15,-60+v*8],[0+v*14,-28+v*6]],[1,5,1],c);
 const th=sh([[6,40],[-22,24],[-58,-10],[-88,-20],[-98,-36],[-86,-50],[-54,-46],[-18,-26],[14,-8]]);sil(g,th,'#55301d',rim(3*d,6,ch,1));g.restore()}
// =============== F : the tiger ===============
function tiger(g,x,y,s,t,on,o={}){const{look=0}=o;g.save();g.translate(x,y);g.scale(s,s);const RR=[...rim(8,8,CRH,.95),...rim(-8,8,CRH,.95)];
 const half=[[0,-236],[72,-244],[124,-226],[142,-282],[190,-326],[246,-318],[276,-262],[262,-196],[244,-160],[272,-96],[292,-50],[330,-12,1],[306,18],[330,66,1],[296,82],[308,136,1],[266,142],[262,192,1],[216,186],[190,238],[140,280],[76,306],[0,314]];
 const body=sh([[-250,-60],[-420,-20],[-560,120],[-640,400],[-660,1200,1],[660,1200,1],[640,400],[560,120],[420,-20],[250,-60]]);sil(g,body,grad(g,-60,700,0,'#1c0407',1,'#0c0204'),rim(4,9,CR,.8));
 for(const d of[-1,1])for(const q of[[[d*330,-24],[d*370,70],[d*360,180]],[[d*430,10],[d*486,120],[d*470,250]],[[d*520,90],[d*570,220],[d*560,360]]])stroke(g,q,[2,26,1],'#060102');
 sil(g,sh(mir(half)),grad(g,-300,320,0,'#120305',.55,'#23070a',1,'#120305'),RR);
 for(const d of[-1,1]){g.fillStyle='#0a0203';g.fill(sh([[d*164,-222],[d*172,-272],[d*204,-296],[d*238,-284],[d*248,-240],[d*230,-190],[d*196,-196]]).p);for(let i=0;i<4;i++)stroke(g,[[d*(182+i*14),-196],[d*(184+i*14),-226-i%2*8],[d*(192+i*12),-258]],[5,4,1],'#5a1a16')}
 g.save();g.globalAlpha=lerp(.22,.8,cl(on));// pale patches
 for(const d of[-1,1]){g.fillStyle='#7c2a20';g.fill(sh([[d*62,-104],[d*110,-138],[d*164,-126],[d*188,-86],[d*150,-96],[d*104,-94]]).p);g.fillStyle='#6a211b';g.fill(sh([[d*200,20],[d*262,30],[d*268,96],[d*226,158],[d*188,150],[d*204,90]]).p)}
 g.fillStyle='#7c2a20';g.fill(sh(mir([[0,108],[40,92],[92,104],[130,146],[124,196],[84,220],[30,214],[0,204]])).p);g.fillStyle='#5a1a16';g.fill(sh(mir([[0,216],[44,226],[66,252],[40,288],[0,296]])).p);
 // nose bridge light
 for(const d of[-1,1])stroke(g,[[d*46,-70],[d*40,0],[d*56,72]],[1,8,2],'#7c2a20');
 g.restore();// stripes
 const S='#050102';for(const d of[-1,1])for(const[q,w]of[[[[d*8,-226],[d*22,-196],[d*14,-160]],[2,16,1]],[[[d*44,-232],[d*66,-196],[d*40,-152]],[2,18,1]],[[[d*94,-222],[d*108,-190],[d*78,-150]],[2,18,1]],[[[d*4,-146],[d*34,-134],[d*52,-112]],[10,12,1]],[[[d*4,-116],[d*24,-104],[d*34,-84]],[8,9,1]],[[[d*276,-90],[d*226,-86],[d*196,-60]],[20,15,1]],[[[d*314,-10],[d*256,-22],[d*212,-6]],[24,18,1]],[[[d*318,64],[d*262,50],[d*216,64]],[24,17,1]],[[[d*300,130],[d*250,110],[d*206,122]],[22,15,1]],[[[d*248,190],[d*206,170],[d*170,180]],[20,13,1]],[[[d*176,246],[d*150,228],[d*112,236]],[14,10,1]]])stroke(g,q,w,S);
 // nose, mouth, whisker pads
 const no=sh([[-50,66],[-24,56],[0,60],[24,56],[50,66],[42,88],[16,108],[0,114],[-16,108],[-42,88]]);sil(g,no,'#0a0203',rim(0,7,CRH,.8));stroke(g,[[0,112],[0,146]],[7,6],S);if(o.sn>0){const q=o.sn;g.fillStyle='#050101';g.fill(sh(mir([[0,146],[40,170],[96,166],[118,186],[104,206+50*q],[60,226+64*q],[0,232+66*q]])).p);g.fillStyle='#8a1a18';g.fill(sh(mir([[0,206+30*q],[34,204+34*q],[52,222+52*q],[0,228+60*q]])).p);g.fillStyle='#fff3dc';for(const d of[-1,1]){g.fill(sh([[d*46,166,1],[d*78,168,1],[d*70,196+20*q],[d*56,196+52*q,1],[d*48,190+20*q]]).p);g.fill(sh([[d*40,232+58*q,1],[d*66,226+56*q,1],[d*62,214+34*q],[d*54,212+16*q,1],[d*44,218+34*q]]).p);for(let i=0;i<2;i++)g.fill(sh([[d*(4+i*18),160,1],[d*(20+i*18),162,1],[d*(12+i*18),176+6*q]]).p)}}
 for(const d of[-1,1]){stroke(g,[[0,144],[d*36,168],[d*82,170],[d*116,190]],[7,11,9,1],S);for(let i=0;i<3;i++)for(let j=0;j<3;j++){g.fillStyle=S;g.beginPath();g.arc(d*(50+j*20),124+i*13+j*2,3.4,0,TAU);g.fill()}
  for(let i=0;i<4;i++)stroke(g,[[d*84,128+i*12],[d*(190),104+i*30],[d*(330+i*-8),96+i*52+Math.sin(t*3+i)*5]],[3.5,3,.6],'#e88a70')}
 // eyes
 for(const d of[-1,1]){const ex=d*112,ey=-52,b=1-on;g.fillStyle=S;g.fill(sh([[d*36,-16,1],[d*64,-72],[d*112,-90],[d*166,-84],[d*190,-60,1],[d*160,-26],[d*112,-16],[d*66,-26]]).p);
  if(on>0){glow(g,ex,ey,150*on,'#ffb03a',.55*on);const h=48*Math.min(1,on*1.0);const e=sh([[d*50,-26,1],[d*82,ey-h*.14],[d*122,ey-h*.42],[d*158,ey-h*.44],[d*180,ey-16,1],[d*152,ey+h*.3],[d*112,ey+h*.52],[d*74,ey+h*.48]]);g.fillStyle=rad(g,ex,ey,4,64,0,'#ffffff',.5,'#fff6dc',1,'#ffc45a');g.fill(e.p);g.save();g.clip(e.p);g.fillStyle='#0a0203';g.beginPath();g.arc(ex+look*10,ey-2,17,0,TAU);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(ex+look*10-7,ey-9,5,0,TAU);g.fill();g.restore()}}
 g.restore()}
function shotF(t){const k=t-8,z=1+k*.06,em=out3(ph(t,7.94,8.52)),on=back(ph(t,8.36,8.46),1.6)*(1-bell(t,8.86,.05)*0),part=out3(ph(t,8.05,8.75));put(X,'spF');cam(X,z,.5,g=>{put(g,'f_far');fog(g,900,400,'#ff6a4a',.35,t*30)});
 const at=t>8.66?back(ph(t,8.66,8.84),1.6)*.10+ph(t,8.84,9.1)*.02:0;
 cam(X,z,1.1,g=>{tiger(g,540,lerp(1090,700,em)+at*20,lerp(1.0,1.16,em)+at,t,cl(on,0,1.15),{sn:cl(back(ph(t,8.66,8.82),1.6),0,1.1)});},540,760);
 cam(X,z,1.2,g=>fog(g,1060,420,'#b3202a',.4,-t*50+200));
 cam(X,z,1.45,g=>{for(const d of[-1,1]){g.save();g.translate(540+d*(part*120),part*70);g.rotate(d*part*.09+Math.sin(t*2.2+d)*.008);put(g,d>0?'f_midR':'f_midL',-540,0);g.restore()}});
 flies(X,t,41,12,'#ff7a4a',[60,300,1020,1500],.8);
 cam(X,z,1.9,g=>{for(const d of[-1,1]){g.save();g.translate(540+d*part*70,part*30);g.rotate(Math.sin(t*1.7+d)*.01);put(g,d>0?'f_nearR':'f_nearL',-540,0);g.restore()}});finish(t,.5,.55)}
// =============== G : it stares back ===============
// the mask from the side, facing right. x=0 is the rim that sits on the head
function maskSide(g,x,y,s,rot,look,lit){g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);
 const sil0=sh([[-14,-262,1],[40,-244],[92,-190],[112,-128],[104,-92],[96,-70],[116,-24],[152,30],[158,50],[140,66],[108,72],[110,96],[118,116],[128,134],[124,146],[110,152],[124,164],[122,184],[102,196],[112,222],[96,252],[48,264],[-10,262,1],[-34,170],[-46,60],[-46,-90],[-36,-200]]);
 g.save();g.translate(-15,1);g.fillStyle='#5e3a20';g.fill(sil0.p);g.restore();g.save();g.translate(-7,0);g.fillStyle='#b98a58';g.fill(sil0.p);g.restore();
 g.fillStyle=(()=>{const q=g.createLinearGradient(-50,0,150,0);q.addColorStop(0,'#e0b27c');q.addColorStop(.35,'#f9e6c4');q.addColorStop(1,'#fff8e6');return q})();g.fill(sil0.p);
 g.save();g.clip(sil0.p);
 g.fillStyle='#c81f1c';g.fill(sh([[-80,-300,1],[160,-300,1],[130,-186,1],[70,-196],[0,-176],[-70,-110,1]]).p);stroke(g,[[-60,-116],[0,-174],[70,-193],[126,-182]],[5,7,6,4],'#17110f');for(const[a,b,r]of[[-34,-168,8],[-4,-204,9],[34,-222,9],[68,-218,7]]){g.fillStyle='#ffc23a';g.beginPath();g.arc(a,b,r,0,TAU);g.fill()}
 g.fillStyle='#e0402cdd';g.beginPath();g.ellipse(8,52,34,36,0,0,TAU);g.fill();
 stroke(g,[[104,40],[92,62],[112,74],[140,70]],[3,8,7,3],'#8a4a2a');g.fillStyle='#4a1d12';g.beginPath();g.ellipse(126,64,9,5,0,0,TAU);g.fill();stroke(g,[[-26,6],[12,20],[56,4]],[1,5,1],'#c08050');stroke(g,[[-20,190],[4,204],[10,226]],[2.4,2,.5],'#a06c44');
 g.fillStyle='#c81f1c';g.fill(sh([[140,126,1],[104,132],[58,146,1],[84,176],[110,190],[140,186,1]]).p);stroke(g,[[62,148],[96,153],[134,152]],[1,6,5],'#4d0709');g.restore();
 // eye, brow, moustache
 g.fillStyle='#17110f';g.fill(sh([[-34,-46,1],[0,-92],[46,-102],[84,-76],[94,-48,1],[70,-14],[26,0],[-10,-14]]).p);const e=sh([[-22,-46,1],[6,-82],[46,-91],[76,-70],[84,-48,1],[64,-22],[26,-10],[-2,-22]]);g.fillStyle='#fffdf6';g.fill(e.p);g.save();g.clip(e.p);const px=36+look*26,py=-50+look*13;g.fillStyle='#7a3b16';g.beginPath();g.arc(px,py,27,0,TAU);g.fill();g.fillStyle='#120807';g.beginPath();g.arc(px,py,19,0,TAU);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(px-9,py-10,8+lit*2,0,TAU);g.fill();g.restore();
 g.fillStyle='#17110f';g.fill(sh([[106,-116],[66,-146],[14,-142],[-32,-104,1],[-20,-98],[22,-114],[66,-112],[100,-92]]).p);
 g.fill(sh([[126,86],[84,82],[40,96],[6,96],[-14,74],[-8,46],[12,46,1],[-16,24],[-40,52],[-32,104],[10,142],[60,150],[104,142],[130,118]]).p);stroke(g,[[112,102],[64,112],[14,122],[-18,96]],[1,5,4,1],'#5b4a44');
 g.fillStyle='#3a2115';g.beginPath();g.ellipse(-34,-104,6,8,0,0,TAU);g.fill();g.restore()}
// dad, true profile facing left, waist up ; origin = ear
function dadSide(g,x,y,s,t,o={}){const{look=0,lit=0,blink=0,nod=0}=o;g.save();g.translate(x,y);g.scale(s,s);const R=rim(9,5,CRH,1),R2=rim(6,5,CRH,.75);
 const body=sh([[-34,226],[-92,262],[-132,330],[-146,430],[-130,540],[-124,575,1],[152,575,1],[156,540],[176,430],[164,320],[116,254],[70,226]]);sil(g,body,'#1f070a',[...R,...rim(-6,5,CRH,.6)]);
 // the pole, held in front
 const pole=sh(); pole.add(brushPts([[-262,-190],[-250,300],[-240,690]],[13,16,17]));sil(g,pole,INK,rim(5,0,CRH,1));
 g.save();g.translate(0,196);g.rotate(nod);g.translate(0,-196);
 const head=sh([[10,-172],[-60,-160],[-106,-116],[-122,-74],[-131,-52],[-119,-28],[-138,6],[-168,38],[-160,52],[-131,56],[-134,68],[-146,79],[-141,89],[-114,94,1],[-138,101],[-140,114],[-122,124],[-133,144],[-124,171],[-92,184],[-40,168],[-30,210],[-30,290],[104,290],[92,160],[112,80],[122,0],[112,-90],[66,-154]]);
 const hair=sh([[16,-190],[-46,-184],[-92,-160],[-116,-128],[-128,-104,1],[-96,-104],[-64,-88],[-54,-44],[-46,12,1],[-28,10],[-18,-28],[14,-38],[38,-12],[40,40],[52,92],[66,122,1],[96,104],[122,46],[134,-26],[124,-104],[80,-166]]);
 sil(g,head,skin(g,-150,90,'#5e2a1c','#331410'));planes(g,head,[[-78,62,50,48,'#8a4230',.5],[-138,22,22,32,'#8a4230',.45],[-86,-22,48,28,'#2a100c',.5],[30,220,90,50,'#1a0706',.75]]);sil(g,hair,'#070203');sil(g,join(head,hair),null,R);for(const q of[[[-92,-140],[-20,-138],[60,-90],[104,-20]],[[-60,-160],[20,-154],[92,-96],[118,-40]],[[-46,-96],[0,-84],[56,-40],[92,40]]])stroke(g,q,[1,5,1],'#6a171a');
 const ear=sh([[-16,-6],[2,-30],[32,-24],[42,8],[26,42],[8,64],[-8,50]]);sil(g,ear,'#4c2016',rim(4,4,CRH,.9));stroke(g,[[4,-10],[22,-6],[24,18],[8,38]],[2,6,5,2],'#a83226');
 // calm eye, brow, moustache
 g.fill((g.fillStyle='#070203',sh([[-150,72],[-128,62],[-98,72],[-74,98,1],[-104,92],[-134,88]]).p));stroke(g,[[-126,-58],[-100,-68],[-60,-54]],[5,11,2],'#070203');
 eye(g,-86,-20,56,30,{lx:.75,ly:.1,f:-1,pr:.44,blink});stroke(g,[[-116,-22],[-92,-37],[-58,-24]],[2,8,2],'#070203');stroke(g,[[-104,2],[-84,6],[-64,0]],[1,4,1],'#6a171a');stroke(g,[[-56,60],[-50,96],[-64,130]],[1,5,1],'#6a171a');
 // mask strapped on the back
 const mx=128,my=-14;if(lit>0)glow(g,mx+40,my,300*(1+.2*lit),'#fff0d8',.22*lit);
 maskSide(g,mx,my,.66,.05,look,lit);
 for(const[w,c,o]of[[10,'#000000aa',4],[8,'#f9e4b8',0]])stroke(g,[[mx-20,my-70+o],[60,-72+o],[8,-58+o],[-46,-66+o],[-122,-84+o]],[w,w,w,w,w*.7],c);
 g.restore();
 // gamcha
 const tail=sh([[34,250],[96,262],[104,380],[98,500,1],[30,500,1],[34,380]]);sil(g,tail,'#6a1714',rim(5,3,CRH,.7));for(const i of[0,1,2])stroke(g,[[34,310+i*62],[68,318+i*62],[102,308+i*62]],[2,4,2],'#d9563c');for(const i of[0,1])stroke(g,[[54+i*24,270],[56+i*24,498]],[3,3],'#a83226');for(let i=0;i<6;i++)stroke(g,[[34+i*12,502],[33+i*12,530]],[4,1],CRH);
 sil(g,sh([[-60,204],[-20,214],[40,206],[96,186],[122,208],[128,250],[92,280],[20,290],[-56,276],[-92,248],[-84,216]]),'#6a1714',rim(5,8,CRH,1));for(const q of[[[-78,232],[0,248],[110,220]],[[-70,258],[10,270],[110,246]]])stroke(g,q,[1,6,1],'#a83226');for(let i=0;i<6;i++)stroke(g,[[-52+i*30,214-(i>3?(i-3)*8:0)],[-46+i*30,250],[-52+i*30,282]],[1,4,1],'#a83226');
 // near arm on the pole
 const arm=sh([[30,300],[-6,320],[-26,390],[-34,470],[-70,474],[-140,440],[-204,414],[-216,446],[-160,486],[-90,532],[-26,552],[20,530],[44,460],[66,380],[64,320]]);sil(g,arm,skin(g,0,0,'#4a1f15','#2e120e',300,540),rim(6,7,CRH,1));
 const hand=sh([[-196,404],[-226,396],[-262,398],[-274,414],[-268,428],[-276,440],[-268,454],[-272,466],[-258,476],[-226,474],[-194,456]]);sil(g,hand,'#4c2016',rim(4,5,CRH,1));for(const v of[428,446])stroke(g,[[-268,v],[-246,v+2],[-228,v+4]],[4,5,1],'#0a0203');
 g.restore()}
function boat(g,x,y,t){g.save();g.translate(x,y);g.rotate(Math.sin(t*2.2)*.008);const h=sh([[-420,-96],[-386,-74],[-300,-30],[-140,-6],[60,-2],[230,-22],[330,-66],[366,-84],[372,-70],[340,10],[270,74],[100,104],[-160,102],[-300,60],[-380,-10],[-424,-82]]);sil(g,h,'#120406',rim(-3,8,CRH,1));for(const q of[[[-350,-20],[-150,34],[60,40],[260,20],[330,-20]],[[-290,36],[-120,72],[80,78],[250,50]]])stroke(g,q,[1,6,6,1],'#6a171a');g.restore();
 for(let i=0;i<9;i++){const w=90+((i*53)%120),px=x-300+((i*137)%640),py=y+96+i*9;stroke(g,[[px-w,py],[px,py+Math.sin(t*3+i)*2],[px+w,py]],[1,4,1],'#ff7a5a66')}}
function tigerSide(g,x,y,s,t,o={}){const{ear=0,dip=0}=o;g.save();g.translate(x,y);g.scale(s,s);const R=[...rim(6,9,CRH,1)];
 const bd=sh([[20,-120],[120,-190],[230,-262],[330,-270],[430,-226],[560,-206],[900,-200,1],[900,1200,1],[-70,1200,1],[-96,700],[-90,420],[-70,250],[-60,100]]);sil(g,bd,grad(g,-260,700,0,'#1a0408',1,'#0a0204'),R);
 for(const q of[[[176,-226],[190,-120],[150,0]],[[262,-262],[290,-120],[246,60]],[[352,-264],[388,-120],[352,90]],[[452,-222],[486,-80],[460,120]],[[60,120],[20,210],[-30,250]],[[90,250],[30,340],[-50,380]]])stroke(g,q,[4,24,1],'#6a141a');
 g.save();g.translate(40,40);g.rotate(dip);g.translate(-40,-40);
 sil(g,sh([[-6,-160],[-22,-214],[2,-250],[38,-238],[50,-196],[44,-150]]),'#0c0305',R);
 const hd=sh([[-238,10],[-226,-14],[-196,-28],[-166,-44],[-148,-74],[-120,-112],[-72,-146],[-14,-164],[60,-160],[130,-110],[156,20],[126,130],[92,200],[66,262,1],[30,226],[8,272,1],[-22,226],[-48,254,1],[-72,204],[-108,188],[-150,190],[-196,184],[-224,164],[-228,140],[-214,126,1],[-240,116],[-254,90],[-250,60],[-240,36]]);sil(g,hd,'#260809',R);
 const e=sh([[8,-140],[-4,-196-ear*8],[18,-236-ear*10],[58,-238-ear*8],[86,-200],[88,-150],[50,-118]]);sil(g,e,'#1a0508',R);g.fillStyle='#060102';g.fill(sh([[24,-150],[18,-190],[36,-214],[58,-204],[64,-170],[48,-140]]).p);
 g.fillStyle='#7c2a20';g.fill(sh([[-242,60],[-206,36],[-160,44],[-134,86],[-152,122],[-206,128],[-240,108]]).p);g.fillStyle='#5a1a16';g.fill(sh([[-218,146],[-180,138],[-140,146],[-150,178],[-196,176]]).p);g.fillStyle='#6a211b';g.fill(sh([[-100,60],[-44,34],[6,70],[14,140],[-20,196],[-60,186],[-96,140]]).p);g.fill(sh([[-150,-84],[-116,-118],[-74,-124],[-58,-100],[-96,-100]]).p);
 for(const[q,w]of[[[[-96,-128],[-84,-104],[-64,-96]],[2,12,1]],[[[-46,-154],[-34,-112],[-46,-84]],[2,18,1]],[[[0,-160],[10,-110],[-12,-70]],[2,20,1]],[[[120,-60],[50,-50],[-6,-16]],[24,20,1]],[[[146,10],[70,14],[6,40]],[26,21,1]],[[[134,90],[70,84],[18,102]],[26,20,1]],[[[100,170],[50,150],[6,160]],[22,17,1]],[[[-20,226],[-40,196],[-74,180]],[14,12,1]]])stroke(g,q,w,'#070203');
 stroke(g,[[-222,131],[-186,132],[-152,122],[-128,134]],[6,9,8,1],'#040101');g.fillStyle='#040101';g.fill(sh([[-246,28],[-238,2],[-216,-10],[-202,8],[-212,34],[-232,44]]).p);stroke(g,[[-240,6],[-226,-6],[-212,-4]],[1,5,1],CRH);g.fillStyle='#070203';
 for(let i=0;i<3;i++)for(let j=0;j<3;j++){g.beginPath();g.arc(-206+j*20,72+i*15+j*3,3.6,0,TAU);g.fill()}
 for(let i=0;i<4;i++)stroke(g,[[-190+i*6,72+i*13],[-250+i*6,60+i*34],[-352+i*22,74+i*56]],[3,2.6,.6],'#ffb79a');
 // eye, fixed on the mask
 glow(g,-116,-54,90,'#ffb03a',.6);g.fillStyle='#040101';g.fill(sh([[-164,-22,1],[-146,-62],[-106,-86],[-52,-78,1],[-80,-38],[-122,-18]]).p);g.fillStyle='#fff8e4';const ey=sh([[-150,-30,1],[-134,-58],[-104,-74],[-68,-70,1],[-86,-44],[-118,-28]]);g.fill(ey.p);g.save();g.clip(ey.p);g.fillStyle='#0a0203';g.beginPath();g.arc(-121,-62,15,0,TAU);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(-126,-68,4.5,0,TAU);g.fill();g.restore();g.restore();g.restore()}
function shotG(t){const k=t-9.05,z=1+k*.06,st=1-(1-ph(t,9.05,9.42))**1.8,sn=io(ph(t,9.37,9.45)),gl=sn*Math.exp(-Math.max(0,t-9.45)*2.4);put(X,'spG');
 cam(X,z,.4,g=>{fog(g,820,340,'#ffb08a',.4,t*24);put(g,'g_far')});cam(X,z,.6,g=>{fog(g,960,340,'#ff5a3c',.5,-t*30+100);put(g,'g_mid')});
 const bob=Math.sin(t*2.6)*4,dx=-k*16;
 cam(X,z,1,g=>{reeds(g,t,61,60,1130,170,'#4a0c12');g.fillStyle=grad(g,1100,1420,0,'#4a0c1200',.1,'#4a0c12',1,'#1a0407');g.fillRect(-60,1100,1200,500);
  dadSide(g,392+dx,560+bob,1.1,t,{look:lerp(.1,1,sn),lit:gl,blink:bell(t,9.2,.07),nod:Math.sin(t*2.6)*.008});boat(g,420+dx,1185+bob,t);
  for(let i=0;i<3;i++){const u=((t*.9+i/3)%1);g.strokeStyle='#ff8a6a';g.globalAlpha=(1-u)*.6;g.lineWidth=3;g.beginPath();g.ellipse(392+dx-262,560+690*1.1+bob*.3,12+u*70,3+u*13,0,0,TAU);g.stroke()}g.globalAlpha=1},470,640);
 flies(X,t,51,14,'#ff8a5a',[60,300,1020,1300],.8);
 cam(X,z,1.4,g=>{fog(g,1210,320,'#c42028',.35,-t*60);tigerSide(g,lerp(1010,790,st)+(1-sn)*Math.sin(t*9)*2,1500+Math.sin(st*Math.PI*2)*9,1.15,t,{ear:sn,dip:lerp(-.02,.09,sn)})},540,1000);
 cam(X,z,1.8,g=>{reeds(g,t,63,34,1990,480,'#050102',-60,W+60,24,sn>.5?.8:1.4)});finish(t,.5,.5)}
// =============== setup ===============
window.ready=async()=>{const f=new FontFace('Outfit3','url(fonts/Outfit.ttf)',{weight:'100 900'});await f.load();document.fonts.add(f);GRAT=d3.geoGraticule().step([15,15])();
 mkFog();mkMask();mkGeo();
 layer('vig',g=>{const q=g.createRadialGradient(540,900,520,540,900,1250);q.addColorStop(0,'#0000');q.addColorStop(1,'#000');g.fillStyle=q;g.fillRect(0,0,W,H);g.fillStyle=grad(g,1500,H,0,'#0000',1,'#000c');g.fillRect(0,1500,W,420)});
 space('spA','#01070d','#04222c','#0c5a63','#d8fff8');space('spB','#0a0103','#3a060b','#a3141a','#ffd8c8');
 layer('glB',g=>globe(g,0,PAL.B,1,true));
 // C amber dusk
 sky('spC',[0,'#4a0a12',.2,'#9c2410',.42,'#d6601a',.6,'#ffa63a',1,'#ffc766'],[540,760,300,'#fffbe0','#ffdc84','#ff8a2c']);
 layer('c_far',g=>{const s=new Sh();treeline(s,1010,90,4,26,1180);g.fillStyle=grad(g,900,1180,0,'#c9581c',1,'#f0923a');g.fill(s.p);const r=rng(8),q=new Sh();for(const[x,h]of[[60,330],[350,250],[760,240],[1010,360]])mangrove(q,x,1150,h,r,15,1.1);g.fillStyle=grad(g,820,1180,0,'#9c3a14',1,'#d8701f');g.fill(q.p)});
 layer('c_hut',g=>{// water glints
  g.fillStyle=grad(g,1190,H,0,'#a8441a',.4,'#5a1f10',1,'#2a0d0a');g.fillRect(0,1190,W,H);for(let i=0;i<26;i++){const r=rng(i+90),y=1200+r()*300,w=60+r()*200;stroke(g,[[540-w+r()*100,y],[540,y+2],[540+w*r(),y]],[1,5,1],'#ffcf7a66')}
  const s=new Sh(),r=rng(21);mangrove(s,-10,1230,620,r,22,1);mangrove(s,1090,1230,560,r,22,1);g.fillStyle=grad(g,600,1240,0,'#4a160d',1,'#7a2c14');g.fill(s.p);
  // stilt hut
  g.save();g.translate(270,1000);const c='#5a1d10';for(const x of[-150,-60,40,130])stroke(g,[[x,60],[x+3,150],[x-2,236]],[13,12,14],c);stroke(g,[[-150,80],[-60,180]],[6,6],c);stroke(g,[[130,80],[40,180]],[6,6],c);
  g.fillStyle=c;g.fill(sh([[-176,56,1],[160,52,1],[162,76,1],[-178,80,1]]).p);g.fillStyle='#4a170d';g.fill(sh([[-142,60,1],[-138,-60,1],[124,-62,1],[130,58,1]]).p);g.fillStyle='#ffd778';g.fill(sh([[-88,-30,1],[-36,-32,1],[-36,20,1],[-88,20,1]]).p);g.fillStyle='#4a170d';g.fillRect(-64,-34,5,58);g.fillRect(-90,-8,56,5);g.fillStyle='#ffb84d';g.fill(sh([[30,-34,1],[84,-36,1],[86,56,1],[32,57,1]]).p);
  const rf=sh([[-196,-34],[-120,-112],[-58,-176],[0,-186],[56,-178],[118,-116],[188,-38],[176,-28,1],[150,-42],[128,-26,1],[100,-42],[74,-28,1],[44,-44],[16,-28,1],[-14,-44],[-44,-28,1],[-74,-44],[-104,-28,1],[-134,-44],[-168,-24,1]]);sil(g,rf,'#3a110b',rim(-5,7,AM,.9));for(let i=-5;i<=5;i++)stroke(g,[[i*9,-172],[i*20,-110],[i*30,-46]],[1,4,1],'#8a3a16');
  stroke(g,[[96,238],[104,150],[112,76]],[7,6,6],c);stroke(g,[[126,238],[134,150],[142,76]],[7,6,6],c);for(let i=0;i<5;i++)stroke(g,[[98+i*3,220-i*32],[134+i*3,220-i*32]],[6,6],c);g.restore()});
 const lv=(n,c,b,seed)=>{layer(n,g=>{const s=new Sh(),r=rng(seed);sprig(s,-20,210,-.25,5,150,54,.12);sprig(s,-30,60,.2,6,170,60,.1);sprig(s,120,-30,.75,5,150,54,.09);sprig(s,-30,420,.05,3,120,44,.2);g.fillStyle=c;g.fill(s.p)},760,760);if(b)blurL(n,b)};lv('c_lv','#1a0708',5,3);
 // D teal
 sky('spD',[0,'#021318',.35,'#07444c',.65,'#0f8583',1,'#0a4d52'],[540,745,430,'#eafff6','#8fe9d8','#3fd9c6',.8]);
 layer('d_far',g=>{const s=new Sh();treeline(s,1230,110,14,30,H);g.fillStyle=grad(g,1100,1600,0,'#0d6a6c',1,'#0a4a50');g.fill(s.p);const q=new Sh(),r=rng(33);for(const[x,h]of[[0,760],[1085,820]])mangrove(q,x,1500,h,r,26,1);g.fillStyle=grad(g,700,1500,0,'#063238',1,'#0a5055');g.fill(q.p)});
 // E orange, low sun straight behind his head
 sky('spE',[0,'#3c0812',.22,'#94200f',.46,'#e0651c',.62,'#ffae40',1,'#ff9a3c'],[540,700,395,'#fff6d0','#ffcf6a','#ff7a26']);
 layer('e_far',g=>{const s=new Sh();treeline(s,1010,100,24,26,H);g.fillStyle=grad(g,900,1400,0,'#c4541c',1,'#8a3014');g.fill(s.p);const q=new Sh(),r=rng(12);for(const[x,h]of[[40,640],[1050,700]])mangrove(q,x,1210,h,r,22,1);g.fillStyle=grad(g,600,1240,0,'#6a2112',1,'#a03c16');g.fill(q.p)});
 // F crimson
 sky('spF',[0,'#160206',.3,'#4a0810',.6,'#a3161c',1,'#3a060c'],[540,640,430,'#ff9a6a','#e5302a','#ff3a2a',.8]);
 layer('f_far',g=>{const q=new Sh(),r=rng(44);for(const[x,h]of[[-20,1000],[190,760],[900,800],[1100,1050]])mangrove(q,x,1350,h,r,28,1);g.fillStyle=grad(g,400,1400,0,'#4a0a10',1,'#7a1218');g.fill(q.p)});
 const bush=(n,c0,c1,seed,arr,b)=>{layer(n,g=>{for(const[x,y,a,m,L,w]of arr){const s=new Sh();sprig(s,x,y,a,m,L,w,seed);sil(g,s,grad(g,600,1900,0,c0,1,c1),b?[]:rim(-3,6,CR,.55))}});if(b)blurL(n,b)};
 bush('f_midL','#2a060c','#0c0205',-.05,[[-40,1960,-1.15,6,320,112],[120,1990,-1.35,6,310,110],[300,1980,-1.75,5,300,108],[430,1990,-1.35,5,300,104],[-60,1360,-.45,4,250,88]],0);
 bush('f_midR','#260509','#0c0205',.05,[[1130,1960,-1.95,6,320,112],[960,1980,-1.8,6,320,112],[790,1980,-1.35,5,300,106],[640,1990,-1.8,5,310,108],[1150,1290,-2.7,4,240,84]],0);
 bush('f_nearL','#080103','#050102',.06,[[-70,1940,-1.0,4,350,124],[190,2050,-1.75,4,330,118],[-120,-40,.45,3,280,100],[-110,300,.2,2,220,80]],6);
 bush('f_nearR','#080103','#050102',-.06,[[1150,1960,-2.2,4,350,124],[880,2060,-1.4,4,340,118],[620,2110,-1.7,4,320,116],[1190,-60,2.55,4,290,104],[1210,330,2.95,2,220,80]],6);
 // G crimson dusk
 sky('spG',[0,'#1c0308',.25,'#6a0d14',.5,'#d4321f',.62,'#ff7a42',1,'#7a1218'],[430,560,350,'#ffe9c0','#ff8a4a','#ff5a34']);
 layer('g_far',g=>{const s=new Sh();treeline(s,930,110,34,24,H);g.fillStyle=grad(g,820,1200,0,'#a8241c',1,'#d8482c');g.fill(s.p)});
 layer('g_mid',g=>{const q=new Sh(),r=rng(77);for(const[x,h]of[[-70,860],[1120,900],[900,430]])mangrove(q,x,1130,h,r,25,1);g.fillStyle=grad(g,350,1150,0,'#3f0910',1,'#7a141a');g.fill(q.p);g.fillStyle=grad(g,1090,1500,0,'#5a0f15',1,'#1c0407');g.fill(sh([[-60,1110,1],[200,1096],[540,1106],[860,1092],[1150,1110,1],[1150,1920,1],[-60,1920,1]]).p)});
};
window.draw=t=>{X.setTransform(1,0,0,1,0,0);X.globalAlpha=1;X.globalCompositeOperation='source-over';t+=1e-6;
 if(t<2.25)shotA(t);else if(t<4)shotB(t);else if(t<4.9)shotC1(t);else if(t<5.95)shotC2(t);else if(t<6.76)shotD(t);else if(t<8)shotE(t);else if(t<9.05)shotF(t);else shotG(t);if(t>=4)caption(t)};
