const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),{design,css}=require('./design.cjs');
const d=require('./ready.json'),o=path.resolve(__dirname,'../v11/抖音思考短片');
const src=f=>pathToFileURL(path.resolve(f)).href;
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{let p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent('<!doctype html><meta charset="UTF-8"><style>'+css+'</style><body></body>');
let render=async(r,j,name)=>{
 const st=j<0?0:Math.min(2,Math.floor(j*3/r.cues.length));const html=design(r,st,j);
 let bad=await p.evaluate(async html=>{document.body.innerHTML=html;await document.fonts.ready;
 let h=document.querySelector('h1'),f=121;while(h.scrollWidth>867||h.offsetHeight>344) {h.style.fontSize=(--f)+'px';if(f<=73)break}
 const desc=document.querySelector('main small');if(desc){let z=40;while(desc.offsetHeight>238&&z>29)desc.style.fontSize=(--z)+'px'}
 return [...document.querySelectorAll('svg text')].map(t=>[t.innerHTML,t.getBBox()]).filter(([t,r])=>r.width+r.x>908||r.x<-7||r.y< -8||r.y+r.height>515).map(x=>x[0])
 },html);
 if(bad.length)console.log(r.key,j,bad);
 fs.mkdirSync(path.dirname(name),{recursive:true});await p.screenshot({path:name})
};
const args=process.argv.slice(2);
for(let r of d){if(args.length&&!args.includes(r.num))continue;await render(r,-1,path.join(o,r.cover))}
for(let r of d.filter(c=>c.film)){if(args.length&&!args.includes(r.num))continue;for(let j=0;j<r.cues.length;j++)await render(r,j,__dirname+'/still/'+r.num+'_'+j+'.png')}
async function proof(rs,W,C,file){let H=16*W/9;await p.setViewportSize({width:(W+5)*C-5,height:(H+5)*Math.ceil(rs.length/C)-5});fs.writeFileSync(__dirname+'/try.html','<style>body{display:grid;grid-template-columns:repeat('+C+',1fr);margin:0;background:#333;gap:5px}img{display:block;width:'+W+'px}</style>'+rs.map(n=>'<img src="'+src(n)+'">').join(''));await p.goto(src(__dirname+'/try.html'));await p.screenshot({path:file})}
await proof(d.map(r=>path.join(o,r.cover)),180,7,__dirname+'/all.png');await proof(d.slice(0,6).map((r,i)=>__dirname+'/still/'+r.num+'_'+[0,7,5,1,4,3][i]+'.png'),297,3,__dirname+'/sample.png');await proof([38,41,34,0].map(i=>path.join(o,d[i].cover)),333,4,o+'/预览.png')
}finally{await b.close()}})()
