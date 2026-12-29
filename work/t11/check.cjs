const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const v=path.resolve(__dirname,process.argv[2]||'../v11','抖音思考短片'),url=pathToFileURL(v+'/录音与寄语Benchmark.html').href;
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true,args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']});try{
const p=await b.newPage({viewport:{width:1440,height:950}});p.setDefaultTimeout(8000);let errors=[];p.on('pageerror',err=>{console.log(err.message);errors.push(err.message)});p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errors.push(r.url())});p.on('dialog',d=>d.accept())
const goto=async h=>{await p.goto(url+'#'+h);await p.waitForTimeout(185)};
const shot=async n=>p.screenshot({path:__dirname+'/'+n+'.png'});
await p.goto(url);await p.locator('#mic').waitFor();await shot('studio');assert.equal(await p.locator('.list button').count(),42)
await p.locator('#search').fill('费德勒');await p.locator('.list button').first().click();await p.waitForFunction(()=>location.hash==='#studio/39');
await p.locator('#sample').evaluate(a=>a.play());await p.waitForTimeout(460);assert(await p.evaluate(()=>document.querySelector('#sample').currentTime>0))
await p.locator('#timer').click();await p.waitForTimeout(360);await p.keyboard.press('Space');await p.waitForTimeout(320);await p.locator('#stop').click();await p.waitForSelector('#takes .take');
let txt=await p.locator('#takes a').first().evaluate(async a=>await (await fetch(a.href)).text());assert(txt.includes('00:00:00,000')&&txt.includes('要是明天')&&txt.includes('松口气'));
await p.locator('#rewrite').click();await p.locator('#custom').fill(['自己改的开头。','自己改的结尾。'].join(String.fromCharCode(10)));await p.locator('#apply').click();assert((await p.locator('#tele').innerText()).includes('自己改的'));
await p.locator('#mic').click();await p.locator('#next:enabled').waitFor();await p.waitForTimeout(540);await p.keyboard.press('Space');await p.waitForTimeout(600);await p.locator('#stop').click();let wav=await p.locator('#takes audio').first().evaluate(async a=>{let z=await(await fetch(a.src)).arrayBuffer();return [String.fromCharCode(...new Uint8Array(z.slice(0,4))),z.byteLength,a.duration]});console.log('synthetic input',wav);assert.equal(wav[0],'RIFF');assert(wav[1]>10000);assert((await p.locator('#takes a[download$=srt]').first().evaluate(async a=>(await fetch(a.href)).text())).includes('自己改的结尾'))
await goto('quotes');await p.locator('.card').first().waitFor();assert.equal(await p.locator('.card').count(),67);await shot('quotes');await p.locator('#query').fill('施一公');assert.equal(await p.locator('.card').count(),1);await p.locator('.card a[href^="#studio"]').first().click();await p.waitForFunction(()=>location.hash==='#studio/35');
await goto('blind');assert.equal(await p.locator('[data-win]').count(),3);await shot('blind');await p.locator('[data-win="0"]').click();await p.locator('#undo').click();await p.locator('[data-win="1"]').click();await p.locator('#advance').click();await p.locator('#published summary').click();
for(let [k,val] of Object.entries({day:'2026-03-01',views:'250',finish:'145',likes:'10'}))await p.locator('[name='+k+']').fill(val);await p.locator('#post button').click();assert((await p.locator('#published').innerText()).includes('58.0%'))
await goto('eval');await shot('eval');assert.equal(await p.locator('[data-q]').count(),12);await p.locator('[data-q="4"]').click();
for(let width of [390,768,1120]){
 await p.setViewportSize({width,height:850});for(let h of ['studio/42','quotes','blind','eval']){await goto(h);if(width===390&&h.includes('studio'))await shot('small');let dims=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth]);assert(dims[1]<=dims[0]+1,h+' '+dims)}}
assert.deepEqual(errors,[]);console.log('PASS')
}finally{await b.close()}})()


