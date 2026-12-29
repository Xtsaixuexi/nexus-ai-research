const fs=require('fs'),{chromium}=require('playwright-core'),assert=require('assert')
;(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [1430,390,320,1010]){
 const p=await b.newPage({viewport:{width,height:940},acceptDownloads:true});
 p.setDefaultTimeout(3500);const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',x=>{if(x.type()==='error')errs.push(x.text().slice(0,150))})
 p.on('request',r=>{if(/^http/.test(r.url()))errs.push('network '+r.url())});await p.goto(require('url').pathToFileURL(process.cwd()+'/work/v4/AI情报工作台.html').href);
 await p.evaluate(()=>go(0));const n=i=>p.locator('nav button').nth(i).click(), c=s=>p.locator(s).first().click()
 const overflow=async title=>{let x=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);assert(x[0]<=x[1]+1,title+' Overflow '+x)}
 console.log(width,errs,await p.locator('#num').textContent())
 await overflow('home')
 if(width>320)assert((await p.screenshot()).length>100)
 await c('button[onclick^="cross("]');assert((await p.locator('#pop .line').count())>1);await c('#pop button')
 await p.locator('select[aria-label="采集范围"]').selectOption('diff');assert.equal(await p.locator('.stream').count(),Math.min(12,await p.evaluate(()=>changes.length)))
 await n(0);await c('.flag'); await p.reload();await p.evaluate(()=>go(0));await n(5); assert.equal(await p.locator('main article').count(),1)
 await c('.flag');await n(0);await c('.primary');await c('#pop button')
 await c('header button');await p.fill('#wordinput','李沐，Boson，Karpathy，Meta,graphiti');await c('#pop .primary');assert(await p.locator('main article').count()>0)
 await p.fill('#filter','Karpathy')
 assert((await p.locator('.stream').count())>0)
 await n(1);await overflow('gh')
 if(width===1430){
 const d=p.waitForEvent('download');await c('button[onclick="download()"]');const stream=await(await d).createReadStream();let nBytes=0;for await(const chunk of stream)nBytes+=chunk.length;assert(nBytes>200)
 await c('button[onclick="repoList()"]');assert(await p.locator('#pop .line').count()>=18);await c('#pop .readlink')
 }
 await n(1)
 for(let i=1;i<6;i++){await p.locator('.tabs button').nth(i).click();assert((await p.locator('.stream').count())>0)}
 await n(2);await overflow('search');await p.fill('#term','test me & 李沐');assert((await p.locator('#searchPanel a').first().getAttribute('href')).includes('test%20me%20%26'))
 await n(3);await overflow('cases')
 await n(4);const f=p.frameLocator('#old');await f.locator('.chip').nth(2).click()
 await f.locator('nav button').nth(1).click();console.log('iframe',await f.locator('#feeds .card').count(),await p.locator('#old').evaluate(f=>[f.clientHeight,f.contentDocument.documentElement.scrollWidth]))
 await overflow('people');await n(6);await overflow('sources');await p.fill('#findSource','karpathy');await c('.sourcebox button');assert((await p.locator('.stream').count())>0);
 console.log('done',width,errs);assert(!errs.length);await p.close()
}
}finally{await b.close()}})()


