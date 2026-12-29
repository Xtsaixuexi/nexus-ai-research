const {chromium}=require('playwright-core'),{join}=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url'),assert=require('assert');
(async()=>{let target=join(__dirname,'stage','热点选题'),fn=join(target,'热点选题台.html'),data=JSON.parse(fs.readFileSync(join(target,'选题数据.json'),'utf8'))
fs.writeFileSync(fn,fs.readFileSync(join(__dirname,'studio.html'),'utf8').replace(/^\uFEFF/,'').replace('@@STORIES@@',()=>JSON.stringify(data).replaceAll('<','\\u003c').replaceAll('&','\\u0026')))
let b=await chromium.launch({channel:'chrome',headless:true}),err=[]
try{
const p=await b.newPage({viewport:{width:1460,height:982},acceptDownloads:true});p.on('pageerror',e=>{console.log('issue',e);err.push(e.message)});p.setDefaultTimeout(5000);await p.goto(pathToFileURL(fn).href);await p.waitForTimeout(200)
console.log('loaded',await p.locator('h1').textContent());await p.screenshot({path:join(__dirname,'studio.png')})
const bad=[];for(let x of data){let v=await p.evaluate(n=>{choose(A.find(t=>t.no===n));return {o:overflow,b:canvas.toDataURL('image/png'),links:[...document.querySelectorAll('a')].filter(a=>a.href.startsWith('file:')).map(a=>a.href)}},x.no)
if(v.o)bad.push(x.no);for(let l of v.links)assert(fs.existsSync(fileURLToPath(l)),l)
let bytes=Buffer.from(v.b.split(',')[1],'base64');assert(bytes.readUInt32BE(16)===1080&&bytes.readUInt32BE(20)===1440);fs.writeFileSync(join(target,'观点图',x.no+'.png'),bytes)}
console.log('overflow',bad)
await p.locator('[data-filter="2"]').click();assert.equal(await p.locator('.piece').count(),8);await p.fill('#query','周报');assert.equal(await p.locator('.piece').count(),1);await p.locator('[data-theme="2"]').click();await p.fill('#author','选题测试');let wait=p.waitForEvent('download');await p.click('#png');let down=await wait;console.log('download',down.suggestedFilename());await p.setViewportSize({width:390,height:844});await p.click('[data-filter="0"]');await p.screenshot({path:join(__dirname,'postmobile.png')})
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0)
let preview=await p.newPage?.()||await b.newPage({viewport:{width:1260,height:950}});await preview.goto(pathToFileURL(fn).href)
await preview.evaluate(async()=>{document.body.style='margin:0;padding:12px;display:grid;grid-template-columns:repeat(6,1fr);gap:10px;background:#ddd';document.body.innerHTML=A.map(x=>'<img style="width:100%;display:block" src="观点图/'+x.no+'.png">').join('');await Promise.all([...document.images].map(i=>i.decode()))})
await preview.screenshot({path:join(__dirname,'sheet.png'),fullPage:true})
await preview.evaluate(async()=>{document.body.style='margin:0;background:#e9efee;display:grid;grid-template-columns:repeat(3,1fr);gap:18px;padding:18px';document.body.innerHTML=['01','02','03','04','05','06'].map(x=>'<img style="width:100%;display:block" src="观点图/'+x+'.png">').join('');await Promise.all([...document.images].map(i=>i.decode()))})
await preview.screenshot({path:join(target,'先拍这六条.png'),fullPage:true})
assert(!err.length);assert(!bad.length);console.log('all ok')
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
