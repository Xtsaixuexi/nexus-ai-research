const {chromium}=require('playwright-core'),assert=require('node:assert/strict'),fs=require('node:fs')
const path=require('node:path'),{pathToFileURL}=require('node:url')
;(async()=>{const b=await chromium.launch({channel:'chrome',headless:true})
try{
await Promise.all([1440,1024,390,320].map(async width=>{
const p=await b.newPage({viewport:{width,height:945},acceptDownloads:true})
const errors=[]
p.on('pageerror',e=>{errors.push(e.stack);console.log(e.stack.slice(0,420))})
p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
p.setDefaultTimeout(5200)
const loc=s=>p.locator(s), c=s=>loc(s).first().click(),title=()=>loc('#popTitle').innerText(),txt=s=>loc(s).innerText()
const nav=k=>loc('#nxlinks button').nth(k).click(),close=()=>p.keyboard.press('Escape')
const down=async s=>{let [d]=await Promise.all([p.waitForEvent('download'),c(s)]);return fs.readFileSync(await d.path(),'utf-8').replace(/^\uFEFF/,'')}
const shot=s=>[390,1440].includes(width)?p.screenshot({path:'work/nx3-'+s+width+'.png'}):null
const upload=(sel,obj)=>loc(sel).setInputFiles({name:'example.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(obj))})
const fit=async name=>{const size=await p.evaluate(()=>[document.documentElement.scrollWidth,...Array.from(document.querySelectorAll('dialog[open]'),x=>x.scrollWidth-x.clientWidth)]);assert.ok(size[0]<=width&&!(size[1]>3),name+'/'+width+' overflow '+size)}
try{
await p.goto(pathToFileURL(path.resolve(process.argv[2]||'work/v4','AI情报工作台.html')).href)
await c('.demoTrace');assert.match(await txt('#traceResult'),/66.7%/);await close();await c('[onclick="changeLead(0)"]');await c('.costgraphic');await loc('#amt5x1').fill('0');assert.match(await txt('#costout'),/无法估算/);await loc('#amt5x1').fill('120');assert.match(await txt('#costout'),/100%/);await close()
await c('.inter3');assert.match(await title(),/9 个名字/);await fit('overlap');await shot('overlap');await c('#popBody .irTitle');assert.match(await txt('#popBody'),/9 个署名/);await close()
await nav(1);assert.equal(await loc('.central3').count(),3)
await c('.verb3:nth-last-child(1)');assert.match(await txt('.proof3.on'),/Meta/);await c('.central3');assert.match(await title(),/李沐/);await close()
await c('.modes3 button:last-child');assert.equal(await loc('.leg3').count(),2)
await c('.modes3 button:first-child')
await c('.pathRow3:nth-of-type(2)');assert.match(await txt('#atSide'),/Aston/)
let note=await down('[onclick="pathNote()"]');assert.match(note,/Aston/);assert.match(note,/https:/)
assert.equal((await down('[onclick="edgeCSV()"]')).trim().split('\n').length,await p.evaluate(()=>A.edges.length+1))
await c('.atcontrol3 button');assert.equal(await loc('#from3').inputValue(),'meta')
await c('#scope3 button:nth-child(2)');assert.match(await txt('#atPlot'),/没有找到/)
await c('#pairpick button:nth-child(5)');assert.equal(await loc('.long3').count(),1);await fit('path5')
await c('#pairpick button:nth-child(3)');await fit('path4')
await c('.sub3 button:nth-child(3)');await c('#nx .nxbtns button[onclick*="nxTrack=1"]');assert.equal(await loc('.sub3').count(),1)
await c('.sub3 button:nth-child(2)');await c('[onclick="footprintDetail(0)"]');assert.match(await title(),/Robotcell/);await fit('footprints');await c('#popBody .irTitle');assert.match(await txt('#popBody'),/3 个仓库/);await close()
assert.ok(await p.evaluate(()=>W.echo.every(t=>{const x=D.items.find(x=>x.url===t.url),fallback=t.pool.map(i=>D.items[i]).find(v=>v.ref===t.url);return x?citationTitle(t)===x.title:fallback?fallback.title.endsWith(citationTitle(t)):citationTitle(t).includes(new URL(t.url).hostname)})))
await p.keyboard.press('Control+k');await loc('#nxfind').fill('Zhenwei Wang');await c('#nxresults .irTitle');assert.match(await title(),/共同署名|原始证据/);await close()
await nav(2);await loc('#decide3').selectOption('已做实验');await c('.sub3 button:nth-child(2)')
let backup=JSON.parse(await down('[onclick="noteBackup()"]'));assert.equal(backup.notes[0].stage,'已做实验')
await c('[onclick="readStory(12)"]')
let body='我会重新核验。<img src=x onerror=alert(1)>'
await loc('#thought3').fill(body)
assert.ok((await down('[onclick="exportStudy(12)"]')).includes(body))
await p.reload();await nav(2);assert.equal(await loc('#thought3').inputValue(),body);await c('.sub3 button:nth-child(2)')
await upload('#noteInput',backup);await loc('#pop[open]').waitFor();assert.match(await txt('#popBody'),/新增 0/);await close()
assert.equal(await loc('#nx img').count(),0)
backup=JSON.parse(await down('[onclick="noteBackup()"]'));assert.equal(backup.notes[0].body,body)
await p.evaluate(()=>{localStorage.removeItem(memKey)});await p.reload();await nav(2);await c('.sub3 button:nth-child(2)')
await upload('#noteInput',backup);await loc('#pop[open]').waitFor();assert.match(await txt('#popBody'),/新增 1/);await close()
await nav(4);await c('[onclick="traceLab()"]');assert.match(await txt('#traceResult'),/66.7%/);await fit('trace');await shot('lab')
await c('input[value="started"]');assert.match(await txt('#traceResult'),/100.0%/)
let data=JSON.parse(await down('[onclick*="trace-example"]'));assert.equal(data.length,30)
data[0].output='<img src=x onerror=alert(1)>'
await upload('#traceUpload',data);await p.waitForFunction(()=>trMode==='local')
const groups=await down('[onclick="saveTrace()"]');assert.ok(!groups.includes('<img')&&groups.includes('本地导入'))
await upload('#traceUpload',[null]);await p.waitForFunction(()=>el('traceError').textContent.length>1);assert.equal(await p.evaluate(()=>trRows.length),30);await close()
const tally=await p.evaluate(()=>{
 const bad=[]
 for(let i=0;i<chapters.length;i++){readStory(i);if(!el('thought3')||document.documentElement.scrollWidth>innerWidth)bad.push(i)}
 for(let i=0;i<W.groups.length;i++){readGroup(i);if(document.documentElement.scrollWidth>innerWidth)bad.push('g'+i)}
 for(let k of Object.keys(people))entity(k)
 for(let i=0;i<D.items.length;i++)nxCard(i)
 for(let i=0;i<A.talks.length;i++)talkDetail(i)
 for(let i=0;i<6;i++){routeTo(...quickPairs[i].slice(0,2));if(el('atPlot').innerHTML.includes('NaN'))bad.push('p'+i)}
 return bad
})
assert.deepEqual(tally,[]);assert.deepEqual(errors,[]);console.log('PASS new UI',width,'px')
} catch(err){console.log('ERROR',width,err.message.slice(0,600),err.stack.split('\n').slice(-4).join(' '));process.exitCode=1}
finally{await p.close()}
}))}finally{await b.close()}})()
