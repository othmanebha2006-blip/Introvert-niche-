/* face.js — cartoon character kit (plain canvas 2D, no deps).
 * UNITS: every coordinate below is in "head units": head width (temple outline centre to
 * temple outline centre) = 1000, origin = midpoint between the eyes, y down.
 * drawFace(ctx,{x,y,W}) puts that origin at x,y with a head W canvas-px wide.
 * Light always comes from the upper LEFT. Paint order matters: outline is stroked first and the
 * light/shadow planes are clipped to the head path afterwards, so they eat the inner half of the
 * outline on the cheek and jaw — that is where the thick/thin notches of the look come from.
 */
const INK = '#171013', INK2 = '#1a0e0e', EYEWHITE = '#f9f7f8', IRIS = '#49413f';

/* base, hi = light plane, s1 = shadow plane / eye socket, s2 = bag crescent + ear hole,
 * s3 = darkest side plane + under-chin neck shadow, lip */
const SKINS = {
  pale:  {base:'#f4e2cb',hi:'#f8f6f6',s1:'#b0a093',s2:'#7d6c61',s3:'#918077',lip:'#8f8179'},
  wan:   {base:'#d6c5b4',hi:'#f8f0df',s1:'#93857b',s2:'#564748',s3:'#6e6058',lip:'#6a6061'},
  tan:   {base:'#c1a48a',hi:'#edcdb4',s1:'#866b5e',s2:'#4b3a37',s3:'#614f48',lip:'#62514f'},
  brown: {base:'#8f6548',hi:'#bd8d68',s1:'#5f4234',s2:'#33241f',s3:'#432f27',lip:'#4d3431'},
  orange:{base:'#d9722e',hi:'#f59c4c',s1:'#a34e1d',s2:'#5e2c12',s3:'#7c3b15',lip:'#7a3b1e'}
};
const HAIRS = {
  black:{fill:'#211c21',line:'#5b5259'}, darkbrown:{fill:'#332828',line:'#61565c'},
  brown:{fill:'#935b2b',line:'#5b4048'}, ginger:{fill:'#b4632a',line:'#6a3f3a'},
  grey:{fill:'#85807c',line:'#574c56'}, silver:{fill:'#aeaaa7',line:'#6d666b'}, white:{fill:'#eeebe4',line:'#8d868a'}, blond:{fill:'#cfa552',line:'#85633f'}
};
/* jaw = chin y (690 child … 990 old man), neck = half width, neckLen = chin → neckline */
const AGES = {
  child:{jaw:690,neck:165,neckLen:435,body:1.0},
  teen: {jaw:760,neck:180,neckLen:440,body:1.02},
  adult:{jaw:880,neck:245,neckLen:445,body:1.10},
  woman:{jaw:890,neck:180,neckLen:480,body:1.05},
  old:  {jaw:965,neck:190,neckLen:510,body:1.06}
};

function _shade(hex,k){const n=parseInt(hex.slice(1),16);const f=v=>Math.max(0,Math.min(255,Math.round(v*k)));
  return `rgb(${f(n>>16)},${f(n>>8&255)},${f(n&255)})`;}
function _poly(c,p,fill){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();c.fillStyle=fill;c.fill();}
function _line(c,w,col,fn){c.beginPath();fn(c);c.lineWidth=w;c.strokeStyle=col;c.lineCap='round';c.lineJoin='round';c.stroke();}
const _lerp=(a,b,t)=>a+(b-a)*t;

/* Everything under y=100 stretches with age so the chin lands on `jaw`. */
function _stretch(jaw){const k=(jaw-100)/590;return y=>y<=100?y:100+(y-100)*k+45*(k-1)*Math.sin(Math.PI*Math.min(1,(y-100)/590));}

function _headPath(c,m,top){
  c.beginPath();
  c.moveTo(0,top);
  c.bezierCurveTo(300,top,498,top+190,502,-90);
  c.bezierCurveTo(503,40,478,m(140),445,m(215));
  c.quadraticCurveTo(412,m(285),374,m(332));
  c.lineTo(357,m(362));                                  // the little jaw notch
  c.bezierCurveTo(318,m(520),205,m(688),0,m(690));
  c.bezierCurveTo(-205,m(688),-318,m(520),-357,m(366));
  c.lineTo(-376,m(336));
  c.quadraticCurveTo(-412,m(285),-445,m(215));
  c.bezierCurveTo(-478,m(140),-503,40,-502,-90);
  c.bezierCurveTo(-498,top+190,-300,top,0,top);
  c.closePath();
}

function _ear(c,s,skin,k){               // s=-1 left (lit), +1 right (shaded), k = size (old 1.15)
  c.save();c.scale(-s,1);                // drawn as the left ear, mirrored for the right
  c.translate(-485,40);c.scale(k,k);c.translate(485,-40);
  c.beginPath();c.moveTo(-470,-120);
  c.bezierCurveTo(-520,-190,-600,-190,-642,-110);
  c.bezierCurveTo(-692,-10,-672,150,-632,226);
  c.bezierCurveTo(-588,312,-510,308,-440,235);
  c.closePath();
  c.fillStyle=s<0?skin.base:skin.s1;c.fill();
  c.lineWidth=27;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  c.beginPath();c.moveTo(-512,-66);
  c.bezierCurveTo(-560,-105,-606,-80,-614,-10);
  c.quadraticCurveTo(-616,55,-592,98);
  c.lineTo(-512,166);c.closePath();c.fillStyle=skin.s2;c.fill();
  c.restore();
}

/* One eye. dx=0 for the left eye, 460 for the right: the eye is TRANSLATED, never mirrored. */
function _eye(c,dx,o){
  const {skin,open,look,irisR,lashes,crease,bloodshot,white:EW=EYEWHITE,irisC=IRIS}=o;
  c.save();c.translate(dx,0);
  const wt=-113*open, wb=(open>.02?1:0)*(28+85*Math.pow(open,.85)), lt=1.44*wt-27*Math.min(1,open*4);
  if(open>.06){
    // heavy upper lid
    c.beginPath();c.moveTo(-434,20*open+4);
    c.bezierCurveTo(-385,lt*.62,-320,lt,-235,lt);
    c.bezierCurveTo(-150,lt,-90,lt*.5,-44,-6);
    c.lineTo(-52,8);c.lineTo(-80,0);c.lineTo(-392,2);c.lineTo(-418,26*open+4);c.closePath();
    c.fillStyle=INK;c.fill();c.lineWidth=8;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
    // white
    const white=()=>{c.beginPath();c.moveTo(-392,0);
      c.bezierCurveTo(-345,wt*.72,-275,wt,-215,wt);
      c.bezierCurveTo(-165,wt,-128,wt*.8,-103,wt*.62);
      c.lineTo(-78,-4);
      c.bezierCurveTo(-112,wb*.6,-165,wb,-232,wb);
      c.bezierCurveTo(-300,wb,-360,wb*.6,-392,0);c.closePath();};
    white();c.fillStyle=EW;c.fill();
    c.save();white();c.clip();
    if(bloodshot)for(const v of [[[-385,-20],[-350,-32],[-330,-12],[-290,-18]],[[-372,35],[-335,45],[-318,70],[-300,62]],
      [[-85,-15],[-125,-28],[-145,-5],[-180,-14]],[[-98,42],[-140,52],[-165,36]]])
      _line(c,11,'#6b2426',k=>v.forEach((p,i)=>i?k.lineTo(p[0],p[1]):k.moveTo(p[0],p[1])));
    const ix=-222+look[0]*62, iy=-3+look[1]*42, R=irisR;
    c.beginPath();c.arc(ix,iy,R,0,7);c.fillStyle=irisC;c.fill();
    c.beginPath();c.arc(ix,iy,Math.max(R*.3,R*.68-17),0,7);c.fillStyle='#0d0809';c.fill();
    c.beginPath();c.arc(ix-23,Math.max(iy-26,Math.min(iy,wt+R*.25)),R*.255,0,7);c.fillStyle='#fdfbfb';c.fill();
    c.restore();
    // lower rim
    _line(c,17,INK2,k=>{k.moveTo(-398,-2);k.bezierCurveTo(-362,wb*.64,-302,wb+8,-232,wb+8);k.bezierCurveTo(-160,wb+8,-108,wb*.64,-72,-6);});
  } else {
    // shut: one heavy, almost straight stroke
    c.beginPath();c.moveTo(-430,20);c.quadraticCurveTo(-235,-12,-44,-2);c.lineTo(-44,12);
    c.quadraticCurveTo(-235,14,-422,42);c.closePath();c.fillStyle=INK;c.fill();c.lineWidth=8;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  }
  if(crease){const t=Math.min(-88,lt-90);
    _line(c,13,INK2,k=>{ if(dx){k.moveTo(-386,t+44);k.bezierCurveTo(-320,t-8,-180,t-20,-75,t+54);}
      else{k.moveTo(-392,t+46);k.bezierCurveTo(-300,t-12,-170,t-12,-72,t+52);} });}
  if(lashes){const s=dx?1:-1;c.save();if(dx)c.translate(-470,0),c.scale(-1,1);
    const q=Math.max(.35,open);
    _line(c,14,INK,k=>{k.moveTo(-446,-158*q);k.lineTo(-385,-98*q);});
    _line(c,14,INK,k=>{k.moveTo(-462,-46*q);k.lineTo(-404,4);});c.restore();}
  c.restore();
}

/* inner / outer: vertical offsets (+down). angry = inner +90..+130, outer -10; sad/worried = inner -45 */
function _brow(c,s,inner,outer,thick){
  c.save();if(s>0)c.scale(-1,1);
  const xo=-396,xi=-68,yo=-208+outer,yi=-292+inner,pk=Math.min(yo,yi)-36;
  c.beginPath();c.moveTo(xo,yo-6);
  c.bezierCurveTo(-310,_lerp(yo,pk,.85),-190,pk-4,xi,yi-9);
  c.quadraticCurveTo(xi+10,yi,xi,yi+7);
  c.bezierCurveTo(-190,yi+6+thick*.35,-280,_lerp(yo,pk,.55)+thick*.4,xo+12,yo+9);
  c.quadraticCurveTo(xo-6,yo+6,xo,yo-6);c.closePath();
  c.fillStyle=INK;c.fill();c.lineWidth=8;c.strokeStyle=INK;c.lineJoin='round';c.stroke();c.restore();
}

function _nose(c,dy){
  c.save();c.translate(0,dy);
  _line(c,18,INK2,k=>{k.moveTo(-106,203);k.bezierCurveTo(-142,238,-134,284,-96,279);k.quadraticCurveTo(-80,278,-68,265);
    k.bezierCurveTo(-38,300,36,300,62,264);k.quadraticCurveTo(76,280,96,277);k.bezierCurveTo(132,270,126,226,98,202);});
  for(const [a,b,d] of [[-78,-17,1],[12,76,-1]]){c.beginPath();c.moveTo(a,255+(d>0?0:4));c.bezierCurveTo(a+18,233,b-20,233,b,255+(d>0?6:-2));
    c.quadraticCurveTo((a+b)/2,252,a,255+(d>0?0:4));c.fillStyle=INK2;c.fill();c.lineWidth=5;c.strokeStyle=INK2;c.stroke();}
  c.restore();
}

/* Mouths, origin = mouth centre.
 * 'closed' | 'smile' (closed, corners up) | 'sad' | 'talk' | 'grin' | 'cry'  ; open 0..1 */
function _mouth(c,type,open,skin){
  if(type==='closed'||type==='smile'||type==='sad'){
    const up=type==='smile'?-46:type==='sad'?30:0, w=type==='smile'?192:170;
    c.beginPath();c.moveTo(-w*.86,-8+up*.8);
    c.bezierCurveTo(-90,-26+up*.3,-58,-44,-34,-43);c.quadraticCurveTo(-14,-42,0,-22);
    c.quadraticCurveTo(14,-43,36,-42);c.bezierCurveTo(60,-42,90,-26+up*.3,w*.84,-8+up*.8);
    c.bezierCurveTo(80,62+up*.1,-80,62+up*.1,-w*.86,-8+up*.8);c.closePath();
    c.fillStyle=skin.lip;c.fill();c.lineWidth=13;c.strokeStyle=INK2;c.lineJoin='round';c.stroke();
    _line(c,20,INK,k=>{k.moveTo(-w,-8+up);k.quadraticCurveTo(0,8-up*.55,w-4,-9+up);});
    return;
  }
  // open mouths: black shape + a row of tooth cells that hugs the upper lip
  const P=type==='grin'?{w:272,cy:-60,top:6,bot:114+100*open,th:42,inset:30,n:8}
        :type==='cry' ?{w:162,cy:-22,top:-56,bot:70+90*open,th:42,inset:30,n:8}
        :              {w:160,cy:2,top:-17,bot:20+110*open,th:26+20*open,inset:-2-6*open,n:8,lw:46};
  const topY=x=>{const t=x/P.w;return _lerp(P.top,P.cy,t*t);};
  c.beginPath();c.moveTo(-P.w,P.cy);
  c.quadraticCurveTo(0,2*P.top-P.cy,P.w,P.cy);
  const d=P.bot-P.cy;
  c.bezierCurveTo(P.w*.98,P.cy+d*.72,P.w*.55,P.bot,0,P.bot);
  c.bezierCurveTo(-P.w*.55,P.bot,-P.w*.98,P.cy+d*.72,-P.w,P.cy);
  c.closePath();
  c.fillStyle='#150e11';c.fill();c.lineWidth=P.lw||24;c.strokeStyle='#150e11';c.lineJoin='round';c.stroke();
  c.save();c.clip();
  if(d>235){c.beginPath();c.ellipse(0,P.bot+4,P.w*.46,d*.20,0,0,7);c.fillStyle='#4d2c30';c.fill();}
  const tw=P.w*1.72,cell=tw/P.n;
  for(let i=0;i<P.n;i++){
    const a=-tw/2+i*cell+3.5,b=a+cell-7;
    const taper=x=>{const t=Math.abs(x)/(tw/2);return t<.62?1:Math.max(.08,1-(t-.62)/.38*.92);};
    const y0=x=>topY(x)+P.inset+P.th*(1-taper(x))*(type==='grin'?.05:.5), y1=x=>y0(x)+P.th*taper(x);
    _poly(c,[[a,y0(a)],[b,y0(b)],[b,y1(b)],[a,y1(a)]],'#fbf9f9');
  }
  c.restore();
}

function _drop(c,x,y,h,fill){            // sweat bead, tip at the top
  c.beginPath();c.moveTo(x,y-h*.5);c.bezierCurveTo(x+h*.12,y-h*.2,x+h*.28,y,x+h*.25,y+h*.2);
  c.bezierCurveTo(x+h*.2,y+h*.5,x-h*.2,y+h*.5,x-h*.25,y+h*.2);c.bezierCurveTo(x-h*.28,y,x-h*.12,y-h*.2,x,y-h*.5);c.closePath();
  c.fillStyle=fill||'#fbf8f8';c.fill();c.lineWidth=12;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
}
function _tear(c,x,y,len){               // ruler-like stream: square top, widest at 65 %, pointed end
  if(len<70){_drop(c,x,y+36,70);return;}
  c.beginPath();c.moveTo(x-20,y);c.lineTo(x+20,y);c.lineTo(x+27,y+len*.62);c.quadraticCurveTo(x+22,y+len*.88,x+4,y+len);
  c.quadraticCurveTo(x-22,y+len*.88,x-26,y+len*.62);c.closePath();
  c.fillStyle='#fbf9fa';c.fill();c.lineWidth=13;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
}

/* ---------- hair ---------- */
function _hairBack(c,type,H){
  if(type==='long'){
    c.beginPath();c.moveTo(-560,-330);c.bezierCurveTo(-660,-100,-668,500,-668,700);
    c.bezierCurveTo(-665,1050,-625,1250,-605,1478);
    c.lineTo(-365,1392);c.lineTo(-245,1535);c.lineTo(-95,1400);c.lineTo(145,1535);c.lineTo(268,1385);c.lineTo(415,1520);c.lineTo(645,1432);
    c.bezierCurveTo(660,1200,692,900,690,700);c.bezierCurveTo(690,400,660,-100,565,-340);c.closePath();
    c.fillStyle=H.fill;c.fill();c.lineWidth=30;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
    for(const [a,b] of [[-600,-575],[-440,-415],[-265,-250],[-85,-78],[90,95],[270,255],[445,425],[610,600]])
      _line(c,9,H.line,k=>{k.moveTo(a,150);k.lineTo(b,1330);});
  }
}
function _parted(c,H,half,top,tipX,tipY){  // centre-parted curtains (long + bun)
  c.beginPath();c.moveTo(4,-610);
  c.bezierCurveTo(-150,-495,-300,-370,-380,-225);c.quadraticCurveTo(-475,-60,-500,tipY-60);
  c.quadraticCurveTo(-tipX+10,tipY+22,-tipX,tipY);
  c.bezierCurveTo(-half-6,-60,-half-6,-180,-half+4,-330);
  c.bezierCurveTo(-half+22,-600,-330,top,0,top);
  c.bezierCurveTo(330,top,half-22,-600,half-4,-330);
  c.bezierCurveTo(half+6,-180,half+6,-60,tipX,tipY);
  c.quadraticCurveTo(tipX-10,tipY+22,500,tipY-60);
  c.quadraticCurveTo(475,-60,385,-225);c.bezierCurveTo(300,-370,155,-495,4,-610);c.closePath();
  c.fillStyle=H.fill;c.fill();c.lineWidth=31;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  const T=top+34;
  for(const p of [[-45,-480,-250,-478,0],[-30,-350,-300,-350,-262],[-20,-215,-300,-210,-478],[-6,-70,-200,-66,-615]]){
    for(const s of [-1,1])_line(c,11,H.line,k=>{k.moveTo(-s*p[0]*(-1),T);k.quadraticCurveTo(-s*p[1]*.93*(-1)*1,T+(p[4]-T)*.26,-s*p[3]*(-1),p[4]);});
  }
}
function _hairFront(c,type,H){
  const st=()=>{c.fillStyle=H.fill;c.fill();c.lineWidth=33;c.strokeStyle=INK;c.lineJoin='round';c.stroke();};
  if(type==='buzz'){
    c.beginPath();c.moveTo(-505,-215);c.bezierCurveTo(-495,-560,-270,-738,0,-738);c.bezierCurveTo(270,-738,495,-560,503,-215);
    c.lineTo(436,-388);c.lineTo(338,-500);c.lineTo(138,-575);c.lineTo(-100,-580);c.lineTo(-335,-520);c.lineTo(-445,-398);c.closePath();
    c.fillStyle=H.fill;c.fill();
    c.save();c.clip();_poly(c,[[-330,-520],[-300,-610],[-50,-710],[30,-680],[330,-640],[338,-500],[138,-590],[-100,-590]],'rgba(255,240,250,.07)');
    let r=7;const rnd=()=>(r=(r*16807)%2147483647)/2147483647;
    c.globalAlpha=.75;for(let i=0;i<34;i++){const x=i<17?-300+rnd()*190:-90+Math.floor(rnd()*8)*52+rnd()*22,y=-690+Math.abs(x)*.2+rnd()*50;_line(c,6,H.line,k=>{k.moveTo(x+8,y);k.lineTo(x-8,y+22+rnd()*26);});}c.globalAlpha=1;
    c.restore();
    _line(c,30,INK,k=>{k.moveTo(-505,-215);k.bezierCurveTo(-495,-560,-270,-738,0,-738);k.bezierCurveTo(270,-738,495,-560,503,-215);});
    _line(c,12,INK,k=>{[[-505,-215],[-445,-398],[-335,-520],[-100,-580],[138,-575],[338,-500],[436,-388],[503,-215]].forEach((p,i)=>i?k.lineTo(...p):k.moveTo(...p));});
  } else if(type==='swoop'){
    c.beginPath();c.moveTo(-503,-262);c.bezierCurveTo(-512,-610,-300,-856,0,-856);c.bezierCurveTo(310,-856,512,-610,507,-235);
    c.lineTo(462,-388);c.bezierCurveTo(200,-392,-90,-500,-216,-608);c.bezierCurveTo(-290,-460,-430,-400,-503,-262);c.closePath();st();
    _line(c,10,H.line,k=>{k.moveTo(-130,-792);k.bezierCurveTo(80,-780,260,-660,375,-510);});
    _line(c,10,H.line,k=>{k.moveTo(-5,-828);k.bezierCurveTo(190,-790,350,-660,432,-480);});
  } else if(type==='fringe'){            // messy forward fringe — not in the references, same construction
    c.beginPath();c.moveTo(-505,-160);c.bezierCurveTo(-560,-610,-320,-852,10,-852);c.bezierCurveTo(330,-852,560,-600,507,-165);
    c.lineTo(448,-330);c.lineTo(372,-425);c.lineTo(322,-352);c.lineTo(215,-462);c.lineTo(150,-372);c.lineTo(25,-478);c.lineTo(-60,-378);
    c.lineTo(-170,-470);c.lineTo(-262,-352);c.lineTo(-345,-440);c.lineTo(-440,-300);c.closePath();st();
    for(const p of [[40,-790,-150,-690,-190,-540],[90,-790,60,-660,35,-550],[150,-780,270,-680,230,-530],[210,-760,400,-640,395,-500],[-60,-790,-330,-690,-350,-515]])
      _line(c,10,H.line,k=>{k.moveTo(p[0],p[1]);k.quadraticCurveTo(p[2],p[3],p[4],p[5]);});
  } else if(type==='curly'){             // cloud of curls — not in the references, same construction
    const pts=[[-520,-120],[-575,-300],[-540,-470],[-455,-640],[-310,-775],[-130,-850],[60,-862],[245,-815],[400,-705],[510,-550],[568,-370],[560,-200],[505,-105]];
    c.beginPath();c.moveTo(...pts[0]);
    for(let i=1;i<pts.length;i++){const a=pts[i-1],b=pts[i],mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1];c.quadraticCurveTo(mx+dy*.62,my-dx*.62,b[0],b[1]);}
    const inn=[[430,-330],[330,-445],[180,-505],[20,-520],[-140,-500],[-300,-430],[-420,-320],[-520,-120]];let q=pts[pts.length-1];
    for(const b of inn){const mx=(q[0]+b[0])/2,my=(q[1]+b[1])/2,dx=b[0]-q[0],dy=b[1]-q[1];c.quadraticCurveTo(mx-dy*.45,my+dx*.45,b[0],b[1]);q=b;}
    c.closePath();st();
    for(const [x,y,a] of [[-380,-540,1],[-230,-660,2],[-40,-730,2.4],[150,-690,3],[320,-590,3.5],[440,-430,4],[60,-600,2.6],[-150,-580,2]])
      _line(c,10,H.line,k=>k.arc(x,y,42,a,a+3.4));
  } else if(type==='long'){ _parted(c,H,582,-912,535,150);
  } else if(type==='bun'){
    c.beginPath();c.moveTo(-212,-850);c.bezierCurveTo(-240,-1030,-130,-1106,5,-1106);c.bezierCurveTo(145,-1106,250,-1030,222,-850);c.closePath();st();
    _parted(c,H,540,-886,525,150);
  } else if(type==='bald'){              // grey temples only
    for(const s of [-1,1]){c.beginPath();c.moveTo(s*474,-405);c.lineTo(s*424,-300);c.lineTo(s*474,-112);c.lineTo(s*500,-150);c.closePath();
      c.fillStyle=H.fill;c.fill();c.lineWidth=20;c.strokeStyle=INK;c.lineJoin='round';c.stroke();}
  }
}
function _beanie(c,col){
  const dome=()=>{c.beginPath();c.moveTo(-520,-440);c.bezierCurveTo(-520,-800,-280,-985,0,-985);c.bezierCurveTo(280,-985,520,-800,520,-440);c.quadraticCurveTo(0,-640,-520,-440);c.closePath();};dome();
  c.fillStyle=col;c.fill();c.save();c.clip();_poly(c,[[140,-1000],[250,-560],[560,-430],[560,-1000]],'rgba(20,8,20,.32)');c.restore();
  dome();c.lineWidth=32;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  c.beginPath();c.moveTo(-540,-430);c.quadraticCurveTo(0,-640,540,-430);c.lineTo(526,-300);c.quadraticCurveTo(0,-500,-526,-300);c.closePath();
  c.fillStyle=_shade(col,.78);c.fill();c.stroke();
  for(let i=-4;i<=4;i++)_line(c,10,INK,k=>{const x=i*108,y=-535+x*x*.00036;k.moveTo(x,y+22);k.lineTo(x*.985,y+82);});
}

/* ---------- body ---------- */
/* clothes:{type:'collar'|'crew'|'jacket', color, trim, stripe} NB = neckline y, k = width */
function _body(c,NB,k,cl,nw){
  const B=NB+2600, path=()=>{c.beginPath();c.moveTo(-nw-35,NB-30);
    c.bezierCurveTo(-430*k,NB+70,-560*k,NB+420,-600*k,NB+640);c.bezierCurveTo(-640*k,NB+950,-690*k,NB+1500,-705*k,B);
    c.lineTo(705*k,B);c.bezierCurveTo(690*k,NB+1500,640*k,NB+950,600*k,NB+640);
    c.bezierCurveTo(560*k,NB+420,430*k,NB+70,nw+35,NB-30);c.quadraticCurveTo(0,NB+85,-nw-35,NB-30);c.closePath();};
  path();c.fillStyle=cl.color;c.fill();c.lineWidth=30;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  c.save();path();c.clip();
  const lum=parseInt(cl.color.slice(1,3),16)*.3+parseInt(cl.color.slice(3,5),16)*.6+parseInt(cl.color.slice(5,7),16)*.1;
  const sh=cl.shade||(lum>200?'rgba(70,105,150,.24)':'rgba(12,2,14,.38)');   // white cloth gets a pale blue shadow
  _poly(c,[[205*k,NB-60],[385*k,NB+310],[250*k,NB+735],[380*k,NB+1150],[330*k,B],[900*k,B],[900*k,NB-60]],sh);
  if(cl.stripe)for(const y of [NB+590,NB+930,NB+1270]){c.beginPath();c.moveTo(-700*k,y-25);c.quadraticCurveTo(0,y+55,700*k,y-25);c.lineTo(700*k,y+55);c.quadraticCurveTo(0,y+135,-700*k,y+55);c.closePath();c.fillStyle=cl.stripe;c.fill();}
  c.restore();
  for(const p of [[-195,790,-175,1010],[-410,905,-380,1080],[25,985,35,1100]])_line(c,12,INK,q=>{q.moveTo(p[0]*k,NB+p[1]);q.lineTo(p[2]*k,NB+p[3]);});
  if(cl.type==='jacket'){_line(c,13,INK,q=>{q.moveTo(0,NB+120);q.lineTo(4,B);});
    for(let i=0;i<4;i++)for(const s of [-1,1])_line(c,26,_shade(cl.color,.6),q=>{q.moveTo(s*28,NB+300+i*340);q.lineTo(s*118,NB+300+i*340);});}
  if(cl.type==='crew'){_line(c,62,cl.trim||_shade(cl.color,.82),q=>{q.moveTo(-nw-42,NB-42);q.quadraticCurveTo(0,NB+118,nw+42,NB-42);});
    _line(c,20,INK,q=>{q.moveTo(-nw+4,NB-32);q.quadraticCurveTo(0,NB+68,nw-4,NB-32);});
  } else {
    _line(c,28,INK,q=>{q.moveTo(-nw,NB-26);q.quadraticCurveTo(0,NB+50,nw,NB-26);});
    const w=Math.max(0,nw-190)*.35;
    for(const s of [-1,1]){c.beginPath();c.moveTo(s*(225+w),NB-62);c.lineTo(s*(325+w),NB+75);c.lineTo(s*74,NB+292);c.lineTo(s*6,NB+172);c.closePath();
      c.fillStyle=cl.trim||'#d8d0c0';c.fill();c.lineWidth=26;c.strokeStyle=INK;c.lineJoin='round';c.stroke();}
  }
}

function _neck(c,jaw,nw,NB,skin){
  const t0=jaw-(nw>200?210:nw>172?120:80);
  c.beginPath();c.moveTo(-nw+4,t0);c.lineTo(-nw-8,NB+30);c.lineTo(nw+8,NB+30);c.lineTo(nw-4,t0);c.closePath();
  c.fillStyle=skin.base;c.fill();c.save();c.clip();
  _poly(c,[[-nw,t0],[-nw,jaw+108],[-20,jaw+225],[nw,jaw+350],[nw+20,t0]],skin.s3);c.restore();
  for(const s of [-1,1])_line(c,30,INK,k=>{k.moveTo(s*(nw-2),t0);k.lineTo(s*(nw+8),NB+10);});
  const q=nw/165;
  _line(c,13,INK2,k=>{k.moveTo(-70*q,jaw+188);k.lineTo(-34*q,NB-30);});
  _line(c,13,INK2,k=>{k.moveTo(66*q,jaw+252);k.lineTo(40*q,NB-30);});
}

/* =====================================================================================
 * drawFace(ctx, opts)
 *  x,y      canvas px of the point between the eyes          W   head width in px (close-up ≈ 645 @1080)
 *  tilt     head rotation in radians (body stays upright)     bob  head y offset in head units (breathing)
 *  age      'child'|'teen'|'adult'|'woman'|'old' or {jaw,neck,neckLen,body}
 *  skin     key of SKINS or a palette object                  hair  'buzz'|'swoop'|'fringe'|'curly'|'long'|'bun'|'bald'|'beanie'|'none'
 *  hairColor key of HAIRS or {fill,line}                      hat   beanie colour
 *  blink    0 open … 1 shut      wide  0.35 sleepy/crying, 0.68 normal (default), 1 terrified
 *  look     [x,y] each -1..1     iris  radius in head units (88 normal, 66 fear, 55 shock)
 *  mouth    'closed'|'smile'|'sad'|'talk'|'grin'|'cry'        open  0..1 (animate 0↔.6 to talk)
 *  brow     [inner,outer] offsets, + = down. worried [-45,-10], neutral [0,0], angry [110,-55]
 *  tears    0..1 stream length (<.2 = single bead)            sweat 0..5 beads
 *  bags     0..2 rows of under-eye wrinkles   wrinkles 0..3 forehead lines   hollow true = sunken cheeks
 *  stubble  true                  lashes true     moustache/beard HAIRS key   glasses 'round'|'sun'
 *  bloodshot true                 clothes {type:'collar'|'crew'|'jacket',color,trim,stripe} or null = head only
 * ===================================================================================== */
function drawFace(ctx,opts){
  const o=Object.assign({x:540,y:900,W:645,tilt:0,bob:0,age:'adult',skin:'wan',hair:'swoop',hairColor:'black',hat:'#7a3b34',blink:0,wide:.68,
    look:[0,0],iris:88,mouth:'closed',open:0,brow:[0,0],tears:0,sweat:0,bags:0,wrinkles:0,hollow:false,stubble:false,lashes:false,
    moustache:null,beard:null,glasses:null,bloodshot:false,clothes:{type:'collar',color:'#4c6049',trim:'#a79c8f'}},opts);
  const A=typeof o.age==='string'?AGES[o.age]:o.age, S=typeof o.skin==='string'?SKINS[o.skin]:o.skin, H=typeof o.hairColor==='string'?HAIRS[o.hairColor]:o.hairColor;
  const m=_stretch(A.jaw), jaw=A.jaw, NB=jaw+A.neckLen, c=ctx, old=o.age==='old';
  c.save();c.translate(o.x,o.y);c.scale(o.W/1000,o.W/1000);
  const head=f=>{c.save();c.translate(0,o.bob);c.rotate(o.tilt);f();c.restore();};
  if(o.clothes&&o.clothes.draw){_neck(c,jaw,A.neck,NB,S);o.clothes.draw(c,NB);}else if(o.clothes){_neck(c,jaw,A.neck,NB,S);_body(c,NB,A.body,o.clothes,A.neck);}
  head(()=>{
    _hairBack(c,o.hair,H);
    const ek=old?1.13:1.03;if(o.ears!==false){_ear(c,-1,S,ek);_ear(c,1,S,ek);}
    const top=o.hair==='bald'||o.hair==='none'?-745:-700;
    _headPath(c,m,top);c.fillStyle=S.base;c.fill();c.lineWidth=36;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
    // ---- light and shadow planes, clipped to the head
    c.save();_headPath(c,m,top);c.clip();
    const M=p=>p.map(q=>[q[0],m(q[1])]);
    _poly(c,[[-108,-548],[-148,-385],[-290,-322],[-456,-205],[-438,-330],[-452,-440],[-300,-512]],S.hi);
    _poly(c,M([[-478,154],[-318,214],[-206,350],[-335,384],[-560,366],[-560,120]]),S.hi);
    _poly(c,M([[-98,600],[72,591],[28,674],[-58,676]]),S.hi);
    _poly(c,[[385,-540],[292,-310],[402,-168],[402,164],[442,206],[560,300],[560,-560]],S.s1);
    _poly(c,[[418,-560],[402,-150],[440,-40],[443,92],[480,160],[560,200],[560,-560]],S.s3);
    _poly(c,M([[434,240],[372,306],[304,352],[226,480],[62,692],[560,720],[560,200]]),S.s1);
    if(o.hollow)for(const s of [-1,1])_poly(c,M([[s*445,262],[s*335,238],[s*234,332],[s*302,448],[s*420,380]]),S.s3);
    // ---- eye sockets
    for(const dx of [0,476]){
      c.beginPath();const X=x=>x+dx;
      c.moveTo(X(-42),-112);c.bezierCurveTo(X(-90),-185,X(-160),-217,X(-250),-217);
      c.bezierCurveTo(X(-395),-217,X(-462),-110,X(-461),0);c.bezierCurveTo(X(-460),150,X(-350),260,X(-225),260);
      c.bezierCurveTo(X(-150),260,X(-95),215,X(-48),155);c.closePath();c.fillStyle=S.s1;c.fill();}
    _poly(c,[[14,-70],[25,m(190)],[40,m(262)],[104,m(262)],[118,m(228)],[92,m(150)],[80,-60]],S.s1);
    c.beginPath();c.moveTo(-430,18);c.bezierCurveTo(-370,125,-300,146,-228,146);c.bezierCurveTo(-150,146,-90,112,-47,58);
    c.lineTo(-47,100);c.bezierCurveTo(-90,165,-150,193,-222,193);c.bezierCurveTo(-320,193,-400,120,-430,18);c.fillStyle=S.s2;c.fill();
    c.beginPath();c.moveTo(66,62);c.bezierCurveTo(115,125,170,143,236,143);c.bezierCurveTo(330,143,415,70,440,-30);
    c.bezierCurveTo(446,110,370,229,255,229);c.bezierCurveTo(170,229,105,185,96,155);c.closePath();c.fillStyle=S.s2;c.fill();
    // nose ridge
    _poly(c,[[-42,-122],[16,-118],[28,m(188)],[2,m(226)],[-45,m(200)]],S.hi);
    c.restore();
    // ---- features
    const op=o.wide*(1-o.blink), e={skin:S,open:op,look:o.look,irisR:o.iris,lashes:o.lashes,crease:true,bloodshot:o.bloodshot};
    if(o.wrinkles)for(let i=0;i<o.wrinkles;i++)_line(c,11,INK2,k=>{const y=-425-i*82,w=330-i*42;k.moveTo(-w,y+8);k.quadraticCurveTo(0,y-22,w,y+10);});
    _eye(c,0,e);_eye(c,460,e);
    const lift=-Math.max(0,o.wide-.68)*90;
    const bt=20+Math.max(0,o.wide-.68)*75;_brow(c,-1,o.brow[0]+lift,o.brow[1]+lift*.5,bt);_brow(c,1,o.brow[0]+lift,o.brow[1]+lift*.5,bt);
    if(o.brow[0]-o.brow[1]>140){_line(c,14,INK,k=>{k.moveTo(-34,-215);k.lineTo(-26,-140);});_line(c,14,INK,k=>{k.moveTo(46,-212);k.lineTo(38,-112);});}
    for(let i=0;i<o.bags;i++)for(const dx of [0,462])_line(c,12,INK2,k=>{const w=156-i*36,y=214+i*62;k.moveTo(-236-w+dx,y);k.quadraticCurveTo(-236+dx,y+108-i*26,-236+w+dx,y-3);});
    const ny=m(290)-290, grin=o.mouth==='grin', sm=grin||o.mouth==='smile';
    _nose(c,ny);
    for(const s of [-1,1])_line(c,12,INK2,k=>{ if(grin){k.moveTo(s*162,m(292));k.bezierCurveTo(s*250,m(340),s*322,m(385),s*333,m(470));}
      else if(sm){k.moveTo(s*140,m(266));k.bezierCurveTo(s*215,m(305),s*240,m(370),s*240,m(445));}
      else{k.moveTo(s*136,m(264));k.bezierCurveTo(s*195,m(300),s*210,m(340),s*210,m(490));} });
    c.save();c.translate(-3,m(455));_mouth(c,o.mouth,o.open,S);c.restore();
    const cy=m(558)+(o.mouth==='cry'||o.mouth==='talk'||grin?Math.max(0,o.open*70):0);
    const mb=m(455)+(grin?126+100*o.open:o.mouth==='cry'?82+90*o.open:o.mouth==='talk'?43+110*o.open:50);if(cy<jaw-45&&cy>mb+12)_line(c,14,INK2,k=>{k.moveTo(-74,cy-3);k.quadraticCurveTo(0,cy+18,68,cy-3);});
    if(o.stubble){c.save();_headPath(c,m,top);c.clip();const u=y=>m(100+(y-100)/1.322);
      for(const p of [[-325,575],[-195,605],[-275,690],[-212,710],[-137,758],[-8,755],[20,760],[38,772],[44,703],[-77,812],[-18,830],[90,820],[102,765],[158,738],[172,712],[222,682],[288,690],[158,812],[228,762],[218,580],[240,572],[266,570],[310,600],[334,585],[-98,838]])
        _line(c,9,INK,k=>{const s=p[0]<0?-1:1;k.moveTo(p[0]-s*4,u(p[1]));k.lineTo(p[0]+s*4,u(p[1])+31);});c.restore();}
    if(o.beard){const B=HAIRS[o.beard]||o.beard;c.beginPath();c.moveTo(-150,jaw-14);c.lineTo(145,jaw-14);c.lineTo(70,jaw+360);c.lineTo(8,jaw+165);c.lineTo(-62,jaw+385);c.closePath();
      c.fillStyle=B.fill;c.fill();c.lineWidth=22;c.strokeStyle=INK;c.lineJoin='round';c.stroke();}
    if(o.moustache){const B=HAIRS[o.moustache]||o.moustache,y=m(318);
      c.beginPath();c.moveTo(0,y+16);c.bezierCurveTo(-60,y-34,-190,y-24,-290,y+88);c.quadraticCurveTo(-380,y+190,-462,y+262);
      c.bezierCurveTo(-300,y+242,-120,y+210,0,y+100);c.bezierCurveTo(120,y+210,300,y+242,462,y+262);c.quadraticCurveTo(380,y+190,290,y+88);
      c.bezierCurveTo(190,y-24,60,y-34,0,y+16);c.closePath();c.fillStyle=B.fill;c.fill();c.lineWidth=23;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
      for(const s of [-1,1])_line(c,13,INK,k=>{k.moveTo(s*68,y+36);k.quadraticCurveTo(s*210,y+60,s*332,y+180);});}
    if(o.tears){const wb=28+85*Math.pow(op,.85);for(const x of [-240,222])_tear(c,x,wb+(o.tears<.2?30:12),o.tears<.2?0:Math.min(1,o.tears)*380);}
    if(o.hair==='beanie'){for(const s of [-1,1]){c.beginPath();c.moveTo(s*498,-420);c.lineTo(s*425,-330);c.lineTo(s*478,-120);c.lineTo(s*506,-160);c.closePath();c.fillStyle=H.fill;c.fill();c.lineWidth=18;c.strokeStyle=INK;c.stroke();}_beanie(c,o.hat);}
    else _hairFront(c,o.hair,H);
    if(o.front)o.front(c);
    [[338,-205],[42,-200],[372,-292],[98,-185],[214,205]].slice(0,o.sweat).forEach(p=>_drop(c,p[0],p[1],72));
    if(o.glasses){const sun=o.glasses==='sun',fr=sun?'#f2cf2c':INK;
      for(const s of [-1,1]){_line(c,24,INK,k=>{k.moveTo(s*452,-85);k.lineTo(s*(o.hair==='long'||o.hair==='bun'?472:545),-60);});}
      for(const s of [-1,1]){c.save();c.translate(-4,0);c.scale(s,1);c.beginPath();
        if(sun){c.moveTo(56,-120);c.bezierCurveTo(80,-215,400,-240,462,-140);c.bezierCurveTo(492,0,430,190,275,200);c.bezierCurveTo(130,205,52,40,56,-120);}
        else c.ellipse(238,-15,212,190,0,0,7);
        c.closePath();if(sun){c.fillStyle='#1c1e28';c.fill();}c.lineWidth=40;c.strokeStyle=fr;c.lineJoin='round';c.stroke();c.restore();
        if(sun){const b=s<0?-400:105;for(const g of [0,95])_line(c,26,'rgba(225,222,232,.62)',k=>{k.moveTo(b+g+50,-120+g*.02);k.lineTo(b+g-20,g?150:105);});}}
      _line(c,34,fr,k=>{k.moveTo(-62,-118);k.quadraticCurveTo(0,-150,56,-118);});}
  });
  c.restore();
}

/* ---------- hands ---------- */
/* Own unit: palm ≈ 590 wide. scale = canvas px per 1000 hand units; matching a head of W px: scale = W*0.60.
 * Origin = palm centre, fingers up; rot in radians. flip = mirror (thumb on the right).
 * pose 'open' | 'grip' (short fingers wrapped over an object) | 'point' | 'fist'
 * arm  length of forearm in hand units (0 = none); sleeve {color,at} at = distance from the palm centre. */
function drawHand(ctx,opts){
  const o=Object.assign({x:540,y:1500,scale:390,rot:0,flip:false,pose:'open',skin:'wan',arm:1200,sleeve:null,nails:true,spread:1},opts);
  const S=typeof o.skin==='string'?SKINS[o.skin]:o.skin,c=ctx;
  c.save();c.translate(o.x,o.y);c.rotate(o.rot);c.scale(o.scale/1000*(o.flip?-1:1),o.scale/1000);
  const LW=38;
  if(o.arm){
    const L=o.arm;
    c.beginPath();c.moveTo(-150,220);c.lineTo(-115,L);c.lineTo(300,L);c.lineTo(272,180);c.closePath();c.fillStyle=S.base;c.fill();
    c.save();c.clip();_poly(c,[[205,160],[212,520],[262,L+10],[320,L+10],[320,160]],S.s1);c.restore();
    _line(c,LW,INK,k=>{k.moveTo(-150,220);k.lineTo(-115,L);k.moveTo(272,180);k.lineTo(300,L);});
    if(o.sleeve){const a=o.sleeve.at,E=L+500,sl=()=>{c.beginPath();c.moveTo(-205,a-20);c.quadraticCurveTo(80,a+75,372,a-20);c.lineTo(420,E);c.lineTo(-245,E);c.closePath();};sl();
      c.fillStyle=o.sleeve.color;c.fill();c.save();c.clip();_poly(c,[[290,a-60],[250,a+400],[330,E],[520,E],[520,a-60]],'rgba(12,2,14,.36)');c.restore();
      sl();c.lineWidth=LW;c.strokeStyle=INK;c.lineJoin='round';c.stroke();}
  }
  // fingers: [baseX, tipX, tipY, width, shaded]
  const F={open:[[-195,-232,-690,132,0],[-48,-52,-790,146,0],[128,146,-752,140,1],[270,322,-632,122,1]],
    grip:[[-195,-218,-470,136,0],[-48,-52,-560,146,0],[128,140,-540,142,1],[272,300,-450,126,1]],
    point:[[-190,-215,-1000,142,0],[-30,-28,-430,138,0],[128,140,-450,136,1],[262,290,-405,122,1]],
    fist:[[-190,-198,-420,142,0],[-35,-36,-455,142,0],[122,132,-445,138,1],[262,284,-400,122,1]]}[o.pose];
  for(const f of F){const [bx,tx0,ty,w,sh]=f,tx=bx+(tx0-bx)*o.spread;
    const by=-220,an=Math.atan2(ty-by,tx-bx)+Math.PI/2,len=Math.hypot(tx-bx,ty-by);
    c.save();c.translate(bx,by);c.rotate(an);c.beginPath();c.moveTo(-w/2,0);c.lineTo(-w/2,-len);c.arc(0,-len,w/2,Math.PI,0);c.lineTo(w/2,0);
    c.fillStyle=sh?S.s1:S.base;c.fill();c.lineWidth=LW;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
    if(o.nails&&(o.pose==='open'||o.pose==='grip'||f===F[0]&&o.pose==='point')){
      c.beginPath();c.moveTo(-32,-len+42);c.lineTo(-34,-len-6);c.quadraticCurveTo(-28,-len-38,0,-len-44);c.quadraticCurveTo(28,-len-38,34,-len-6);c.lineTo(32,-len+42);c.closePath();
      c.fillStyle=sh?_mix(S.hi,S.base,.5):_mix(S.hi,S.base,.35);c.fill();c.lineWidth=13;c.strokeStyle=INK2;c.stroke();}
    c.restore();}
  // palm
  const palm=()=>{c.beginPath();c.moveTo(-256,-262);c.quadraticCurveTo(40,-410,334,-282);c.bezierCurveTo(362,-80,352,150,252,262);
    c.bezierCurveTo(170,372,-20,368,-120,250);c.bezierCurveTo(-240,110,-270,-60,-256,-262);c.closePath();};
  palm();c.fillStyle=S.base;c.fill();c.lineWidth=LW;c.strokeStyle=INK;c.lineJoin='round';c.stroke();
  c.save();palm();c.clip();_poly(c,[[215,-62],[246,60],[256,300],[420,300],[420,-70]],S.s1);c.restore();
  _line(c,16,INK2,k=>{k.moveTo(-148,-54);k.quadraticCurveTo(50,-108,242,-40);});
  for(const p of [[-98,-168,-92,-95],[38,-188,38,-122],[176,-178,172,-104]])_line(c,16,INK2,k=>{k.moveTo(p[0],p[1]);k.lineTo(p[2],p[3]);});
  // thumb: a banana laid over the palm
  const thumb=k=>{k.moveTo(-430,-385);k.bezierCurveTo(-425,-160,-330,0,-190,95);};
  _line(c,146+LW,INK,thumb);_line(c,146-LW*.2,S.base,thumb);
  c.restore();
}
function _mix(a,b,t){const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),x=p(a),y=p(b);return '#'+x.map((v,i)=>Math.round(_lerp(v,y[i],t)).toString(16).padStart(2,'0')).join('');}

/* Straight or bent arm: shoulder → (elbow) → hand. Coordinates in canvas px.
 * {from:[x,y], to:[x,y], W head px, skin, sleeve colour, sleeveFrac 0..1, pose, flip} */
function drawArm(ctx,opts){
  const o=Object.assign({from:[800,1700],to:[800,1200],W:480,skin:'wan',sleeve:null,sleeveFrac:.5,pose:'open',flip:false},opts);
  const sc=o.W*.6,dx=o.to[0]-o.from[0],dy=o.to[1]-o.from[1],L=Math.hypot(dx,dy)/sc*1000;
  drawHand(ctx,{x:o.to[0],y:o.to[1],scale:sc,rot:Math.atan2(dy,dx)+Math.PI/2,flip:o.flip,pose:o.pose,skin:o.skin,arm:L,
    sleeve:o.sleeve?{color:o.sleeve,at:Math.max(420,L*(1-o.sleeveFrac))}:null});
}

/* ---------- full figures ---------- */
/* Black figure. x,y = centre of head (eye line). eyes: null | '#fff' | '#ff3b2a'. arms bow out; long coat; two leg slabs. */
function drawSilhouette(ctx,opts){
  const o=Object.assign({x:540,y:600,W:180,color:'#120d12',eyes:null,alpha:1,look:[0,0],hat:null},opts),c=ctx;
  c.save();c.globalAlpha=o.alpha;c.translate(o.x,o.y);c.scale(o.W/1000,o.W/1000);c.fillStyle=o.color;
  c.beginPath();c.moveTo(0,-525);c.bezierCurveTo(330,-525,510,-250,500,30);c.bezierCurveTo(490,420,300,830,0,840);c.bezierCurveTo(-300,830,-510,420,-520,30);c.bezierCurveTo(-520,-250,-330,-525,0,-525);c.fill();
  c.fillRect(-195,760,385,260);
  c.beginPath();c.moveTo(-420,920);c.lineTo(420,920);c.bezierCurveTo(760,1160,880,1900,920,3640);c.quadraticCurveTo(0,3880,-930,3660);c.bezierCurveTo(-880,1900,-760,1160,-420,920);c.fill();
  for(const s of [-1,1]){_line(c,285,o.color,k=>{k.moveTo(s*822,1325);k.bezierCurveTo(s*960,1900,s*1035,2600,s*995,3255);});}
  c.fillRect(-470,3500,448,1950);c.fillRect(8,3500,448,1950);
  if(o.eyes)for(const s of [-1,1]){c.save();c.translate(s*165,-10);c.beginPath();c.moveTo(-105,0);c.quadraticCurveTo(0,-72,105,0);c.quadraticCurveTo(0,72,-105,0);c.fillStyle=o.eyes;c.fill();
    if(o.eyes==='#fff'){c.beginPath();c.arc(o.look[0]*50,0,28,0,7);c.fillStyle=o.color;c.fill();}c.restore();}
  c.restore();
}
/* Back view. x,y = middle of the head, W head px. step -1..1 = walk phase. */
function drawBack(ctx,opts){
  const o=Object.assign({x:540,y:900,W:300,skin:'wan',hair:'short',hairColor:'black',coat:'#c8604a',trousers:'#3a3638',step:.5,length:1},opts),c=ctx;
  const S=SKINS[o.skin]||o.skin,H=HAIRS[o.hairColor]||o.hairColor,LW=34,long=o.hair==='long';
  const st=(f)=>{c.fillStyle=f;c.fill();c.lineWidth=LW;c.strokeStyle=INK;c.lineJoin='round';c.stroke();};
  c.save();c.translate(o.x,o.y);c.scale(o.W/1000,o.W/1000);
  for(const [s,x] of [[-1,-355],[1,45]]){const e=(s*o.step>0?120:0)*Math.abs(o.step);
    c.beginPath();c.rect(x,1800,300,1000-e*1.6);st(o.trousers);c.beginPath();c.rect(x-8,2790-e*1.6,316,150);st('#1d181b');}
  if(!o.noArms)for(const s of [-1,1]){c.beginPath();c.ellipse(s*545,1690,85,95,0,0,7);st(s<0?S.base:S.s1);
    c.beginPath();c.moveTo(s*380,820);c.bezierCurveTo(s*600,950,s*640,1350,s*610,1640);c.lineTo(s*470,1640);c.closePath();st(s<0?o.coat:_shade(o.coat,.68));}
  c.beginPath();c.rect(-150,500,300,320);st(S.s1);
  c.beginPath();c.moveTo(-200,740);c.bezierCurveTo(-420,770,-480,1000,-490,1300);c.lineTo(-510,1880);c.quadraticCurveTo(0,1980,510,1880);c.lineTo(490,1300);c.bezierCurveTo(480,1000,420,770,200,740);c.closePath();
  st(o.coat);c.save();c.clip();_poly(c,[[240,700],[300,1330],[190,1990],[560,1990],[560,700]],'rgba(12,2,14,.36)');c.restore();
  _line(c,18,INK,k=>{k.moveTo(-190,1080);k.lineTo(-215,1430);k.moveTo(40,1160);k.lineTo(48,1600);});
  for(const s of [-1,1]){c.beginPath();c.ellipse(s*520,120,100,190,s*.08,0,7);st(s<0?S.base:S.s1);}
  if(long){c.beginPath();c.moveTo(-490,0);c.bezierCurveTo(-500,-400,-280,-600,0,-600);c.bezierCurveTo(280,-600,500,-400,490,0);c.lineTo(490,560);c.quadraticCurveTo(480,900,420,1130);
      c.lineTo(230,1030);c.lineTo(60,1160);c.lineTo(-150,1020);c.lineTo(-340,1150);c.quadraticCurveTo(-480,960,-490,560);c.closePath();st(H.fill);}
  else {c.beginPath();c.moveTo(-500,20);c.bezierCurveTo(-500,-380,-290,-590,0,-590);c.bezierCurveTo(290,-590,500,-380,500,20);c.bezierCurveTo(480,330,320,560,0,570);c.bezierCurveTo(-320,560,-480,330,-500,20);c.closePath();st(S.base);
    c.beginPath();c.moveTo(-500,20);c.bezierCurveTo(-500,-380,-290,-590,0,-590);c.bezierCurveTo(290,-590,500,-380,500,20);c.quadraticCurveTo(470,180,410,250);c.quadraticCurveTo(0,330,-410,250);c.quadraticCurveTo(-470,180,-500,20);c.closePath();st(H.fill);}
  let r=11;const rnd=()=>(r=(r*16807)%2147483647)/2147483647;
  for(let i=0;i<20;i++){const x=(i<7?-330:100)+rnd()*(i<7?180:260),y=(long?-420:-420)+rnd()*(long?1150:520);_line(c,14,_mix(H.fill,'#f4eee6',.4),k=>{k.moveTo(x+12,y);k.lineTo(x-10,y+100);});}
  c.restore();
}

/* Final look over a finished 1080x1920 frame. strength 1 = dark scenes, .5 = sunny scenes. */
function finishFrame(ctx,w,h,opts){
  const o=Object.assign({vignette:1,grain:.012,seed:1,light:null},opts),c=ctx,k=w/1080;
  c.save();
  if(o.light){const g=c.createRadialGradient(o.light.x,o.light.y,0,o.light.x,o.light.y,o.light.r);g.addColorStop(0,o.light.color);g.addColorStop(1,'rgba(0,0,0,0)');c.globalCompositeOperation='soft-light';c.fillStyle=g;c.fillRect(0,0,w,h);}
  c.globalCompositeOperation='multiply';
  const g=c.createRadialGradient(w/2,820*k,0,w/2,820*k,1280*k);
  for(const [t,a] of [[0,0],[.42,0],[.62,.14],[.78,.42],[.96,.8],[1,.84]]){g.addColorStop(t,`rgba(10,6,12,${a*o.vignette})`);}
  c.fillStyle=g;c.fillRect(0,0,w,h);c.restore();
  if(o.grain){const n=document.createElement('canvas');n.width=n.height=256;const q=n.getContext('2d'),d=q.createImageData(256,256);let r=o.seed*9301+49297;
    for(let i=0;i<d.data.length;i+=4){r=(r*16807)%2147483647;const v=r%256;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255;}q.putImageData(d,0,0);
    c.save();c.globalAlpha=o.grain*2.5;c.globalCompositeOperation='overlay';c.fillStyle=c.createPattern(n,'repeat');c.fillRect(0,0,w,h);c.restore();}
}
if(typeof module!=='undefined'&&module.exports)module.exports={drawFace,drawHand,drawArm,drawSilhouette,drawBack,finishFrame,SKINS,HAIRS,AGES};
