const {chromium}=require('playwright-core'),{join}=require('path'),fs=require('fs'),{pathToFileURL,fileURLToPath}=require('url'),assert=require('assert');
(async()=>{
const target=join(__dirname,'stage','热点选题','喜剧版'),url=pathToFileURL(join(target,'喜剧选题台.html')).href,old=pathToFileURL(join(target,'..','热点选题台.html')).href
const b=await chromium.launch({channel:'chrome',headless:true}),err=[]
try{
 let p=await b.newPage({viewport:{width:1280,height:920},acceptDownloads:true})
 p.on('pageerror',e=>{console.log(e);err.push(e.message)});p.setDefaultTimeout(4500)
 await p.goto(old+'#26')
 await p.click('a[href*="喜剧版/喜剧选题台.html#26"]')
 assert.equal(await p.locator('h1').textContent(),'论文多了，方向怎么还冷了？')
 await p.click('.back');assert.equal(p.url(),old+'#26')
 await p.goto(url);assert.equal(await p.locator('.item').count(),12)
 await p.click('[data-alt]');assert((await p.locator('#short').textContent()).includes('压岁钱'))
 assert.equal(await p.locator('a[download]').count(),2)
 await p.click('[data-hide]');assert(!await p.locator('#short strong').isVisible());assert(!await p.locator('.turn').isVisible())
 await p.click('[data-hide]');assert(await p.locator('#short strong').isVisible())
 await p.click('[data-tab="2"]');assert.equal(await p.locator('.item').count(),18)
 await p.click('[data-theme="1"]');await p.fill('#name','三两句');await p.click('[data-page="1"]')
 let promise=p.waitForEvent('download');await p.click('#png');let download=await promise;console.log('exported',download.suggestedFilename())
 await p.fill('#search','不存在的字');await p.click('[data-clear]');assert(await p.locator('#canvas').isVisible())
 await p.fill('#search','香菜');assert.equal(await p.locator('.item').count(),1)
 await p.click('[data-tab="8"]');assert.equal(await p.locator('.refs article').count(),10)
 await p.screenshot({path:join(__dirname,'quotes.png')})
 await p.click('[data-tab="1"]');assert.equal(await p.locator('.item').count(),48)
 let links=await p.evaluate(()=>{
 let s=new Set(),bad=[]
 for(let v of A){
  for(let alt of v.remix?[true,false]:[false]){
   show(v,alt);document.querySelectorAll('a').forEach(a=>{if(a.href.startsWith('file:'))s.add(a.href)})
   if(document.querySelector('#short strong').textContent!==(alt?v.remix:v).punch)bad.push(v.no)
   for(let i=0;i<3;i++){
    let rs=draw(v,2,i,'甲乙丙丁问你吃饭了没有',alt),t=alt?v.remix:v
    if(rs.over||rs.lines.join('').replace(/\s/g,'')!==(i===1?t.setup:i===2?t.punch:t.setup+t.punch).replace(/\s/g,''))bad.push([v.no,i,alt])
   }
  }
 }
 return [[...s],bad]})
 for(let l of links[0])assert(fs.existsSync(fileURLToPath(l)),l);assert.deepEqual(links[1],[])
 console.log('checked',links[0].length,'local targets, no text missing')
 for(let width of [320,390,740,960,1190]){
  await p.setViewportSize({width,height:810});await p.goto(url+'#26');await p.waitForTimeout(50)
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0)
 }
 await p.goto(pathToFileURL(join(__dirname,'portable.html')).href+'#12-alt')
 assert((await p.locator('#short').textContent()).includes('被套'));assert(!await p.locator('.back').isVisible())
 await p.goto(pathToFileURL(join(target,'..','..','AI前沿总览.html')).href)
 console.log('homepage links',await p.locator('a').filter({hasText:'48 条原创段子'}).count())
 assert.equal(await p.locator('a').filter({hasText:'48 条原创段子'}).count(),1)
 assert(!err.length);console.log('pass')
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
