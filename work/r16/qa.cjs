const {chromium}=require('playwright-core'),p=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL}=require('url');
(async()=>{
let b=await chromium.launch({channel:'chrome',headless:true});try{
let base=pathToFileURL(p.resolve(__dirname,process.argv[2]||'stage','AI前沿总览.html')).href,err=[]
async function page(w=1390,h=940){let x=await b.newPage({viewport:{width:w,height:h},acceptDownloads:true});x.setDefaultTimeout(5000);x.on('pageerror',e=>{console.error(e);err.push(e.message)});return x}
let x=await page(),snap=(name)=>x.screenshot({path:p.resolve(__dirname,name+'.png')}),click=s=>x.locator(s).first().click(),cnt=s=>x.locator(s).count()
const go=async(k)=>{await x.goto(base+'#'+k);await x.waitForTimeout(120);let diff=await x.evaluate(()=>document.documentElement.scrollWidth-innerWidth);console.log(k,await x.locator('main h1').first().innerText(),diff);assert(diff<=1)}
await go('home');await snap('home')
await click('[data-a=star]');await click('#backup');assert(await cnt('dialog .entry'));await click('.close')
await click('button[data-k="changed"]');assert.equal(await cnt('#view .entry'),1)
await go('pulse');assert.equal(await cnt('#view .entry'),8);await click('[data-k=moves]');assert.equal(await cnt('#view .entry'),12);await snap('pulse')
await go('topic/audit');await snap('topic');await x.fill('#note','调试记录');await click('[data-a=save]');await go('topic/voice');await go('topic/audit');assert.equal(await x.inputValue('#note'),'调试记录')
await go('verify');await x.fill('#prob-orcl27q3','60');await click('[data-a=lock]');assert.equal(await cnt('#prob-orcl27q3'),0);await snap('verify')
await click('#backup');let wait=x.waitForEvent('download');await click('[data-a=export]');let file=await wait;await file.saveAs(p.resolve(__dirname,'save.json'));await click('.close')
await x.evaluate(()=>localStorage.clear());await x.reload();await click('#backup');await x.locator('#up').setInputFiles(p.resolve(__dirname,'save.json'));await x.waitForTimeout(100);assert((await x.innerText('dialog')).includes('导入完成'));await click('.close');assert.equal(await cnt('#prob-orcl27q3'),0)
await x.clock.install({time:new Date('2027-04-11T14:12:00Z')});await x.reload();await click('[data-a=resolve]');await x.selectOption('#result','1');await x.fill('#source','https://example.org/fake');await x.fill('#reason','仅用作测试');await click('[data-a=close]');assert((await x.innerText('.stats')).includes('0.160'))
await go('search');await snap('search');await x.locator('#pairlist button').filter({hasText:'45'}).first().click();await click('[data-a=gold]');assert(await cnt('#rank45'));await click('button[data-k=queries]');await go('sources');await snap('sources')
for(let a of await x.locator('a').evaluateAll(as=>as.map(a=>a.href).filter(u=>u.startsWith('file:'))))assert(fs.existsSync(require('url').fileURLToPath(a)),a)
for(let url of ['AI情报工作台.html','AI交流Benchmark.html','X热帖Benchmark/X热帖Benchmark.html#study/287687']){await x.goto(new URL(url,base).href);await x.waitForTimeout(200);console.log(url,await cnt('a[href*="前沿总览"]'));assert(await cnt('a[href*="前沿总览"]'))}
x=await page(390,844);for(let k of ['home','pulse','topic/audit','verify','search','sources']){await go(k);if(k==='home'||k==='search')await snap(k+'mobile')}
assert(!err.length);console.log('UI OK')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
