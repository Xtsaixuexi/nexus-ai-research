const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const dir=path.resolve('outputs/观点帖工作室'),url=pathToFileURL(dir+'/观点帖模板.html').href;
const dest=dir+'/竖图';fs.mkdirSync(dest,{recursive:true});
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
 const p=await b.newPage({viewport:{width:1366,height:850}});
 p.on('pageerror',e=>console.error('ERROR',e));await p.goto(url+'#29');
 await p.screenshot({path:'work/x12/last.png'});
 const errors=await p.evaluate(async()=>{
 let issue=[],thumbs=[],all=[];
 await Promise.all(Object.values(PHOTOS).map(async u=>{pic(u);await pictures.get(u).decode()}));
 for(let k of keys){
  const p=POSTS[k];pref.theme=({'29':0,'29-1':3,'29-2':2,'29-3':1,'29-4':0,'29-5':3,'29-6':1,'39':2,'42':2,'14':1,'07':1,'02':3,'03':0,'22':3,'38':0,'28':1})[k]??[0,2,0,3,1,0][Number(k)%6];
  show(k);let a=render();if($('warning').textContent||a.fs<36||!plain(p).length)issue.push([k,$('warning').textContent,a]);
  let name=k+'-'+modes[p.mode]+'-'+p.title.replace(/[\\/:?*<>|"]/g,'')+'.png';all.push([k,name,pref.theme,a.fs,a.h])
 }return {issue,all}
 });console.log('QA',errors.issue,errors.all.length);fs.writeFileSync('work/x12/e.json',JSON.stringify(errors.all,null,1));if(errors.issue.length)throw Error('Failed QA');
 for(const [k,name,theme] of errors.all){
 const png=await p.evaluate(([k,theme])=>{pref.theme=theme;show(k);return C.toDataURL('image/png').split(',')[1]},[k,theme]);
 fs.writeFileSync(dest+'/'+name,Buffer.from(png,'base64'))
 }
 let t=await b.newPage(),files=Object.fromEntries(errors.all.map(([k,n])=>[k,pathToFileURL(dest+'/'+n).href]));
 async function contact(keys,w,n,output,labels){
 let gutter=labels?20:6,margin=labels?28:7;await t.setViewportSize({width:2*margin+w*n+gutter*(n-1),height:740});
 let h='<style>*{box-sizing:border-box}body{margin:0;display:grid;grid-template-columns:repeat('+n+',1fr);padding:'+margin+'px;gap:'+gutter+'px;background:#f5f7fa;color:#16273d;font:600 21px "Microsoft YaHei",sans-serif} img{width:100%;display:block;border-radius:'+(labels?18:5)+'px} span{display:block;padding:2px 0 12px 5px}</style>';
 for(const [i,k] of keys.entries()){let src='data:image/png;base64,'+fs.readFileSync(dest+'/'+errors.all.find(x=>x[0]===k)[1]).toString('base64');h+='<div>'+(labels?'<span>'+labels[i]+'</span>':'')+'<img src="'+src+'"></div>'}
 await t.setContent(h);await t.evaluate(async()=>Promise.all([...document.images].map(i=>i.decode())));await t.screenshot({path:output,fullPage:true})
 }
 await contact(['29','03','39','14','29-4','02','07','42'],334,4,dir+'/模板预览.png',['01   单帖','02   对话','03   引用','04   串帖','05   投票','06   数字','07   配图','单帖   /   另一种语气']);
 await contact(['29','29-1','29-2','29-3','29-4','29-5','29-6','42'],293,4,'work/x12/same.png');
 await contact(errors.all.map(a=>a[0]),180,8,'work/x12/check.png');console.log('Done');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
