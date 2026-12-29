const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const dir=path.resolve('work/x13/release/观点帖工作室'),url=pathToFileURL(dir+'/观点帖模板.html').href;
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true,args:['--allow-file-access-from-files']});
try{
 const p=await b.newPage({viewport:{width:1390,height:874}});p.on('pageerror',e=>console.log('ERROR',e));p.on('console',m=>{if(m.type()==='error')console.log('ERROR',m.text())});
 await p.goto(url+'#29-2');await p.waitForFunction(()=>!$('download').disabled);
 await p.screenshot({path:'work/x13/proof.png'});
 for(let l of ['post','line','share']){
 await p.evaluate(l=>style({layout:l,shade:l==='line'?1:0}),l);
 await p.locator('#art').screenshot({path:'work/x13/'+l+'.png'});
 }
 await p.evaluate(()=>style({layout:'post',shade:0}));
 console.log('body',await p.locator('#body').inputValue(),await p.title());
 await p.click('#choose');console.log('items',await p.locator('.item').count());await p.click('[data-k="39"]');await p.click('[data-view="refs"]');console.log('examples',await p.locator('article').count());await p.click('[data-view="edit"]');
 await p.click('#blank');await p.fill('#body','随手试试');await p.reload();console.log('storage',await p.inputValue('#body'));await p.click('#native');console.log('png size',await p.evaluate(()=>[C.width,C.height]));
 await p.click('#poster');await p.evaluate(()=>go('29-1'));await p.setViewportSize({width:390,height:845});await p.screenshot({path:'work/x13/mobile.png',fullPage:true});console.log('mobile',await p.evaluate(()=>document.documentElement.scrollWidth));
 let errors=await p.evaluate(async()=>{let issue=[],ok=0;await Promise.all(Object.keys(PHOTOS).map(async k=>{pic(PHOTOS[k]);await pictures.get(PHOTOS[k]).decode()}));for(const k of keys){show(k);let a=render();if($('warning').textContent||a.fs<36||!plain(current()).length)issue.push([k,$('warning').textContent,a]);else ok++}return {issue,ok}});console.log(errors);
 await p.evaluate(()=>go('29-6'));let promise=p.waitForEvent('download',{timeout:5000});await p.click('#download');console.log('download',(await promise).suggestedFilename());
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
