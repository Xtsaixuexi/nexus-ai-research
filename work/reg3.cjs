const fs=require('fs'),{chromium}=require('playwright-core'),assert=require('assert'),file=require('url').pathToFileURL(process.cwd()+'/'+(process.argv[2]||'work/v3')+'/AI情报工作台.html').href
;(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [1440,390,320,1024]){
 const p=await b.newPage({viewport:{width,height:980},acceptDownloads:true});
 p.setDefaultTimeout(4300);const errs=[];p.on('pageerror',e=>{errs.push(e.message);console.error(e.stack)});p.on('console',x=>{if(x.type()==='error')errs.push(x.text().slice(0,150))});p.on('request',r=>{if(/^http/.test(r.url()))errs.push('network '+r.url())})
 const tab=i=>p.evaluate(i=>nxTo([0,5,1,2,3,4][i]),i), c=s=>p.locator(s).first().click(), close=()=>c('#pop .bar button'),txt=s=>p.locator(s).first().innerText()
 const overflow=async title=>{let x=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);assert(x[0]<=x[1]+1,title+' Overflow '+x)}
 const snap=async title=>{await overflow(title);if(width===1440||width===320){await p.waitForTimeout(270);assert((await p.screenshot()).length>100)}}
 const download=async (sel,f)=>{let d=p.waitForEvent('download');await c(sel);const stream=await(await d).createReadStream(),chunks=[];for await(const c of stream)chunks.push(c); const buf=Buffer.concat(chunks);assert(buf.length>0,f+' empty');return buf.toString('utf8')}
 await p.goto(file);console.log('start',width,await p.evaluate(()=>[current.length,livePR.length,forecasts.length,pairRows.map(x=>[x.a.number,x.b.number,x.authors,x.gap,x.latest])]))
 await snap('newHome');await c('.echostrip button');assert((await txt('#popBody')).includes('77.8%'));await snap('echo');await c('#pop .nxblue');assert((await txt('#popBody')).includes('混淆矩阵'));await close()
 await c('[onclick="changeLead(2)"]');await c('#lead3 .inkbtn:not(.solid)');assert.deepEqual(await p.evaluate(()=>trials.map(t=>t.n)),[720,1,1,1]);await p.locator('#trials button').nth(2).click();assert((await txt('#trials')).includes('正确拒绝'))
 if(width===1440)assert.equal((await download('[onclick="labExport()"]','experiment.csv')).split('\r\n').length,2881)
 await close();await c('.tool3[onclick="biasLab()"]');assert((await txt('#popBody')).includes('12,000'));await c('#pop .nxbtns button');await snap('bias');await close()
 await c('#lead3 .inkbtn.solid');await c('button[onclick="dossier(0)"]');assert((await txt('#popBody')).includes('692'));await c('#pop .nxitem .outline');assert((await txt('#popBody')).includes('关联提案'));await c('#pop .thin .nxaction');assert((await txt('#popBody')).includes('692'));await close()
 await tab(1);await snap('flow');await p.locator('#flowPick button').nth(1).click();assert((await txt('#flowList')).includes('同一账号'));if(width===1440){assert((await download('button[onclick^="cardNote"]','card.md')).includes('https://github.com/'));assert((await download('[onclick="pairsCSV()"]','pair.csv')).includes('https://github.com/'))}
 await p.locator('#flowPick button').last().click();assert((await txt('#flowList')).includes('658'));await c('#freshQueue button');await overflow('queue')
 await tab(2);await c('#bigNet button');assert((await p.locator('#mapRecords .thin').count())>0);await c('#mapRecords .nxaction');await close()
 await p.locator('#nx>.nxbtns button').nth(2).click();await p.locator('.mapgrid .nxbtns button').last().click();await snap('map')
 await tab(3);assert.equal(await txt('#wasOpen'),'45 / 48');assert.equal(await txt('#wasMerged'),'38 / 48');await p.locator('#rewind').fill('72');assert.equal(await txt('#wasOpen'),'43 / 48');assert.equal(await txt('#wasMerged'),'37 / 48')
 await p.locator('#paceOut button').nth(4).click();assert((await txt('#paceOut')).includes('70.7%'));await snap('replay');await p.locator('#bOptions button').nth(1).click();assert.equal(await p.locator('#bRows tbody tr').count(),5)
 await c('#bRows button');assert((await txt('#popBody')).includes('UTC'));await close()
 if(width===1440)assert.equal((await download('[onclick="bExport()"]','benchview.csv')).split('\r\n').length,65)
 await p.locator('#nx>.nxbtns button').nth(1).click();assert.equal(await p.locator('#bRows tbody tr').count(),16)
 await tab(4);await c('[onclick="auditLag()"]');await close();await snap('journal')
 if(await p.locator('#ghList .nxblue').count()){
 await c('#ghList .nxblue');await p.fill('#pProb','80');await c('#pop .nxblue');assert((await txt('#pErr')).length)
 await p.fill('#pWhy','核验时已有用例 <img src=x>');await c('#pop .nxblue');await p.reload();await tab(4);assert.equal(await p.evaluate(()=>forecasts.length),1);assert.equal(await p.locator('#nx img').count(),0)
 const back=JSON.parse(await download('[onclick="backupCalls()"]','calls.json'));assert.equal(back.predictions[0].pc,80);assert.equal(back.audit[0].score,undefined)
 await p.evaluate(()=>{localStorage.removeItem('aid2.forecast.v2')});await p.reload();await tab(4);await p.setInputFiles('#restoreCalls',{name:'calls.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(back))});await p.waitForSelector('#pop[open]');assert.equal(await p.evaluate(()=>forecasts.length),1);await close()
 }
 const out=await p.evaluate(()=>{const z={url:'x',at:100,pc:80,end:500};function test(m,c=750,state='merged'){return verdict(z,{url:'x',checked:new Date(c).toISOString(),state,merged:m?new Date(m).toISOString():''},1000).score?.toFixed(2)||'pending'}return [test(500),test(501),test(99),test(100),test(0,499,'closed'),test(0,500,'closed'),test(0,500,'open'),test(0,400,'open'),test(0,600,'unknown'),test(900,700)]});assert.deepEqual(out,['0.04','0.64','pending','pending','pending','0.64','0.64','pending','pending','pending'])
 await p.keyboard.press('Control+k');await p.fill('#nxfind','李沐');assert((await p.locator('#nxresults a').count())>0);await c('button[onclick="nxFindMore()"]');assert.equal(await p.inputValue('#term'),'李沐');await c('.nxbrand');await p.evaluate(()=>openMap(0));assert((await txt('#nx h1')).includes('证据地图'))
 await tab(5);await overflow('library');await c('button[onclick="detail(0)"]');await c('#pop .nxblue');await close();await p.locator('nav button').nth(5).click();assert.equal(await p.locator('.stream').count(),1)
 await p.locator('nav button').nth(4).click();const f=p.frameLocator('#old');await f.locator('nav button').nth(1).click();assert((await f.locator('#feeds .card').count())>10)
 console.log('done',width,errs);assert(!errs.length);await p.close()
}
}finally{await b.close()}})()

