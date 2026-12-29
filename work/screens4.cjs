const {chromium}=require("playwright-core")
;(async()=>{const b=await chromium.launch({channel:'chrome',headless:true})
try{await Promise.all([1440,390,1024,320].map(async width=>{
const p=await b.newPage({viewport:{width,height:965}})
const errors=[];p.on('pageerror',e=>{errors.push(e.stack);console.log(e.stack.slice(0,420))})
await p.goto(require('url').pathToFileURL(process.cwd()+'/work/v4/AI情报工作台.html').href)
for(const i of [0,6,7,10,4,1,2,3,5,8,9]){
 const metrics=await p.evaluate(i=>{nxTo(i);return [document.documentElement.scrollWidth,innerWidth,[...document.querySelectorAll('select,.nxpanel,.nxlinks,.nxbtns,.atcontrol3,.feature3')].filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+3).map(x=>[x.className,x.clientWidth,x.scrollWidth]).slice(0,10)]},i)
 if(metrics[0]>width||metrics[2].length)console.log(i,metrics)
 if([0,6,7,10,4].includes(i))await p.screenshot({path:'work/shot4-'+i+'-'+width+'.png'})
}
console.log('Done',width,errors.length,await p.evaluate(()=>[L.notes.length, A.nodes.length,A.edges.length,W.bridges.length,publicPaths(A.edges,'mu','meta').map(q=>q.nodes.join('-'))]))
await p.close()
}))}finally{await b.close()}})()
