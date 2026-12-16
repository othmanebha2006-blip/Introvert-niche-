const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const dir=process.argv[2];const files=fs.readdirSync(dir).filter(f=>f.endsWith('.svg')).sort();
const b=await chromium.launch();const p=await b.newPage({viewport:{width:576,height:1024},deviceScaleFactor:parseFloat(process.env.DSF||'1')});
await p.goto('file://'+path.resolve('base.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
for(const f of files){const svg=fs.readFileSync(dir+'/'+f,'utf8');
 await p.evaluate(s=>{document.getElementById('r').innerHTML=s;},svg);
 await p.screenshot({path:dir+'/'+f.replace('.svg','.png'),clip:{x:0,y:0,width:576,height:1024}});}
await b.close();})();
