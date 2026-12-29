const {chromium}=require('playwright-core'),fs=require('fs'),assert=require('assert');
(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});try{
for(const width of [1250,365,320,970]){
const p=await b.newPage({viewport:{width,height:910}});p.setDefaultTimeout(3500);
const errors=[];p.on('pageerror',e=>errors.push(e.message));
const path=fs.readdirSync('outputs').find(f=>f.endsWith('.html'))
await p.goto(require('url').pathToFileURL(process.cwd()+'/outputs/'+path).href);
console.log(width,errors,await p.locator('nav').textContent())
for(let j=0;j<4;j++){
await p.locator('.chip').nth(j).click();
let clashes=await p.evaluate(()=>{const a=Array.from(document.querySelectorAll('.node,.edge'));return a.flatMap((b,i)=>a.slice(i+1).flatMap(c=>{let x=b.getBoundingClientRect(),y=c.getBoundingClientRect();return Math.min(x.right,y.right)-Math.max(x.left,y.left)>0&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>0?[[b.innerText,c.innerText]]:[]}))})
if(clashes.length) console.log('clashes',j,clashes)
if((width===1250&&j===0)||(width===365&&j===1))await p.screenshot({path:'work/example'+width+'.png',fullPage:true})
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
if(width===1250)for(const el of await p.locator('.edge').all()){await el.click();assert(await p.evaluate(()=>document.querySelector('aside h2').textContent===events[sel].title))}
}
for (let j=1;j<3;j++){
await p.locator('nav button').nth(j).click()
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
if(width===1250){
const wait=p.waitForEvent('download');await p.locator('section:not([hidden]) .tools button').click();const d=await wait;await d.saveAs('work/data'+j+'.csv');
if(j===1){await p.selectOption('#platform','X');console.log(await p.innerText('#count'));await p.fill('#find','boson');console.log(await p.innerText('#count'))}else{await p.selectOption('#category','X 帖线索');console.log(await p.innerText('#countlog'))}
}}
console.log(errors);await p.close()
}}finally{await b.close()}})()
