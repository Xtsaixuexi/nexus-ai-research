const {chromium}=require('playwright-core'),path=require('path'),fs=require('fs'),assert=require('assert');
(async()=>{let b=await chromium.launch({channel:'chrome',headless:true})
try{
const p=await b.newPage(),err=[];p.on('pageerror',e=>err.push(e.message));p.setDefaultTimeout(5000)
let n=0;
await p.route('http://127.0.0.1:32178/demo/**',async r=>{try{
if(r.request().method()==='GET')return await r.fulfill({status:200,contentType:'text/html; charset=utf-8',body:fs.readFileSync(path.join(__dirname,'stage/AI前沿总览.html'))})
let i=++n;await new Promise(resolve=>setTimeout(resolve,i===1?10:650));if(i===2)return await r.fulfill({status:400,json:{error:'测试响应'}});await r.fulfill({json:{rows:[{id:'abcd',type:'快照 · 论文',url:'https://example.org',date:'2026-01-01',rank:1,title:'mock '+i,text:'stub',score:.65}]}})}catch{}})
await p.goto('http://127.0.0.1:32178/demo/index.html#search')
let ask=async()=>{await p.fill('#query','测试');await p.click('#ask button')}
await ask();await p.waitForSelector('#view .title:text("mock 1")');await p.selectOption('#rt','快照 · 论文');await ask();await p.waitForSelector('main .status');assert(await p.locator('#view .entry').count()>1)
await ask();await p.click('[data-a=pair][data-k="1"]');await p.waitForTimeout(900);assert(!(await p.innerText('#view')).includes('mock 3'));assert(await p.locator('#view .entry').count()>1);assert(!await p.isDisabled('#ask button'))
assert(!err.length,err.toString());console.log('PASS reset stale filters, rejection and request cancellation',n)
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})

