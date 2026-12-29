const fs=require('fs'),path=require('path'),{chromium}=require('playwright-core'),{pathToFileURL}=require('url');
const w=path.resolve('work/x14'),dir=w+'/stage/X热帖Benchmark',url=pathToFileURL(dir+'/X热帖Benchmark.html').href,imgs=dir+'/黑底短帖',portrait=dir+'/竖图';
[imgs,portrait].forEach(a=>fs.mkdirSync(a,{recursive:true}));
(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});try{
 let p=await b.newPage({viewport:{width:1390,height:880}}),errs=[];p.on('pageerror',e=>{errs.push(e);console.log('Error',e.message)});p.setDefaultTimeout(4000);
 await p.goto(url);await p.screenshot({path:w+'/study.png'});if(errs.length)throw errs[0];
 for(let v of ['pair','heat','dense','write']){
 await p.click('[data-tab='+v+']');
 console.log(v,await p.evaluate(()=>[document.querySelector('section:not([hidden])').id,document.documentElement.scrollWidth,document.querySelectorAll('section:not([hidden]) tr').length]));
 if(v=='write')await p.screenshot({path:w+'/write.png'})
 }
 let files=[],rows=await p.evaluate(()=>D.art.map(k=>[k,P[k].label]));
 for(let [i,[k,title]] of rows.entries()){
 let filename=String(i+1).padStart(2,'0')+'-'+title+'.png';
 for(let [native,folder] of [[true,imgs],[false,portrait]]){
 let x=await p.evaluate(([k,native])=>{sel=k;pref.native=native;editor();let a=render();if(a.overflow||$('down').disabled)throw Error('invalid '+k);return C.toDataURL().split(',')[1]},[k,native]);fs.writeFileSync(folder+'/'+filename,Buffer.from(x,'base64'))}
 files.push(filename)
 }
 let dl=p.waitForEvent('download');await p.click('#down');await (await dl).saveAs(w+'/sample.png');
 await p.click('#back');await p.selectOption('#sort','likes');console.log('top',await p.locator('.row').first().innerText());await p.fill('#q','rasbt');console.log('search',await p.locator('.row').count());await p.click('#saveit');
 for(let v of ['study','pair','heat','dense','write']){await p.setViewportSize({width:390,height:844});await p.click('[data-tab='+v+']');console.log('mobile',v,await p.evaluate(()=>document.documentElement.scrollWidth))}
 await p.screenshot({path:w+'/small.png',fullPage:true});
 let t=await b.newPage();async function contact(idx,width,col,name,base){
 let gap=9,n=14;
 await t.setViewportSize({width:2*n+width*col+(col-1)*gap,height:90});
 let html='<style>*{box-sizing:border-box}body{margin:0;background:#e7edf2;padding:'+n+'px;display:grid;grid-template-columns:repeat('+col+',1fr);align-items:start;gap:'+gap+'px}img{width:100%;display:block}</style>';
 for(let i of idx)html+='<img src="data:image/png;base64,'+fs.readFileSync(base+'/'+files[i-1]).toString('base64')+'">';
 await t.setContent(html);await t.evaluate(async()=>Promise.all(Array.from(document.images,i=>i.decode())));await t.screenshot({path:name,fullPage:true})
 }
 await contact([1,2,3,5,11,13],368,3,dir+'/热帖预览.png',imgs);await contact(files.map((_,i)=>i+1),257,4,w+'/all.png',portrait);
 console.log('images',files.length,errs.length);if(errs.length)throw errs[0]
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})
