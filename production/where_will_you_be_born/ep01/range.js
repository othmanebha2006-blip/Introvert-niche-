// node range.js page.html framesDir N workers [force a-b ...] : renders missing (and forced) frames, 30 fps
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const [,,page,dir,N_,W_,...fr]=process.argv,N=+N_,F=fr.map(s=>s.split('-').map(Number));
const srv=http.createServer((q,r)=>fs.readFile(path.join(__dirname,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':q.url.endsWith('.html')?'text/html':q.url.endsWith('.js')?'text/javascript':'application/octet-stream'});r.end(d)})).listen(0);
const name=i=>`${dir}/${String(i).padStart(5,'0')}.jpg`,L=[];for(let i=0;i<N;i++)if(!fs.existsSync(name(i))||fs.statSync(name(i)).size<5000||F.some(([a,b])=>i>=a&&i<=b))L.push(i);
console.log('todo',L.length);const n=Math.ceil(L.length/+W_);
Promise.all([...Array(+W_)].map(async(_,k)=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error('PAGE',e.message));await p.goto(`http://127.0.0.1:${srv.address().port}/${page}`);await p.evaluate(()=>window.ready());
for(const i of L.slice(k*n,k*n+n)){const s=await p.evaluate(t=>{window.draw(t);return document.getElementById('c').toDataURL('image/jpeg',.97).split(',')[1]},i/30);fs.writeFileSync(name(i),Buffer.from(s,'base64'))}await b.close()})).then(()=>{console.log('done');srv.close()});
