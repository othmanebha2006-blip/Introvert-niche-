// hall.js : room full of songwriters + its shots (37.58, 67.72, 74.0)
import {S,cam,key,hemi,rim,D,ch,P,V,T,G,add,inst,mat,rng,bake,setLow,ctex,plane,ADD,PI,TAU,sin,cl,lerp,ss,out,env,talk,blink,flat,grd,floorT,floor,C,put,HIPS,SIT,idle,LET,light,hug,hide,sets,M4} from './core.js';
import {desk,studioWall} from './studio.js';import {WR1,WR2,FAN} from './cast_rap.js';
export function hall(){const g=sets.hall=new T.Group();floor(g,floorT('#4a2f2a','#3a2421',26),80,-10);studioWall(g,-34,40);const vm=new T.MeshStandardMaterial({vertexColors:true,roughness:.6});const r=rng(4);setLow(true);
 const vs=[WR1(),WR2(),FAN('#e9b088','#2a1c1a','#f2502e'),FAN('#8a5638','#a34f24','#3355c9'),FAN('#d99a6c','#241a1c','#6a35a8'),WR2()];const slots=[];for(let z=0;z<14;z++)for(let x=-6;x<=6;x++)slots.push([x*1.9,-z*2.3,x==0&&z==0?0:(x*7+z*11+78)%6]);
 ch.sea=[[],[]];for(const up of[0,1])vs.forEach((c,i)=>{const o=new T.Group();o.add(c.root);desk(o);c.pose({...SIT,head:up?[-.12,0,0]:[.12,0,0],look:[0,up?.3:-.3],brow:.2,mouth:up?'open':'flat',open:.9,hL:up?[.55,1.25,.15]:[.25,.48,.6],hR:up?[-.55,1.25,.15]:[-.25,.48,.6],pL:up?[1,0,-.2]:undefined,pR:up?[-1,0,-.2]:undefined});const L=slots.filter(s=>s[2]==i),m=new T.InstancedMesh(bake(o),vm,L.length);m.frustumCulled=false;m.castShadow=false;m.receiveShadow=false;m.userData.L=L.map(s=>[s[0],s[1],r()*6]);g.add(m);ch.sea[up].push(m)});setLow(false)}
function sea(t,up,hop=0){for(const u of[0,1])for(const m of ch.sea[u]){m.visible=u==up;if(m.visible){m.userData.L.forEach(([x,z,p],i)=>{const h=hop*Math.abs(sin(t*8+p))*.22;m.setMatrixAt(i,M4.makeTranslation(x,h,z))});m.instanceMatrix.needsUpdate=true}}}
LET.hall=()=>{LET.studio()};
export const SHOTS=[
[37.58,'hall',(u,q,t)=>{sea(t,0);const k=ss(.25,1.9,q);C(0,lerp(1.85,8.2,k),lerp(4.4,12.5+.3*q,k),0,lerp(1.55,.9,k),lerp(-.2,-7,k),lerp(31,40,k))}],
[67.72,'hall',(u,q,t)=>{sea(t,1,1);C(0,3.5-.2*u,7.6-.5*u,0,1.2,-3,36)}],
[74.0,'hall',(u,q,t)=>{sea(t,0,.35);C(.1,2.7,6.6-.3*u,0,1.2,-2,34)}]];
