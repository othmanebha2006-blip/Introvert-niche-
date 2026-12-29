// core.js : shared state, helpers, lights. Everything here is a live binding for the set/shot modules.
import * as T from 'three';import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {G,V,add,inst,mat,rng,bake,setLow} from './kit.js';import {ctex,plane,ADD} from './reel.js';import ENV0 from './env.json';import {EP} from './episode.js';const ENV=EP.env||ENV0;
export {T,G,V,add,inst,mat,rng,bake,setLow,ctex,plane,ADD};
export const W=1080,HH=1920,END=EP.end,TAU=Math.PI*2,PI=Math.PI,sin=Math.sin,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k,ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},out=x=>1-(1-cl(x))**3;
export let S,R,cam,key,hemi,rim,D={};export const sets={},ch={},P={},LET={},hide=[],M4=new T.Matrix4();
export const newFrame=()=>{D={rays:0,flash:0,logo:0,tri:0};return D};
export const env=t=>{const i=t*60,a=Math.floor(i);return lerp(ENV[a]||0,ENV[a+1]||0,i-a)};
export const talk=(t,base='smile',g=1)=>{const e=env(t);return e>.14?{mouth:'open',open:.2+.75*e*g}:{mouth:base}};
export const blink=(t,o=0)=>((t+o)%2.7)<.12?1:0;
export const flat=(p,w,h,c,x,y,z,r=[0,0,0],o={})=>add(p,new T.PlaneGeometry(w,h),c,x,y,z,{r,cast:false,rough:.9,clear:0,...o});
export const grd=(stops,w=8,h=512)=>ctex(w,h,(c)=>{const g=c.createLinearGradient(0,0,0,h);stops.forEach(a=>g.addColorStop(...a));c.fillStyle=g;c.fillRect(0,0,w,h)});
export const floorT=(base,line,n=1)=>{const t=ctex(256,256,(c)=>{c.fillStyle=base;c.fillRect(0,0,256,256);c.strokeStyle=line;c.lineWidth=5;c.strokeRect(0,0,256,256)});t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(n,n);return new T.MeshStandardMaterial({map:t,roughness:.85})};
export const floor=(p,m,s,z=0)=>{const f=add(p,new T.PlaneGeometry(s,s),m,0,0,z,{r:[-PI/2,0,0],cast:false});return f};
export const C=(px,py,pz,tx,ty,tz,f=28)=>{cam.fov=f;cam.position.set(px,py,pz);cam.lookAt(tx,ty,tz)};
export const put=(c,x,y,z,ry=0,p={},s=1)=>{c.root.visible=true;c.root.rotation.set(0,ry,0);c.root.position.set(x,y,z);c.root.scale.setScalar(s);c.pose(p);return c};
export const HIPS={hL:[.52,.08,.12],hR:[-.52,.08,.12],pL:[1,.1,-.5],pR:[-1,.1,-.5]},idle=(t,o=0)=>sin(t*4+o)*.012;
export function light(kc,ki,kp,h1,h2,hi,rc,ri){key.color.set(kc);key.intensity=ki;key.position.set(...kp);key.target.position.set(0,.8,-1);Object.assign(key.shadow.camera,{left:-6,right:6,top:6,bottom:-6,near:.5,far:32});hemi.color.set(h1);hemi.groundColor.set(h2);hemi.intensity=hi;rim.color.set(rc);rim.intensity=ri;rim.position.set(-5,5,-6);S.environmentIntensity=.3}
export const hug=(t)=>({hL:[.16,.52,.72],hR:[-.16,.36,.72],pL:[1,-.3,0],pR:[-1,-.3,0],head:[.12,0,.22]});
export const SIT={bob:-.1,fL:[.2,0,.44,0],fR:[-.2,0,.44,0]};
export function initCore(){
 R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W,HH);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NeutralToneMapping;S=new T.Scene();S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;cam=new T.PerspectiveCamera(28,W/HH,.1,200);
 key=new T.DirectionalLight('#fff',2);key.castShadow=true;key.shadow.mapSize.set(1536,1536);key.shadow.bias=-.0006;key.shadow.normalBias=.03;key.shadow.radius=5;S.add(key,key.target);hemi=new T.HemisphereLight('#fff','#888',1);S.add(hemi);rim=new T.DirectionalLight('#fff',1);S.add(rim,rim.target);
}
