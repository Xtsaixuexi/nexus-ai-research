const {chromium}=require('playwright-core'),{join}=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url'),assert=require('assert');
(async()=>{
const target=join(__dirname,'stage','热点选题','喜剧版'),url=pathToFileURL(join(target,'喜剧选题台.html')).href,data=JSON.parse(fs.readFileSync(join(target,'喜剧文案.json'),'utf8'))
const b=await chromium.launch({channel:'chrome',headless:true}),err=[]
try{
 const p=await b.newPage({viewport:{width:1440,height:1000},acceptDownloads:true})
 p.on('pageerror',e=>{console.log(e);err.push(e.message)})
 p.setDefaultTimeout(5000);await p.goto(url)
 console.log(await p.locator('h1').textContent())
 await p.screenshot({path:join(__dirname,'desk.png')})
 let built=[],bad=[]
 for(let folder of ['观点图','两页反转','夸张版'])fs.mkdirSync(join(target,folder),{recursive:true})
 for(let x of data){
 let r=await p.evaluate(n=>{
    let v=A.find(o=>o.no===n),out=[]
    for(let alt of v.remix?[false,true]:[false])for(let i=0;i<3;i++){
     let m=draw(v,theme(v),i,'再想一步',alt),save=!i||(!alt&&v.pick)
     out.push({alt,page:i,meta:m,bytes:save?canvas.toDataURL().split(',')[1]:''})
    }return out
 },x.no)
 for(let o of r){
   if(o.meta.over)bad.push([x.no,o.alt,o.page])
   if(!o.bytes)continue
   let bytes=Buffer.from(o.bytes,'base64'),fn=(o.alt?'夸张版':o.page?'两页反转':'观点图')+'/'+x.no+(o.page?'-'+o.page:'')+'.png'
   assert(bytes.readUInt32BE(16)===1080&&bytes.readUInt32BE(20)===1440)
   fs.writeFileSync(join(target,fn),bytes)
   built.push([fn,o.meta])
 }
 }
 console.log('Built',built.length,'overflow',bad,'min size',Math.min(...built.map(x=>x[1].f)));assert(!bad.length);assert.equal(built.length,90)
 fs.writeFileSync(join(__dirname,'check.json'),JSON.stringify(built))
 await p.goto(url+'#26')
 await p.setViewportSize({width:390,height:880});await p.waitForTimeout(80)
 await p.screenshot({path:join(__dirname,'mobile.png')});assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0)
 const px=await b.newPage({viewport:{width:1296,height:870}});await px.goto(url)
 async function sheet(arr,cols,f,width=1296){
 await px.setViewportSize({width,height:300})
 await px.evaluate(async([arr,num])=>{
 document.body.style='margin:0;background:#e7e5e0;display:grid;grid-template-columns:repeat('+num+',1fr);gap:14px;padding:14px'
 document.body.innerHTML=arr.map(x=>'<img style="width:100%;display:block" src="'+x+'">').join('');await Promise.all([...document.images].map(i=>i.decode()))
 },[arr,cols])
 await px.screenshot({path:f,fullPage:true})
 }
 await sheet(['夸张版/05','夸张版/12','观点图/45','观点图/36','观点图/05','夸张版/16'].map(x=>x+'.png'),3,join(target,'先看这六条.png'),1350)
 await sheet(built.filter(([f])=>!f.startsWith('两页')).map(x=>x[0]),6,join(__dirname,'check.png'))
 await sheet(built.filter(([f])=>f.startsWith('两页')).map(x=>x[0]),6,join(__dirname,'swipe.png'))
 assert(!err.length)
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
