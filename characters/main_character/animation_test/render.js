const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:576,height:1024}});
const dir=process.argv[2];const files=fs.readdirSync(dir).filter(f=>f.endsWith('.svg')).sort();
for(const f of files){await p.setContent('<html><body style="margin:0">'+fs.readFileSync(dir+'/'+f,'utf8')+'</body></html>');
await p.screenshot({path:dir+'/'+f.replace('.svg','.png'),clip:{x:0,y:0,width:576,height:1024}});}
await b.close();})();
