// node render_ep02.js <A|B|C> <out.mp4> [fps] [t0] [t1]   |   node render_ep02.js still <out dir> t,t,t [styles]
const{chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),g=await b.newPage();g.on('pageerror',e=>{console.error(e);process.exit(1)});
await g.goto('file://'+path.join(__dirname,'ep02.html'));await g.evaluate(()=>Promise.all(['800 60px Mont','700 60px Fred','60px Bebas'].map(f=>document.fonts.load(f))));
const wj=JSON.parse(fs.readFileSync(path.join(__dirname,'ep02/words.json'))),END=+(wj.dur+.45).toFixed(2);await g.evaluate(([l,e])=>setup2(l,e),[wj.lines,END]);const ws=0;
const shot=(s,t)=>g.evaluate(async([s,t,ws])=>{frameEp2(s,t);return document.getElementById('c').toDataURL('image/jpeg',.96).slice(23)},[s,t,ws]).then(d=>Buffer.from(d,'base64'));
const a=process.argv.slice(2);
if(a[0]=='still'){fs.mkdirSync(a[1],{recursive:true});for(const s of(a[3]||'AC'))for(const t of a[2].split(','))fs.writeFileSync(`${a[1]}/${s}_${(+t).toFixed(2).padStart(5,'0')}.jpg`,await shot(s,+t))}
else{const fps=+(a[2]||60),n0=Math.round((a[3]||0)*fps),n1=Math.round((a[4]||END)*fps);const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',fps,'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-threads','2',a[1]],{stdio:['pipe','inherit','inherit']});
for(let i=n0;i<n1;i++){const d=await shot(a[0],i/fps);if(!f.stdin.write(d))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})();
