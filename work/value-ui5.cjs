const {chromium}=require('playwright-core'), assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true}),base=pathToFileURL(path.resolve(process.argv[2]||'work/v5')+'/').href;
 try{
 let page=await browser.newPage({viewport:{width:1400,height:950}}),errs=[];
 page.setDefaultTimeout(3500);
 page.on('pageerror',x=>{console.log(x);errs.push(x.message)});
 const click=s=>page.locator(s).first().click(),get=s=>page.locator(s).first().innerText(),fill=(s,v)=>page.locator(s).first().fill(v),act=(a,id='')=>'[data-act="'+a+'"]'+(id?'[data-id="'+id+'"]':'');
 const snap=async f=>await page.screenshot({path:'work/'+f+'.png'});
 await page.goto(base+'AI交流Benchmark.html');await snap('board5');
 console.log(await get('#subtitle'),await get('#hero'),(await get('#detail')).slice(0,250));assert.equal(errs.length,0)
 await click(act('mode','idea'));console.log(await page.evaluate(()=>out.idea.map(t=>[t.title,t.s.toFixed(1),t.tier,t.n,t.top,t.shows,t.span])));
 await click(act('select','voice'));assert.match(await get('#detail'),/还剩 0 期/);
 await click(act('mode','guests'));await click(act('mode','hosts'));await click(act('mode','guests'));await fill('#query','李沐');assert.match(await get('#list'),/没有/);await click('#period '+act('days','0'));assert.match(await get('#list'),/李沐/);
 await fill('#query','');await click('#period '+act('days','90'));
 await click(act('mode','talks'));await click(act('select','lex507'));await click('#detail '+act('pin'));await click(act('log','lex507'));await page.selectOption('[name=good]','yes');await fill('[name=mins]','30');await fill('[name=note]','验证工具选择');await click('#form .main');await page.reload();await click(act('mode','mine'));assert.match(await get('#main'),/2.0 期/);
 await click(act('mode','talks'));await click(act('select','sm'));await click(act('log','sm'));await page.selectOption('[name=good]','no');await fill('[name=mins]','15');await fill('[name=note]','No useful idea');await click('#form .main');await click(act('mode','mine'));assert.match(await get('#main'),/AUC/);await click(act('signal','关注相关'));assert.match(await get('#main'),/按关注项/);
 await click(act('mode','feed'));await click(act('tab','events'));await page.selectOption('#filter','状态与关联');assert.match(await get('#main'),/open|closed/);await click(act('tab','xrows'));await click(act('tab','signals'));await click(act('tab','casts'));await page.selectOption('#filter','待核对');await click('#detail '+act('new'));
 await fill('[name=guests]','Test Name');await fill('[name=hosts]','Example Host');await fill('[name=cue]','1:09');await fill('[name=what]','Test what');await fill('[name=ask]','Test Ask');await fill('[name=claim]','Test Claim');await fill('[name=why]','Test reason');await page.selectOption('[name=idea]','tool');for(let i=0;i<5;i++)await page.selectOption('[name=s'+i+']','1');
 await page.check('[name=confirm]');await click('#form .main');assert.match(await get('#detail'),/Test Name/);
 await click(act('rules'));await fill('[name=w0]','18');await click('#form .main');await page.selectOption('#preset','读博选题');
 const download=async (a,n)=>{let [d]=await Promise.all([page.waitForEvent('download'),click(act(a))]);await d.saveAs('work/'+n)};
 await download('export','test5.csv');await click(act('backup'));await download('json','test5.json');await page.locator('#file').setInputFiles('work/test5.json');await click(act('import'));assert.equal(await page.locator('dialog:visible').count(),0)
 await page.setViewportSize({width:390,height:840});await click(act('mode','guests'));await page.evaluate(()=>scrollTo(0,0));await snap('board5m')
 for(const m of ['guests','idea','talks','feed','mine']){await click(act('mode',m));assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390)}
 await page.goto(base+'AI情报工作台.html');console.log('board link',await page.locator('a[href="AI交流Benchmark.html"]').count());await click('a[href="AI交流Benchmark.html"]');assert.equal(errs.length,0);console.log("PASS")
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

