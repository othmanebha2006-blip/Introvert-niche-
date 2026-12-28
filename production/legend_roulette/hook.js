// hook.js : spin machine timing, reveal (0-6.25). RED by the user's request. Every table below is measured from the reference at 24 fps
import {buildReel,buildLogo,closeWall,SP,U,FL} from './reel.js';import {REEL as RL} from './cast_reel.js';import {DRAKE_HOOK} from './cast_rap.js';
import {S,cam,key,hemi,rim,D,ch,P,V,T,G,add,inst,mat,rng,bake,setLow,ctex,plane,ADD,PI,TAU,sin,cl,lerp,ss,out,env,talk,blink,flat,grd,floorT,floor,C,put,HIPS,SIT,idle,LET,light,hug,hide,sets,M4} from './core.js';
const REEL=RL.map(r=>r[0]=='DRAKE'&&DRAKE_HOOK?[r[0],DRAKE_HOOK,r[2]]:r);
export const K={fast:2.6,fake:3.67,slip:4.02,stop:4.58,name:4.58,close:5.12,end:6.25},HERO=REEL.findIndex(r=>r[0]=='DRAKE');const NP=REEL.length;export let reel,pods,front,logo;let wall,bg;
// booths scrolled per frame in px/288, frames 1..88 (constant slow-down, stops on the booth after Drake)
const V24=[175,174,172,171,169,168,166,165,163,162,161,159,157,156,154,153,151,150,148,147,145,143,141,140,139,137,135,134,132,131,129,127,126,124,122,121,119,117,115,114,112,110,109,107,105,103,102,99,98,96,94,92,90,89,86,85,83,81,79,77,75,73,71,68,67,64,62,60,58,55,53,51,49,46,43,41,38,36,33,30,27,24,21,18,14,9,4,0];
const SUM=[-V24.reduce((a,b)=>a+b)/288];for(const v of V24)SUM.push(SUM.at(-1)+v/288);
// absolute check on the name plates: whole-pixel steps lose 29 px towards frame 0
for(let i=0;i<68;i++)SUM[i]-=29/288*(1-i/68)**1.15;
// smooth table lookup, x increasing (Catmull-Rom on uneven keys)
const tab=a=>f=>{let i=0;while(i<a.length-2&&f>a[i+1][0])i++;const[p,q]=[a[i],a[i+1]],h=q[0]-p[0],u=cl((f-p[0])/h),m=j=>{const x=a[Math.max(0,j-1)],y=a[Math.min(a.length-1,j+1)],s0=(a[j][1]-x[1])*(y[1]-a[j][1]);return s0<=0?0:(y[1]-x[1])/(y[0]-x[0])},u2=u*u,u3=u2*u;return p[1]*(2*u3-3*u2+1)+h*m(i)*(u3-2*u2+u)+q[1]*(3*u2-2*u3)+h*m(i+1)*(u3-u2)};
const SLIP=tab([[96,0],[97,.012],[98,.053],[99,.115],[100,.2],[101,.295],[102,.392],[103,.497],[104,.61],[105,.71],[106,.8],[107,.88],[108,.94],[109,.985],[110,1]]);
const ZK=tab([[94,1],[95,1.008],[96,1.02],[97,1.032],[98,1.044],[100,1.064],[102,1.076],[104,1.086],[106,1.1],[107,1.115],[108,1.135],[109,1.157],[110,1.182],[112,1.236],[115,1.33],[116,1.358],[117,1.385],[118,1.405],[119,1.42],[120,1.43],[122,1.436],[123,1.53],[124,1.68],[125,1.89],[126,2.1],[127,2.42],[128,2.72],[129,2.95],[130,3.04],[133,3.05],[140,3.0],[142,3.0],[145,3.06],[148,3.18],[150,3.23]]);
const FY=tab([[94,790],[118,875],[122,881.5],[123,896],[124,941],[125,1008],[126,1068],[127,1150],[128,1260],[129,1340],[130,1367],[133,1386],[141,1371],[144,1383],[146,1389],[148,1408],[150,1417]]);
const CX=tab([[122,0],[129,-.022],[150,-.022]]);
const scroll=f=>{const i=Math.min(87,f|0);return HERO+1+(f>=88?-SLIP(f):lerp(SUM[i],SUM[i+1],f-i))};
export function hook(){({reel,pods,front}=buildReel(S,REEL));logo=buildLogo('Rapper');wall=plane(reel,1,1,closeWall(),0,0,-.55,{depthTest:true});wall.renderOrder=-1;wall.visible=false;const H=pods[HERO].ch.H;H.scale.set(.905,.92,.92);for(const k of['hL','hR'])for(const m of pods[HERO].ch.L[k].children)if(m.geometry.type=='CylinderGeometry')m.scale.set(.7,.85,.7);H.position.y-=.055}
// the people here have longer legs than the rig default: lift the body and stretch the legs after posing
const HT=.8,legs=c=>{const h=c.up.position.y,d=HT-h;if(h>.77||d<=0)return;const r=(HT-.13)/(h-.13);c.up.position.y+=d;for(const k of['lL','lR'])for(const m of c.L[k]){m.position.y=.13+(m.position.y-.13)*r;const w=c.L[k].indexOf(m)?1.33:1.08;m.scale.set(w,r,w)}};
const shoes=c=>{for(const k of['fL','fR']){const f=c.L[k];f.scale.set(.86,.82,.9);f.position.y-=.022}};
export const CS=.87;const CK=new T.Color('#fff6ff'),CH=new T.Color('#f4e0ff'),CG=new T.Color('#7a4a68');
// Drake after the stop: head turn/roll, hands, mouth and wink per reference frame
const HZ=tab([[0,-.1],[30,-.1],[72,-.05],[90,-.1],[108,-.05],[112,-.05],[116,-.19],[122,-.2],[124,0],[126,.08],[128,.24],[130,.33],[134,.34],[140,.29],[144,.3],[147,.28],[150,.26]]),HY=tab([[0,.1],[108,.04],[114,.12],[118,.24],[122,.22],[124,0],[127,.02],[130,.02],[143,.0],[147,.02]]),HX=tab([[108,0],[118,.02],[124,0],[130,-.02],[150,-.02]]),HA=tab([[108,.47],[121,.47],[123,.47],[126,.4],[128,.33],[150,.31]]),HB=tab([[108,.02],[121,.02],[123,.2],[124,.27],[125,.4],[126,.5],[127,.64],[128,.78],[130,.83],[150,.83]]),HC=tab([[108,.06],[121,.06],[123,.36],[125,.42],[130,.4],[150,.4]]),LX=tab([[0,.1],[108,.08],[113,.15],[118,.38],[122,.36],[124,.05],[128,-.05],[142,-.05],[145,.22],[150,.25]]);
export function drawReel(t){const f=Math.max(0,t*24);S.background=bg??=grd([[0,'#370409'],[.1,'#540810'],[.2,'#850d15'],[.27,'#8c0f16'],[.45,'#5a0a10'],[.8,'#200306'],[1,'#120103']]);light('#ffffff',5.2,[-7.2,5.2,5.6],'#eaf0ff','#40424e',.62,'#f4f6ff',.35);rim.position.set(5,3,-4);Object.assign(key.shadow.camera,{left:-2.6,right:2.6,top:3,bottom:-2.6});S.environmentIntensity=.33;{const c=ss(124,128,f);if(c>0){key.intensity=5.2+1.1*c;key.color.lerp(CK,c);hemi.color.lerp(CH,c);hemi.groundColor.lerp(CG,c);hemi.intensity=lerp(.62,1.3,c)}}
 const s=scroll(f),k=ZK(f),fy=FY(f),won=ss(106,113,f),near=k>1.8,cw=ss(125,129,f);
 for(const p of pods){const o=((p.i-s)%NP+NP*8.5)%NP-NP/2,a=Math.abs(o);p.g.position.x=o*SP;p.g.visible=a<1.75;if(!p.g.visible)continue;const me=p.i==HERO;
  p.dim.material.opacity=Math.max(.34*ss(.28,.85,a),me?0:won*.92);p.arc.material.opacity=.95+.05*sin(t*22);
  p.pm.material.opacity=1-ss(107.2,110,f);p.pm.visible=f<110;
  p.ov[0].material.opacity=me?1-ss(127,129,f):1;p.arc.visible=p.deck.visible=k<2.4;p.mic.visible=!me||f<127.5;
  p.ch.root.scale.setScalar(p.o.scale||CS);p.ch.root.rotation.y=p.o.ry??-.06;
  if(!me){const{scale,ry,...q}=p.o;p.ch.pose({hL:[.48,.02,.06],hR:[-.48,.02,.06],...(p.o.pose||q)});legs(p.ch);shoes(p.ch)}}
 {const h=pods[HERO].ch,w=f>=127.5&&f<143.5,b=f>143.5?.012*sin((f-144)*.4):0,x=HA(f),y=HB(f),zz=HC(f),up=ss(121,125,f),pl=[lerp(.7,.28,up),lerp(-.5,-1,up),lerp(-.6,-.15,up)];
  h.pose({...(REEL[HERO][2]?.pose||REEL[HERO][2]||{}),hL:[x,y,zz],hR:[-x,y,zz],pL:pl,pR:[-pl[0],pl[1],pl[2]],head:[HX(f),HY(f),HZ(f)],tilt:HZ(f)*.1*up,bob:b,look:[LX(f),0],wink:w?'L':0,thumb:1.45,brow:[.4,lerp(.3,-.3,ss(124,129,f))],browUp:[f>143?.2:-.1,f>127?.5:.1],...(f<121?{mouth:'smirk',mouthX:.03,mouthW:1.25}:f<126?{mouth:'open',open:.4}:f<143.5?{mouth:'o',mouthW:1,mouthY:.03,open:f<142?.68:.95,mouthX:.035}:{mouth:'open',open:.72,mouthW:1.08,mouthX:.03,mouthY:.02})});legs(h);shoes(h)}
 reel.userData.spk.offset.y=-t*.022;
 const d=25.64/k,cy=(fy-512)*U/k,cx=CX(f);C(cx,cy,d,cx,cy,0,14.7);
 wall.visible=cw>0;if(cw>0){const q=(d+.55)/25.64*1024*U;wall.scale.set(q*.5625*1.02,q*1.02,1);wall.position.set(cx,cy,-.55);wall.material.opacity=cw}
 D.logo=1;D.tri=1-ss(107,110,f);D.rays=ss(95,113,f);if(f>=124.5)D.hearts=(f-124.5)/24;D.flash=f<121?0:tabF(f)}
const tabF=tab([[121,.06],[122,.42],[122.75,.46],[123,.93],[124,.86],[124.85,.73],[125.1,.44],[126,.18],[127,.1],[128,.03],[129,0]]);
