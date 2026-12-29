const {chromium}=require('playwright-core'),assert=require('assert'),path=require('path'),{pathToFileURL}=require('url'),mode=process.argv[2]||'before',root=process.argv[3]||'sandbox'
;(async()=>{let b=await chromium.launch({channel:'chrome',headless:true})
try{
let p=await b.newPage(),errors=[]
p.on('pageerror',x=>errors.push(x.message))
p.setDefaultTimeout(2000)
await p.goto(pathToFileURL(path.resolve(__dirname,root,'AI前沿总览.html')).href+'#sources')
let counts=await p.evaluate(()=>({yt:document.querySelectorAll('main a[href*="youtube.com/@"]').length,credentials:safe('https://abc@site.com/p'),password:safe('https://abc:pw@site.com/'),bad:safe('https://host\\@evil.test'),at:safe('https://www.youtube.com/@AIatMeta/videos'),spaces:safe('https://www.youtube.com/@AIat Meta/videos')}))
console.log('links',counts)
if(mode==='after')assert.deepStrictEqual(counts,{yt:9,credentials:false,password:false,bad:false,at:true,spaces:false})
async function sample(m){
 let html=require('fs').readFileSync(path.resolve(__dirname,root,'AI前沿总览.html'),'utf-8'), re=/<script type="application\/json" id="data">([\s\S]*?)<\/script>/, d=JSON.parse(re.exec(html)[1]);
 if(m==='warning'){d.pulse.warning='Fixture failed';d.pulse.stats=[];d.pstats[0][2]='Missing podcast'}
 if(m==='aged'){d.pulse.rows=d.pulse.rows.filter(x=>x.base);d.pulse.stats=[];d.pulse.ok=0;d.pulse.added=0;d.pulse.attempted=0;d.pulse.stamp='2027-02-28T09:04:00+00:00'}
 if(m==='same'){d.pulse.added=0;d.pulse.ok=0;d.pulse.attempted=0;d.pulse.addedIds=[];d.pulse.readIds=[]}
 if(m==='partial'){d.pulse.rows[0].error='Fixture Timeout';d.pulse.rows[0].cur=d.pulse.rows[0].prev;d.pulse.rows[0].prev=null;d.pulse.ok--;d.pulse.stats=[]}
 if(m==='supplement'){d.items[0].change='补充来源';d.items[0].live=true}
 let fp=path.resolve(__dirname,'fixture-'+m+'.html')
 require('fs').writeFileSync(fp,html.replace(re,()=>'<script type="application/json" id="data">'+JSON.stringify(d).replaceAll('<','\\u003c')+'</script>'));await p.goto(pathToFileURL(fp).href+'#sources')
 await p.waitForTimeout(80)
}
for(let test of ['warning','aged','same','partial','supplement']){
 await p.reload();await sample(test)
 async function nav(k){await p.evaluate(v=>location.hash=v,k);await p.waitForTimeout(40)}
 let state={}
 await nav('home')
 state.alert=await p.locator('main a[href="#sources"]').first().textContent()
 await nav('sources')
 state.miss=await p.locator('main').innerText().then(s=>s.includes('未记录来源异常'))
 state.err=await p.locator('main').innerText().then(s=>s.includes('Fixture Timeout'))
 if(test==='supplement'){await nav('home');await p.locator('[data-k="changed"]').click();state.n=await p.locator('#view .entry').count();console.log(test,state);if(mode==='after')assert.equal(state.n,2);continue}
 await nav('pulse')
 state.xstats=await p.locator('main .stats').innerText()
 state.xlen=await p.locator('#view .entry').count()
 state.xdesc=await p.locator('#view .meta.pad').innerText()
 if(test==='aged'){await p.locator('#view [data-a=star]').first().click();state.fav=await p.locator('#backup b').innerText();await p.locator('#xs').fill('@thsottiaux');state.matches=await p.locator('#view .entry').count()}
 await p.locator('[data-k=moves]').click()
 state.moves=await p.locator('#view .entry').count()
 await p.locator('[data-k=added]').click()
 state.added=await p.locator('#view .entry').count()
 console.log(test,JSON.stringify(state))
 if(mode==='after'&&test==='warning'){assert.equal(state.moves,0);assert.equal(state.added,0);assert(state.alert.includes('2'));assert(!state.miss)}
 if(mode==='after'&&test==='aged'){assert.equal(state.xlen,8);assert.equal(state.fav,'1');assert.equal(state.matches,1);assert(state.xdesc.includes('8'))}
 if(mode==='after'&&test==='same'){assert.equal(state.moves,0);assert.equal(state.added,0)}
 if(mode==='after'&&test==='partial'){assert(!state.miss);assert(state.err)}
}
console.log('page errors',errors)
assert.equal(errors.length,0)
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})

