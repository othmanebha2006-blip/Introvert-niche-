// node render.js page.html out.mp4 [fps=30] [dur=10] [workers=3]   |  node render.js page.html stills/ 0.5,1.2,...
// page must define async window.ready() and window.draw(t) painting <canvas id=c width=1080 height=1920>
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),path=require('path'),http=require('http');
const [,,page,out,a3,a4,a5]=process.argv; const root=__dirname;
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d)})}).listen(0);
(async()=>{const url=`http://127.0.0.1:${srv.address().port}/${page}`;const b=await chromium.launch();
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error('PAGE',e.message));p.on('console',m=>m.type()=='error'&&console.error(m.text()));await p.goto(url);await p.evaluate(()=>window.ready());return p};
const shot=(p,t,q)=>p.evaluate(([t,q])=>{window.draw(t);return document.getElementById('c').toDataURL('image/jpeg',q).split(',')[1]},[t,q]).then(s=>Buffer.from(s,'base64'));
if(out.endsWith('/')){fs.mkdirSync(out,{recursive:true});const p=await mk();for(const t of a3.split(',').map(Number))fs.writeFileSync(out+t.toFixed(3)+'.jpg',await shot(p,t,.92));}
else{const fps=+(a3||30),dur=+(a4||10),W=+(a5||3),N=Math.round(fps*dur);const tmp=out+'.frames';fs.rmSync(tmp,{recursive:true,force:true});fs.mkdirSync(tmp,{recursive:true});let n=0;
await Promise.all([...Array(W)].map(async()=>{const p=await mk();while(n<N){const i=n++;fs.writeFileSync(`${tmp}/${String(i).padStart(5,'0')}.jpg`,await shot(p,i/fps,.97))}}));
await new Promise(r=>spawn('ffmpeg',['-v','error','-y','-framerate',fps,'-i',tmp+'/%05d.jpg','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',out],{stdio:'inherit'}).on('close',r));fs.rmSync(tmp,{recursive:true})}
await b.close();srv.close()})();
