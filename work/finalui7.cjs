const {chromium}=require('playwright-core'),{pathToFileURL}=require('url'),path=require('path'),assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{
const p=await b.newPage({viewport:{width:1400,height:930}});p.setDefaultTimeout(5000);
let errors=[];p.on('pageerror',e=>{errors.push(e.message);console.log('ERR',e.message)});
const url=f=>pathToFileURL(path.resolve(process.argv[2]||'work/v7',f+'.html')).href,home=url('AI论文与思想追踪');
const go=async n=>{await p.locator('nav a[href="#'+n+'"]').click();await p.waitForSelector('nav a.on[href="#'+n+'"]')};
const shot=async name=>p.screenshot({path:'work/'+name+'.png'});
const check=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
await p.goto(home);await shot('dash7');await check();assert((await p.locator('.story').innerText()).includes('363 天'));assert.equal(await p.locator('.item').count(),15);
await p.locator('[data-paper]').click();assert.equal(await p.locator('.result').count(),1);await p.locator('.result a[href="#cases=0"]').click();await p.waitForSelector('.story');
await p.locator('#chooseCase').selectOption('positive');assert.equal(await p.locator('.item').count(),6);
await p.locator('[data-case="10"]').click();assert((await p.locator('.story').innerText()).includes('收稿'));
await go('papers');await shot('matrix7');assert.equal(await p.locator('[data-cell]').count(),78);
await p.locator('[data-cell="JMLR|2023"]').click();await p.locator('#query').fill('PaLM: Scaling');assert.equal(await p.locator('.result').count(),1);assert((await p.locator('.result').innerText()).includes('被引未收录'));
await p.locator('#clear').click();await p.locator('#query').fill('10.1038/S41586-025-09833-Y');assert.equal(await p.locator('.result').count(),1);await p.locator('#query').fill('');await p.locator('#sort').selectOption('pct');await p.locator('[data-page="1"]').first().click();assert((await p.locator('.pager').first().innerText()).includes('2 /'));
await go('edges');assert.equal(await p.locator('.item').count(),10);await p.locator('[data-edge="9"]').first().click();assert((await p.locator('.flow').innerText()).includes('AlphaDev'));
await go('topic');await p.locator('#topic').selectOption('world');await p.locator('[data-year="2024"]').click();await shot('topic7');await p.locator('summary').filter({hasText:'逐刊核查'}).click();assert.equal(await p.locator('[data-spread]').count(),50);await p.locator('[data-spread]').first().click();assert.equal(await p.locator('#tag').inputValue(),'world');await go('topic');await p.locator('[data-year="2024"]').click();await p.locator('[data-browse]').click();assert.equal(await p.locator('#yr').inputValue(),'2024');
await go('tests');await p.locator('[data-test="3"]').click();assert.equal(await p.locator('tbody tr').count(),8);await shot('play7');await p.locator('tbody a').first().click();await p.waitForSelector('.plot');
await p.setViewportSize({width:375,height:820});for(let name of ['cases','papers','edges','topic','tests']){await go(name);await check();if(name==='cases')await shot('phone7')}
await p.setViewportSize({width:1400,height:930});await p.goto(url('AI交流Benchmark'));await check();await shot('bench7');await p.locator('nav button').filter({hasText:'技术观点'}).click();await p.waitForSelector('a[href*="#topic="]');await p.locator('nav button').filter({hasText:'单期对话'}).click();await p.waitForSelector('#detail a[href*="AI论文与思想追踪"]');console.log('nav',await p.locator('nav').innerText());
await p.locator('header a[href="AI论文与思想追踪.html"]').click();await p.waitForSelector('.story');await p.goto(url('AI情报工作台'));console.log('studio links',await p.locator('a[href="AI论文与思想追踪.html"]').count());
console.log('done',errors);assert.deepEqual(errors,[]);
}finally{await b.close()}})().catch(e=>{console.error(e.message,e.stack?.split('\n').slice(1,3));process.exitCode=1});

