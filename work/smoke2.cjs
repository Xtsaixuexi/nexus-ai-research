const {chromium}=require('playwright-core');(async()=>{const b=await chromium.launch({channel:'chrome'});try{
const p=await b.newPage({viewport:{width:1430,height:980}});p.on('pageerror',e=>console.log('error',e.stack));p.on('console',c=>console.log(c.text().slice(0,180)))
await p.goto(require('url').pathToFileURL(process.cwd()+'/work/v2/AI情报工作台.html').href)
for(let i of [0,1,2,3,4,5,6]){await p.evaluate(i=>i<5?nxTo(i):i===5?sortLab():(el('pop').close(),nxTo(0)),i);await p.waitForTimeout(350);await p.screenshot({path:'work/wide'+i+'.png'})}
await p.setViewportSize({width:390,height:960});for(let i of [0,1,2,3,4]){await p.evaluate(i=>nxTo(i),i);await p.waitForTimeout(350);await p.screenshot({path:'work/ph'+i+'.png'})}
console.log(await p.evaluate(()=>[livePR.length,livePR.filter(canPredict).length,Date(),errors.length]))
}finally{await b.close()}})()
