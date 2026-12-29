const {chromium}=require('playwright-core'),assert=require('node:assert/strict')
const path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{const b=await chromium.launch({channel:'chrome',headless:true})
try{await Promise.all([1440,1024,390,320].map(async width=>{
 const p=await b.newPage({viewport:{width,height:970}})
 p.setDefaultTimeout(3000)
 const errs=[];p.on('pageerror',e=>{errs.push(e.stack);console.log(e.message)});p.on('request',r=>{if(/^http/.test(r.url()))errs.push(r.url())})
 const open=async (name,hash='')=>p.goto(pathToFileURL(path.resolve(process.argv[2]||'work/v4',name+'.html')).href+hash)
 const click=s=>p.locator(s).first().click()
 for(const f of [0,1]){
 await open(f?'AI情报工作台':'AI研究者与团队-关注清单和关系图',f?'#recent':'')
 let host=f?'#recentViewer':'#newTalks'
 const ui=s=>p.locator(host).locator(s)
 let count=await ui('.card').count()
 assert.ok(count>=20,'initial count='+count)
 await p.screenshot({path:'work/recent4-'+width+'-'+f+'.png'})
 const fit=async()=>{let stats=await p.evaluate(id=>{const s=document.querySelector(id).shadowRoot;return [document.documentElement.scrollWidth-innerWidth,...[...s.querySelectorAll('.hero,.card,.chain')].filter(a=>a.scrollWidth-a.clientWidth>2).map(a=>a.className)]},host);assert.deepEqual(stats,[0])}
 await fit()
 let n=await ui('#storyNav button').count()
 for(let i=0;i<n;i++){
 await ui('#storyNav button').nth(i).click();await fit()
 assert.ok(await ui('.proof a').count()>=2)
 }
 await ui('[data-op=bundle]').click();assert.ok(await ui('.card').count()>=2)
 await ui('[data-op=clear]').click();await ui('[data-op=range][data-key="30"]').click();let m=await ui('.card').count();assert.ok(m>3&&m<count)
 await ui('[data-op=range][data-key=all]').click()
 let all=await ui('.card').count();assert.ok(all>count)
 await ui('#person').selectOption('smola');assert.ok(await ui('.card').count()>=4)
 await ui('#query').fill('Supercompanies');assert.equal(await ui('.card').count(),1)
 await ui('[data-op=more]').first().click();await ui('.morebox button').first().click();assert.equal(await ui('.single').count(),1)
 if(f){
 await ui('[data-op=trace]').first().click();assert.equal(await p.locator('#atPlot').count(),1)
 await p.evaluate(()=>entity('smola'));await click('#pop button[onclick^="readEpisode"]');assert.equal(await ui('.single').count(),1)
 await p.evaluate(()=>nxTo(0));await click('[onclick="nxTo(11)"]');assert.equal(await ui('.card').count(),count)
 await p.keyboard.press('Control+k');await p.locator('#nxfind').fill('Guestrin');await click('#nxresults button[onclick^="readEpisode"]');assert.equal(await ui('.single').count(),1)
 }else{await click('nav button');assert.equal(await p.locator('#graph:visible').count(),1);await click('nav button:last-child');assert.equal(await ui('.single:visible').count(),1)}
 console.log(width,f,'counts',m,count,all,'paths',n)
 }
 assert.deepEqual(errs,[])
 await p.close()
}))}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
