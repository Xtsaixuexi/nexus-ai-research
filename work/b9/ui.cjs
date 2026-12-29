const {chromium}=require('playwright-core'),{spawn}=require('child_process'),assert=require('assert/strict'),path=require('path'),{pathToFileURL}=require('url');
(async()=>{const dir=path.resolve(process.argv[2]||'work/v9');let child;const b=await chromium.launch({channel:'chrome',headless:true});try{
 const p=await b.newPage({viewport:{width:1390,height:985}});p.setDefaultTimeout(8000);let errs=[];p.on('pageerror',e=>{errs.push(e.message);console.log('JS ERROR',e.message)});
 const shot=async n=>p.screenshot({path:__dirname+'/'+n+'.png'});const check=async()=>assert(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
 const nav=async k=>{await p.click('nav a[href="#'+k+'"]');await p.waitForSelector('nav a.on[href="#'+k+'"]');await check()};
 await p.goto(pathToFileURL(dir+'/BGE全量检索.html').href);await check();await shot('home');await p.locator('[data-jump]').click();await p.waitForSelector('.ranks');await shot('rank');
 assert((await p.innerText('.qbox')).includes('35,802'));assert((await p.innerText('.qbox')).includes('16、15'));await p.click('[data-compare]');assert((await p.innerText('.qbox')).includes('24、21'));await p.click('[data-page="1"]');assert.equal(await p.innerText('.ranks tbody tr:first-child td:first-child'),'11');
 await p.selectOption('#subset','lost');assert.equal(await p.locator('#question option').count(),8);
 await p.locator('[data-pool="fb"]').click();await p.selectOption('#year','2024');assert.equal(await p.locator('#question option').count(),3);
 await p.locator('[data-pool="fa"]').click();await p.selectOption('#subset','multi');assert(await p.locator('#results').isHidden());
 await nav('video');await p.waitForSelector('.ranks');assert((await p.innerText('.ranks')).includes('Cliff'));await nav('live');
 await p.setViewportSize({width:375,height:800});for(let k of ['home','rank','video','live']){await nav(k);if(k==='home')await shot('small')}
 await p.setViewportSize({width:1390,height:985});await p.goto(pathToFileURL(dir+'/AI金融访谈研究台.html').href+'#lab');assert.equal(await p.locator('.ref').count(),12);await check();await p.click('.hero a[href="BGE全量检索.html"]');await p.waitForSelector('.numbers');
 console.log('static PASS');
 child=spawn('python',['-B','-X','utf8',dir+'/radar/bge_live.py','--cache',path.resolve('work/b9'),'--no-browser'],{windowsHide:true,stdio:['ignore','pipe','pipe']});child.stderr.on('data',d=>console.log(d.toString().slice(0,125)));
 const u=await new Promise((ok,fail)=>{child.stdout.once('data',v=>ok(v.toString().split(/\r?\n/)[0]));child.once('exit',()=>fail(Error('Server start failed')))});
 await p.goto(u);for(let [k,q,n] of [['cal','微软 2026年第二季度营业利润',356],['sec','Meta 经营现金流',356],['video','量化投资使用机器学习，怎样防止过拟合？',143],['fb','What is 3M operating income in 2022?',168],['fa','What is the fiscal 2024 revenue?',34]]){
 await p.selectOption('#which',k);await p.fill('#query',q);await p.click('#form button');await p.waitForFunction(()=>document.getElementById('status').innerText.startsWith('已与')||document.getElementById('status').innerText.includes('未能'),null,{timeout:20000});const result=await p.innerText('#status');console.log(k,result);assert(result.includes(String(n)));await check();if(k==='video')await shot('live')
 }
 assert.deepEqual(errs,[]);console.log('live PASS')
}finally{if(child)child.kill();await b.close()}})().catch(e=>{console.log(e.message.slice(0,220),e.stack.slice(-280));process.exitCode=1})
