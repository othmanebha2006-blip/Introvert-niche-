// cast_fc.js : people of the 50 Cent episode: him, YOUR mom, the horses. Plus tears for anybody
import * as T from 'three';import {G,add,HX,HY,HZ} from './kit.js';import {mk,curlyTop,HAIR,HR,DK} from './cast_rap.js';
import {rHair,ears,cuff,tat,rChain,onFace,PXU as U,PXH as HP,SI,GO,BK} from './cast_reel.js';
const PI=Math.PI,SH={rough:.12,clear:1},O={rough:.6};
export const FIF=(o={})=>{const c=mk({skin:'#875149',nose:'#99503f',hair:BK,browR:.04,top:'#262b45',sleeve:'#875149',legs:DK,shoes:'#ffffff',w:.88,...o,build({H,up,L}){rHair(H,BK,{k:1.09,p:2.8});
 const g=new T.CylinderGeometry(HX*1.12,HX*1.12,70*HP,48,1,true);add(H,g,new T.MeshStandardMaterial({color:'#f4502c',roughness:.7,side:T.DoubleSide,envMapIntensity:.5}),0,66*HP,0,{s:[1,1,HZ/HX*1.01]});for(const y of[33,99])add(H,G.ring(HX*1.115,.014),'#c23a1c',0,y*HP,0,{r:[PI/2,0,0],s:[1,HZ/HX*1.01,1],...O});
 onFace(H,G.box(7*U,26*U,.02,.006),'#fff',-52,66,{z:.09,r:[0,0,.3],flat:1,cast:false});ears(H,'#eef3fb');cuff(L,SI);tat(L);
 add(up,G.cyl(.2,.22,.1),'#ffffff',0,.87,.0,O);for(const s of[-1,1]){add(up,G.box(.13,.56,.05,.02),'#17171d',s*.29,.46,.262,O);add(up,G.box(.145,.09,.06,.02),'#2e2e38',s*.29,.36,.268,O)}rChain(up,SI,{y:112,r:22})}}),p0=c.pose;
 c.pose=(p={})=>p0.call(c,{mouth:'flat',mouthW:.9,brow:.3,browUp:-.25,blink:.12,...p});return c};
export const MOM=()=>mk({skin:'#a5694a',nose:'#a34f3e',hair:HAIR,browR:.03,liner:1,top:'#8a4fc0',legs:'#6a3a9a',shoes:'#f2bd3c',w:.76,build({H,up}){curlyTop(H,HAIR,{seed:5});add(H,G.ball(.3,.26,.28),HAIR,0,.7,-.14,HR);add(H,G.ring(.2,.045),'#f2bd3c',0,.53,-.12,{r:[PI/2,0,0],...O});
 for(const s of[-1,1])add(H,G.ring(.085,.018),GO,s*.6,-.2,.02,{rough:.3,clear:1});for(let i=-3;i<4;i++)add(up,G.ball(.034,.034,.034),'#fbf6ee',i*.07,.72-.05*(1-(i/3.5)**2)*1.6,.272,SH);add(up,G.box(.78,.1,.54,.04),'#f2bd3c',0,.12,0,O)}});
// drops running down the cheeks. call the returned function every frame: (t, amount 0..1)
export const tears=H=>{const L=[];for(const s of[-1,1])for(let i=0;i<4;i++){const d=add(H,G.ball(.04,.062,.032),'#7fd0ff',0,0,0,{rough:.1,clear:1});d.visible=false;L.push([d,s,i])}return(t,k)=>L.forEach(([d,s,i])=>{const u=(t*1.25+i/4+(s>0?.13:0))%1,x=s*(.25+.08*u),y=-.12-.42*u;d.visible=k>.3;d.scale.setScalar(k*(u<.15?u/.15:1));d.position.set(x,y,.5*Math.sqrt(Math.max(.02,1-(x/.525)**2-(y/.545)**2))+.02)})};
export const partyHat=(H,c,c2)=>{const g=new T.Group();H.add(g);g.position.set(.05,.52,0);g.rotation.z=-.12;add(g,new T.ConeGeometry(.24,.56,32),c,0,.3,0,O);for(let i=0;i<9;i++){const a=i*2.4,y=.1+i*.045,r=.24*(1-y/.58)+.005;add(g,G.ball(.028,.028,.028),c2,Math.sin(a)*r,y+.02,Math.cos(a)*r,O)}add(g,G.ball(.075,.075,.075),c2,0,.6,0,O);return g};
// horse looking along +z. seat height about 1.95
export const HORSE=(c='#c98a54',m='#4a2a1c',cl='#e0282e')=>{const g=new T.Group(),h=new T.Group(),W='#f7ead8';
 add(g,G.box(1.0,1.0,1.95,.38),c,0,1.42,0,O);for(const x of[-.3,.3])for(const z of[-.66,.66]){add(g,G.cyl(.15,.13,1.0),c,x,.6,z,O);add(g,G.cyl(.16,.17,.2),m,x,.1,z,O)}
 const n=new T.Group();g.add(n);n.position.set(0,1.75,.72);n.rotation.x=.42;add(n,G.box(.52,1.15,.6,.24),c,0,.42,0,O);for(let i=0;i<6;i++)add(n,G.ball(.13,.17,.17),m,0,.02+i*.19,-.3,HR);
 g.add(h);h.position.set(0,2.72,1.12);add(h,G.ball(.42,.42,.44),c,0,0,0,O);add(h,G.ball(.32,.3,.42),W,0,-.17,.42,O);for(const s of[-1,1]){add(h,G.ball(.045,.055,.03),m,s*.12,-.12,.82,O);add(h,G.cap(.075,.17),c,s*.22,.46,-.06,{...O,r:[0,0,-s*.2]})}
 const P=[];for(const s of[-1,1]){const e=new T.Group();h.add(e);e.position.set(s*.25,.13,.3);e.rotation.y=s*.45;add(e,G.ball(.135,.15,.1),'#fbf8f6',0,0,0,{flat:1});P.push(add(e,G.ball(.075,.085,.03),'#0d0a10',0,0,.09,{flat:1}))}
 for(const[x,y,z,r]of[[0,.46,.12,.15],[.09,.38,.26,.12],[-.08,.4,.22,.12]])add(h,G.ball(r,r,r),m,x,y,z,HR);const mo=add(h,G.ball(.15,.03,.05),'#4a1c1c',0,-.33,.74,O);
 for(let i=0;i<5;i++)add(g,G.ball(.13-.01*i,.2,.13),m,.05*Math.sin(i),1.6-i*.2,-1.05-.05*i,HR);add(g,G.box(1.08,.12,.85,.06),cl,0,1.93,-.05,O);add(g,G.box(1.06,.7,.7,.08),cl,0,1.62,-.05,O);add(g,G.box(.6,.14,.6,.06),'#7a4a2c',0,2.0,-.05,O);
 // gift bow on the chest
 const b=new T.Group();g.add(b);b.position.set(0,1.62,1.06);for(const s of[-1,1])add(b,G.ball(.24,.16,.08),'#ffcb3a',s*.22,.03,0,{...O,r:[0,0,s*.35]});add(b,G.ball(.1,.1,.09),'#e6a836',0,0,.05,O);
 g.userData={h,P,b,mo};g.visible=false;return g};
