const {chromium}=require('playwright-core'),p=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict')
const base=pathToFileURL(p.resolve(__dirname,'../r16/stage/AI前沿总览.html')).href,fail=[],report=(...a)=>console.log(...a)
function eq(a,b,label){try{assert.deepEqual(a,b,label)}catch(e){fail.push(label+' '+JSON.stringify([a,b]).slice(0,250))}}
async function run(b,mobile){
 const w=mobile?390:1390,h=mobile?844:940,context=await b.newContext({viewport:{width:w,height:h},isMobile:mobile,hasTouch:mobile,acceptDownloads:true}),x=await context.newPage()
 await context.route(/^https?:\/\//,r=>r.abort())
 x.on('pageerror',e=>{report('PAGE',w,e.message);fail.push('JS '+w+' '+e.message)})
 x.setDefaultTimeout(4000)
 let goto=async k=>{await x.goto(base+'#'+k);await x.waitForTimeout(65)}, l=s=>x.locator(s), get=async s=>l(s).first().innerText(), select=async(s,t)=>l(s).selectOption(t),
 opt=async s=>l(s+' option').evaluateAll(a=>a.map(v=>v.value)),press=async(a,k)=>l('main [data-a="'+a+'"][data-k="'+k+'"]').first().click(),check=async(k)=>{let z=await x.evaluate(()=>({over:document.documentElement.scrollWidth-innerWidth,w:innerWidth,limited:[...document.querySelectorAll('main .scroll')].filter(e=>e.clientWidth<e.scrollWidth).length,bad:/\b(?:undefined|NaN|Infinity)\b/.test(document.querySelector('main').innerText)}));eq(z.over,0,k+' document overflow');eq(z.bad,false,k+' invalid number');return z}
 await goto('analysis');let targets=await l('#analysis .datanav a').evaluateAll(a=>a.map(v=>v.getAttribute('href').slice(10)))
 report('tabs',w,targets);eq([...targets].sort(),['bge','feed','finance','ideas','pulse'],'tabs')
 for(let k of targets)try{
  await l('.datanav a[href="#analysis/'+k+'"]').click()
  await l('.datanav a.on[href="#analysis/'+k+'"]').waitFor()
  let measure=await check(k);await x.evaluate(()=>window.scrollTo(0,0))
  await x.screenshot({path:p.join(__dirname,'ana_'+k+(mobile?'_mobile':'')+'.png'),fullPage:true})
  const btn=l('[data-a=datajson]'),tkey=({pulse:'x',ideas:'journals',feed:'source'})[k]||k
  const job=x.waitForEvent('download');await btn.click()
  let download=await job;let buffer=[]
  for await(let buf of await download.createReadStream())buffer.push(buf)
  let file=Buffer.concat(buffer),json=JSON.parse(file.toString('utf8').replace(/^\uFEFF/,'')),raw=await x.evaluate(t=>{let d=JSON.parse(document.querySelector('#data').textContent);return {stamp:d.stamp,data:d.analytics[t],...t==='finance'?{panel:d.panel}:{}}},tkey)
  eq(JSON.stringify(raw.data)===JSON.stringify(json.data),true,k+' data');eq(json.stamp,raw.stamp,k+' stamp')
  if(k==='finance')eq(JSON.stringify(raw.panel)===JSON.stringify(json.panel),true,k+' panel')
  await download.delete()
  report('OK JSON',w,k,file.length,measure)
  if(k==='finance'){
   let all=await opt('#scope'),values=[]
   for(let key of all){
    await select('#scope',key)
    let axis=await x.evaluate(()=>{
      let s=document.querySelector('.plotwrap svg'), labels=[...s.querySelectorAll('text')].map(t=>({s:t.textContent,b:t.getBBox()})), a=labels.filter(t=>t.s.includes('Q')),v=labels.filter(t=>!t.s.includes('Q')),bar=s.querySelector('rect').getBBox()
      return {outside:labels.filter(t=>t.b.x<0||t.b.x+t.b.width>s.viewBox.baseVal.width).map(v=>v.s),overlap:v.some(t=>t.b.x+t.b.width>=bar.x),crowded:a.some((t,i)=>i&&t.b.x<=a[i-1].b.x+a[i-1].b.width)}
    })
    if(process.argv.includes('--axes'))eq(axis,{outside:[],overlap:false,crowded:false},'axes '+key+' '+w)
    let rows=Object.entries(json.panel).filter(([t])=>t!==key).map(([t,v])=>v.at(-1)),net=rows.reduce((s,v)=>s+v.ocf-v.cash,0)
    let shown=(await get('.bigNum')).replaceAll(',','');eq(+shown,+(net/100).toFixed(2),'finance '+key);values.push(shown)
   }
   await press('metric','ratio');eq(await l('.plotwrap circle').count(),19,'ratio points')
   await l('[data-qi="0"]').focus();eq((await get('#qdetail')).includes('2022Q1'),true,'focus start')
   await l('[data-qi="18"]').click();eq((await get('#qdetail')).includes('2026Q3'),true,'click last')
   await press('exclude','ALL');eq(await l('#scope').inputValue(),'ALL','switch back')
   await press('metric','net');eq(await l('.plotwrap circle').count(),0,'bars');report('finance',w,values)
  }else if(k==='ideas'){
   let years=await opt('#yy'),values=new Set
   for(let weight of ['eq','pool']){await press('weight',weight)
    for(let q of years){await select('#yy',q);eq(await l('#yy').inputValue(),q,'year');let table=l('#analysisbody .card').nth(1).locator('tbody');eq(await table.locator('tr').count(),8,'8 theme rows');values.add(await table.innerText())}
   }
   eq(values.size,years.length*2,'ideas filter');report('ideas',w,years,values.size)
  }else if(k==='pulse'){
   let rows=json.data.rows,sorts=await opt('#xpOrder'),limits=json.data.groups.map(g=>g.min)
   for(let min of limits){
    await press('floor',String(min))
    for(let by of sorts){await select('#xpOrder',by);let expected=rows.filter(q=>q.views>=min).sort((a,b)=>b[by]-a[by]).map(q=>q.url),actual=await l('#analysisbody table').first().locator('tbody tr td a').evaluateAll(a=>a.map(v=>v.getAttribute('href')));eq(actual,expected,'X sort '+min+' '+by)}
   }
   report('pulse',w,sorts,limits)
  }else if(k==='feed'){
   let groups=await opt('#srcgrp'),counts=[]
   for(let group of groups){await select('#srcgrp',group)
    let table=l('#analysisbody section').nth(1).locator('tbody')
    let count=await table.locator('tr').count();eq(count,json.data.rows.filter(v=>!group||v.group===group).length,'source '+group);counts.push(count)
    if(!group)eq(await table.locator('a[href*="youtube.com/@"]').count(),9,'youtube links')
   }
   report('source',w,counts)
  }else if(k==='bge'){
   let text=[]
   for(let key of ['queries','stress']){await press('bench',key);let rows=l('.widecase').first().locator('tbody tr');eq(await rows.count(),12,'12 cases');let numbers=await rows.locator('td:nth-child(3)').allInnerTexts();eq(numbers.map(Number),json.data.groups.find(g=>g.id===key).cases.map(i=>i.full).sort((a,b)=>b-a),'BGE sorted ranks');text.push(await rows.first().innerText())}
   eq(text[0]===text[1],false,'BGE switch');report('bge',w,text.map(v=>v.slice(0,15)))
  }
  await check(k+' end')
 }catch(e){fail.push(k+' '+w+' '+e.message.slice(0,380));report('ERROR',k,w,e.message.slice(0,440))}
 try{
  await goto('topic/audit');let sample='临时草稿 A，含引号“”和换行\n第二行。'
  await x.fill('#note',sample);await l('a[href="#topic/voice"]').first().click();await l('#note[data-topic=voice]').waitFor();let audit=await l('#note').inputValue();eq(audit===sample,false,'draft leakage')
  await x.fill('#note','草稿 B');await l('a[href="#topic/audit"]').first().click();await l('#note[data-topic=audit]').waitFor();eq(await l('#note').inputValue(),sample,'preserve audit')
  await goto('topic/voice');eq(await l('#note').inputValue(),'草稿 B','preserve voice');await goto('topic/audit');eq(await l('#note').inputValue(),sample,'preserve audit twice')
  report('draft',w,await l('#note').inputValue())
  await x.evaluate(()=>localStorage.setItem('nexus.front.1','{"v":1}'));await x.reload();await l('#note').waitFor()
  let msg=await get('#notice');await goto('home');await l('main h1').first().waitFor()
  await goto('analysis/finance');eq(await l('.plotwrap svg').count(),1,'chart loads');await l('#backup').click();await l('dialog[open]').waitFor();report('corrupted state',w,msg,(await get('dialog')).slice(0,66))
 }catch(e){fail.push('draft/ls '+w+' '+e.message.slice(0,230));report('ERROR',e.message.slice(0,450))}
 await context.close()
}
;(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});try{await Promise.all([run(b,false),run(b,true)])}finally{await b.close()}
report('FAILURES',fail);if(fail.length)process.exitCode=1})().catch(e=>{console.error(e);process.exitCode=1})
