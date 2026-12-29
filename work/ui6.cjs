const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});try{
 let p=await b.newPage({viewport:{width:1400,height:1010}}),errs=[],base=pathToFileURL(path.resolve(process.argv[2]||'work/v6')+'/').href;
 p.setDefaultTimeout(3500);
 p.on('pageerror',err=>{errs.push(err.message);console.log('ERROR',err.message)});
 let snap=n=>p.screenshot({path:'work/'+n+'.png'}),ac=(a,i)=>'[data-act="'+a+'"]'+(i?'[data-id="'+i+'"]':''),click=async(a,i)=>p.locator(ac(a,i)).first().click(),sel=(k,v)=>p.selectOption('[data-field="'+k+'"]',v),info=s=>p.innerText(s);
 await p.goto(base+'AI交流Benchmark.html');await snap('dash6');
 console.log(await info('#subtitle'));console.log((await info('.matrix6')).slice(0,400));
 for(let i=0;i<6;i++){await click('path',String(i));assert.match(await info('dialog'),/怎样继续/);await click('close')}
 await click('track','idea');await click('track','hosts');await click('track','guests');
 await click('mode','video');await snap('video6');await sel('year','2025');await sel('lang','中文');console.log((await info('#main')).slice(0,220));await click('videojump','zh25tian');assert.ok(await p.locator('dialog a[href*="6338s"]').count());await click('close');
 await click('muvid');assert.match(await info('dialog'),/硅谷/);await click('close');
 await click('mode','library');await sel('year','2022');await sel('show','TWIML');console.log((await info('#main')).slice(0,160));await click('program');await click('close');
 await click('mode','talks');for(let y of ['2022','2023','2024','2025','2026']){await sel('period',y);console.log(await info('#subtitle'));assert.equal(await p.evaluate(y=>out.talks.every(t=>t.date.startsWith(y)),y),true)}
 await p.setViewportSize({width:390,height:840});await click('mode','annual');await snap('mobile6');
 for(let k of ['annual','video','library','guests','idea','talks','feed','mine']){
 await click('mode',k);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),390,k)}
 await p.goto(base+'AI研究者与团队-关注清单和关系图.html');await p.locator('#newTalks [data-op="range"][data-key="2022"]').click();console.log('year',await p.locator('#newTalks #result').innerText());
 await p.goto(base+'AI情报工作台.html');console.log('homepage link',await p.locator('a[href="AI交流Benchmark.html"]').count());assert.deepEqual(errs,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
