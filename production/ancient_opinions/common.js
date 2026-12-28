// timing + captions shared by the three styles
export const W=1080,H=1920,DUR=10.6;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)};
export const io=(a,b,t)=>{t=cl((t-a)/(b-a));return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
export const back=(a,b,t)=>{t=cl((t-a)/(b-a));if(t<=0)return 0;const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
export const mix=(a,b,k)=>a+(b-a)*k;
export const bounce=(t,t0,f=9,d=6)=>t<t0?0:Math.exp(-(t-t0)*d)*Math.sin((t-t0)*f*2);
// key moments, taken from the voice (words.json)
export const K={pants:1.18,barb:2.92,rome:4.05,illegal:5.36,get:6.15,reveal:6.74,spear:7.05,house:7.78,turn:8.42,kick:9.04,slam:9.95};
const CHUNKS=[['WHAT DID',0,2],['THE ROMANS',2,4],['THINK OF',4,6],['PANTS?',6,7],['THEY THOUGHT',7,9],['PANTS WERE',9,11],['FOR BARBARIANS.',11,13],['SO IN ROME,',13,16],['THEY MADE THEM',16,19],['ILLEGAL.',19,20],['GET CAUGHT',20,22],['IN PANTS,',22,24],['AND YOU LOST',24,27],['YOUR HOUSE...',27,29],['AND GOT',29,31],['KICKED OUT',31,33],['OF THE CITY.',33,36]];
export function caption(words,t){let r=null;for(const [s,a] of CHUNKS)if(t>=words[a].s-.03)r=[s,words[a].s-.03];return t>10.45?null:r}
