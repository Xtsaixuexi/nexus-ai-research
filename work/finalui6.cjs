const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});
try{
 const p=await b.newPage(),errs=[];
 p.setDefaultTimeout(4500);p.on('pageerror',err=>{console.log(err.message);errs.push(err.message)});
 const base=pathToFileURL(path.resolve(process.argv[2]||'work/v6')+'/AI交流Benchmark.html').href
 await p.goto(base+'#video');assert.match(await p.innerText('#subtitle'),/106 期有视频/);
 while(await p.locator('button[data-act="more6"]').count())await p.locator('[data-act="more6"]').click();
 const q=await p.evaluate(()=>[...document.querySelectorAll('.cards6 .episode6')].map((c,i)=>[...c.querySelectorAll('a')].map(a=>[a.href,a.className])));
 assert.equal(q.length,106);assert.equal(q.flat().filter(z=>z[1].includes('play6')).length,109);
 assert(q.flat().every(z=>z[0].startsWith("https://")));console.log('videos',q.length,'chapters',q.flat().filter(z=>z[1]==='stamp6').length);
 let [d]=await Promise.all([p.waitForEvent('download'),p.locator('[data-act="export"]').click()]);await d.saveAs('work/links-export6.csv');
 await p.locator('[data-act=mode][data-id=annual]').first().click();await p.locator('[data-act="select"][data-id="tianqi"]').first().click();assert.match(await p.innerText('#detail'),/何泰然/);
 await p.locator('[data-act=path][data-id="0"]').click();await p.locator('dialog [data-act="goto"]').first().click();
 await p.locator('[data-act=pin]').first().click();await p.locator('[data-act=mode][data-id=mine]').click();assert.equal(await p.evaluate(()=>db.pins.length),1);
 await p.reload();assert.equal(await p.evaluate(()=>db.pins.length),1);
 assert.deepEqual(errs,[]);console.log('OK')
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
