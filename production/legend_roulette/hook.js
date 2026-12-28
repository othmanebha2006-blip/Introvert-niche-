// hook.js : spin machine timing, reveal (0-6.25). RED by the user's request. Every table below is measured from the reference at 24 fps
import {buildReel,buildLogo,closeWall,SP,U,FL} from './reel.js';import {REEL as RL} from './cast_reel.js';import {DRAKE_HOOK} from './cast_rap.js';
import {S,cam,key,hemi,rim,D,ch,P,V,T,G,add,inst,mat,rng,bake,setLow,ctex,plane,ADD,PI,TAU,sin,cl,lerp,ss,out,env,talk,blink,flat,grd,floorT,floor,C,put,HIPS,SIT,idle,LET,light,hug,hide,sets,M4} from './core.js';
const REEL=RL.map(r=>r[0]=='DRAKE'&&DRAKE_HOOK?[r[0],DRAKE_HOOK,r[2]]:r);
export const K={fast:2.6,fake:3.67,slip:4.02,stop:4.58,name:4.58,close:5.12,end:6.25},HERO=REEL.findIndex(r=>r[0]=='DRAKE');const NP=REEL.length;export let reel,pods,front,logo;let wall,veil;const BG=[[0,'#1c0205'],[.06,'#290308'],[.1,'#350509'],[.2,'#54080e'],[.24,'#5c0910'],[.3,'#5e0910'],[.45,'#40080c'],[.8,'#160204'],[1,'#0a0102']],bgs=[];
// the backdrop gets a little brighter while the rays come on (9 steps)
const bgAt=i=>bgs[i]??=grd(BG.map(([p,c])=>[p,'#'+new T.Color(c).multiplyScalar(1+i*.09).getHexString()]));
// booths scrolled per frame in px/288, frames 1..88 (constant slow-down, stops on the booth after Drake)
const V24=[175,174,172,171,169,168,166,165,163,162,161,159,157,156,154,153,151,150,148,147,145,143,141,140,139,137,135,134,132,131,129,127,126,124,122,121,119,117,115,114,112,110,109,107,105,103,102,99,98,96,94,92,90,89,86,85,83,81,79,77,75,73,71,68,67,64,62,60,58,55,53,51,49,46,43,41,38,36,33,30,27,24,21,18,14,9,4,0];
const SUM=[-V24.reduce((a,b)=>a+b)/288];for(const v of V24)SUM.push(SUM.at(-1)+v/288);
// absolute check on the name plates: whole-pixel steps lose 29 px towards frame 0
for(let i=0;i<68;i++)SUM[i]-=29/288*(1-i/68)**1.15;
// smooth table lookup, x increasing (Catmull-Rom on uneven keys)
const tab=a=>f=>{let i=0;while(i<a.length-2&&f>a[i+1][0])i++;const[p,q]=[a[i],a[i+1]],h=q[0]-p[0],u=cl((f-p[0])/h),m=j=>{const x=a[Math.max(0,j-1)],y=a[Math.min(a.length-1,j+1)],s0=(a[j][1]-x[1])*(y[1]-a[j][1]);return s0<=0?0:(y[1]-x[1])/(y[0]-x[0])},u2=u*u,u3=u2*u;return p[1]*(2*u3-3*u2+1)+h*m(i)*(u3-2*u2+u)+q[1]*(3*u2-2*u3)+h*m(i+1)*(u3-u2)};
const SLIP=tab([[96,0],[97,.012],[98,.053],[99,.115],[100,.2],[101,.295],[102,.392],[103,.497],[104,.61],[105,.71],[106,.8],[107,.88],[108,.94],[109,.985],[110,1]]);
const ZK=tab([[93,1],[94,1.006],[96,1.024],[98,1.046],[100,1.066],[102,1.078],[104,1.082],[106,1.094],[107,1.112],[108,1.132],[109,1.156],[110,1.184],[111,1.215],[112,1.246],[113,1.279],[114,1.309],[115,1.338],[116,1.366],[117,1.392],[118,1.412],[119,1.43],[120,1.438],[121,1.443],[122,1.445],[123,1.53],[124,1.68],[125,1.89],[126,2.1],[127,2.34],[128,2.585],[129,2.86],[130,2.99],[133,3.02],[140,3.0],[142,3.0],[145,3.06],[148,3.18],[150,3.23]]);
const FY=tab([[93,790],[94,791.8],[96,795.4],[98,799.8],[100,804],[102,806.7],[104,807.4],[106,810.6],[107,814],[108,818.7],[109,824],[110,829.4],[111,836],[112,843],[113,850],[114,856.3],[115,862.6],[116,868.6],[117,874],[118,878.6],[119,882],[120,884],[122,885],[123,898],[124,941],[125,1008],[126,1068],[127,1117],[128,1208],[129,1301],[130,1348],[133,1374],[141,1368],[144,1383],[146,1389],[148,1408],[150,1417]]);
const CX=tab([[108,0],[118,.008],[122,.008],[129,-.007],[150,-.007]]);
const scroll=f=>{const i=Math.min(87,f|0);return HERO+1+(f>=88?-SLIP(f):lerp(SUM[i],SUM[i+1],f-i))};
export function hook(){({reel,pods,front}=buildReel(S,REEL));logo=buildLogo('Rapper');wall=plane(reel,1,1,closeWall(),0,0,-.55,{depthTest:true});wall.renderOrder=-1;wall.visible=false;const H=pods[HERO].ch.H;H.scale.set(.905,.945,.92);for(const k of['hL','hR'])for(const m of pods[HERO].ch.L[k].children)if(m.geometry.type=='CylinderGeometry')m.scale.set(.7,.85,.7);pods[HERO].ch.up.children[1].scale.x=.955;veil=plane(reel,1,1,null,0,0,0,{color:'#0a070b',depthTest:false,...ADD});veil.renderOrder=40;veil.visible=false}
// the people here have longer legs than the rig default: lift the body and stretch the legs after posing
const HT=.8,legs=(c,bob=0)=>{const h=c.up.position.y-bob,d=HT-h;if(h>.77||d<=0)return;const r=(HT-.13)/(h-.13);c.up.position.y+=d;for(const k of['lL','lR'])for(const m of c.L[k]){m.position.y=.13+(m.position.y-.13)*r;const w=c.L[k].indexOf(m)?1.33:1.08;m.scale.set(w,r,w)}};
const shoes=c=>{for(const k of['fL','fR']){const f=c.L[k];f.scale.set(.86,.82,.9);f.position.y-=.022}};
export const CS=.87;const CK=new T.Color('#fff6ff'),CH=new T.Color('#f4e0ff'),CG=new T.Color('#7a4a68');
// Drake after the stop: head turn/roll, hands, mouth and wink per reference frame
const HZ=tab([[0,-.1],[30,-.1],[72,-.05],[90,-.1],[108,-.05],[112,-.11],[116,-.17],[118,-.19],[122,-.18],[124,0],[126,.1],[128,.29],[130,.36],[134,.36],[140,.28],[144,.3],[147,.3],[150,.29]]),HY=tab([[0,.1],[108,.04],[114,.12],[118,.33],[122,.3],[124,0],[127,.08],[130,.09],[140,.1],[147,.11]]),HX=tab([[108,0],[118,.0],[124,0],[130,-.08],[140,-.1],[150,-.1]]),HOX=tab([[108,0],[118,.015],[122,.015],[127,.035],[130,.05],[134,.055],[140,.04],[148,.028],[150,.028]]),HOY=tab([[108,-.02],[140,-.024],[150,-.034]]),BOB=tab([[124,0],[129,-.05],[131,-.05],[140,-.008],[145,-.02],[149,-.042],[150,-.042]]),HA=tab([[108,.47],[121,.47],[123,.47],[126,.4],[128,.33],[130,.33],[140,.31],[145,.33],[149,.36],[150,.36]]),HB=tab([[108,.02],[121,.02],[123,.2],[124,.27],[125,.4],[126,.5],[127,.64],[128,.83],[130,.915],[140,.85],[144,.87],[149,.92],[150,.92]]),HC=tab([[108,.06],[121,.06],[123,.36],[125,.42],[130,.4],[150,.4]]),LX=tab([[0,.1],[108,.08],[113,.15],[118,.38],[122,.36],[124,.05],[128,-.05],[142,-.05],[145,.22],[150,.25]]);
export function drawReel(t){const f=Math.max(0,t*24);S.background=bgAt(Math.round(8*ss(105,115,f)));light('#ffffff',4.9,[-7.2,5.2,5.6],'#eaf0ff','#40424e',.62,'#f4f6ff',.35);rim.position.set(5,3,-4);Object.assign(key.shadow.camera,{left:-2.6,right:2.6,top:3,bottom:-2.6});S.environmentIntensity=.33;{const c=ss(124,128,f);if(c>0){key.intensity=4.9-1.6*c;key.position.set(lerp(-7.2,-4.6,c),5.2,lerp(5.6,8,c));key.color.lerp(CK,c);hemi.color.lerp(CH,c);hemi.groundColor.lerp(CG,c);hemi.intensity=lerp(.62,1.32,c)}}
 const s=scroll(f),k=ZK(f),fy=FY(f),won=ss(106,113,f),near=k>1.8,cw=ss(125,129,f);
 for(const p of pods){const o=((p.i-s)%NP+NP*8.5)%NP-NP/2,a=Math.abs(o);p.g.position.x=o*SP;p.g.visible=a<1.75;if(!p.g.visible)continue;const me=p.i==HERO;
  p.dim.material.opacity=Math.max(.34*ss(.28,.85,a),me?0:won*.92);p.arc.material.opacity=.95+.05*sin(t*22);
  p.pm.material.opacity=1-ss(107.2,110,f);p.pm.visible=f<110;
  p.ov[0].material.opacity=me?1-ss(127,129,f):1;p.arc.visible=p.deck.visible=k<2.4;p.mic.visible=!me||f<127.5;
  p.ch.root.scale.setScalar(p.o.scale||CS);p.ch.root.rotation.y=p.o.ry??-.06;if(me)p.ch.root.position.x=-.017*ss(108,118,f);
  if(!me){const{scale,ry,...q}=p.o;p.ch.pose({hL:[.48,.02,.06],hR:[-.48,.02,.06],...(p.o.pose||q)});legs(p.ch);shoes(p.ch)}}
 {const h=pods[HERO].ch,w=f>=127.5&&f<143.5,b=f>143.5?.012*sin((f-144)*.4):0,x=HA(f),y=HB(f),zz=HC(f),up=ss(121,125,f),pl=[lerp(.7,.28,up),lerp(-.5,-1,up),lerp(-.6,-.15,up)];
  h.pose({...(REEL[HERO][2]?.pose||REEL[HERO][2]||{}),headOff:[HOX(f),HOY(f),0],hL:[x+.035*up,y,zz],hR:[-x+.035*up,y,zz],pL:pl,pR:[-pl[0],pl[1],pl[2]],head:[HX(f),HY(f),HZ(f)],tilt:HZ(f)*.1*up,bob:b+BOB(f),look:[LX(f),0],wink:w?'L':0,thumb:1.45,brow:[.4,lerp(.3,-.3,ss(124,129,f))],browUp:[f>143?.2:-.1,f>127?.5:.1],...(f<121?{mouth:'smirk',mouthX:.03,mouthW:1.25}:f<126?{mouth:'open',open:.4}:f<143.5?{mouth:'o',mouthW:.92,mouthY:.065,open:f<142?.68:.95,mouthX:.012}:{mouth:'open',open:.3,mouthW:.86,mouthX:.01,mouthY:.02})});for(const e of h.H.children)if(e.isGroup&&Math.abs(Math.abs(e.position.x)-.23)<.01&&e.children.some(c=>c.isGroup)){e.scale.x=.95;e.scale.y*=.9}legs(h,b+BOB(f));shoes(h)}
 reel.userData.spk.offset.y=-t*.022;
 const d=25.64/k,cy=(fy-512)*U/k,cx=CX(f);C(cx,cy,d,cx,cy,0,14.7);
 wall.visible=cw>0;if(cw>0){const q=(d+.55)/25.64*1024*U;wall.scale.set(q*.5625*1.02,q*1.02,1);wall.position.set(cx,cy,-.55);wall.material.opacity=cw}
 veil.visible=cw>0;if(cw>0){veil.scale.set(U*600*1.1/k,U*1060*1.1/k,1);veil.position.set(cx,cy,0);veil.material.opacity=cw}
 D.logo=1;D.tri=1-ss(107,110,f);D.rays=ss(95,113,f);if(f>=124.5)D.hearts=(f-124.5)/24;D.flash=f<121?0:tabF(f)}
const tabF=tab([[121,.06],[122,.42],[122.75,.46],[123,.93],[124,.86],[124.85,.73],[125.1,.44],[126,.18],[127,.1],[128,.03],[129,0]]);
