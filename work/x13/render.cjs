const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const root=path.resolve('work/x13'),dir=root+'/release/观点帖工作室',url=pathToFileURL(dir+'/观点帖模板.html').href;
const dest=dir+'/竖图',nat=dir+'/X帖子',vs=dir+'/同帖三种版式';[dest,nat,vs].forEach(d=>fs.mkdirSync(d,{recursive:true}));
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true});
try{
 let p=await b.newPage({viewport:{width:1390,height:875}}),problems=[];
 p.on('pageerror',e=>{problems.push('ERROR '+e.message);console.log(e)});
 await p.goto(url+'#29-2');await p.waitForFunction(()=>!$('download').disabled);
 await p.screenshot({path:root+'/screen.png'});
 const state=await p.evaluate(async()=>{
 await Promise.all(Object.values(PHOTOS).map(async u=>{pic(u);await pictures.get(u).decode()}));
 let issue=[],a=[],n=0,low=[];
 for(let k of keys){
   let p=POSTS[k],name=k+'-'+modes[p.mode]+'-'+p.title.replace(/[\\/:?*<>|"]/g,'')+'.png';
   let theme=({'29':0,'29-1':0,'29-2':0,'29-3':1,'29-4':0,'29-5':0,'29-6':1,'39':0,'42':0,'14':1,'07':1,'02':0,'03':0,'22':2,'38':0,'28':1})[k]??[0,0,0,2,1,0][Number(k)%6];
   a.push([k,name,theme]);
   for(const layout of ['post','line','share','old'])for(let native of [true,false]){
    pref.shade=theme;pref.sample=false;pref.layout=layout;pref.native=native;id=k;let c=render();n++;
    if(c.overflow)issue.push([k,layout,native,c.h,c.fs]);if(c.fs<35)low.push([k,layout,native,c.fs,c.h]);
   }
 }
 return {a,n,issue,low}
 });
 console.log('checks',state.n,state.issue,state.low);if(state.issue.length)throw Error('overflow');fs.writeFileSync(root+'/render.json',JSON.stringify(state.a));
 async function snap(k,layout,native,theme,sample=false){
 const png=await p.evaluate(([k,layout,native,shade,sample])=>{Object.assign(pref,{layout,native,shade,sample});show(k);if($('download').disabled)throw Error($('warning').textContent);return C.toDataURL('image/png').split(',')[1]},[k,layout,native,theme,sample]);
 return Buffer.from(png,'base64')
 }
 for(const [k,name,theme] of state.a){
  fs.writeFileSync(dest+'/'+name,await snap(k,'post',false,theme));fs.writeFileSync(nat+'/'+name,await snap(k,'post',true,theme))
 }
 console.log('rendered',state.a.length*2);
 let tmp=await b.newPage(),comp=[];
 for(const [mode,t,c] of [['post','帖子详情',0],['line','时间线',1],['share','X 分享图',2]]){
 let im=await snap('29-2',mode,true,c,true);
 fs.writeFileSync(vs+'/29-2-'+t+'.png',await snap('29-2',mode,true,c,false));
 comp.push([t,im])}
 async function montage(arr,w,col,file,labels=false){
 let m=labels?27:6,g=labels?19:5;
 await tmp.setViewportSize({width:2*m+w*col+g*(col-1),height:100});
 let html='<style>*{box-sizing:border-box}body{margin:0;display:grid;grid-template-columns:repeat('+col+',1fr);padding:'+m+'px;gap:'+g+'px;background:#eff3f4;color:#0f1419;font:700 20px Microsoft YaHei,sans-serif} img{width:100%;display:block} div{align-self:start}span{display:block;padding:0 0 13px}</style>';
 for(const [i,[title,buffer]]of arr.entries())html+='<div>'+(labels?'<span>'+title+'</span>':'')+'<img src="data:image/png;base64,'+buffer.toString('base64')+'"></div>';
 await tmp.setContent(html);await tmp.evaluate(async()=>Promise.all([...document.images].map(i=>i.decode())));await tmp.screenshot({path:file,fullPage:true})
 }
 await montage(comp,421,3,dir+'/模板预览.png',true);
 await montage(state.a.map(([k,name])=>[k,fs.readFileSync(dest+'/'+name)]),175,8,root+'/grid.png');
 let showcase=[];for(const [k,mode,c] of [['29-2','post',0],['14','line',1],['29-6','share',0],['29','line',0],['02','post',2],['07','line',1]])showcase.push([k,await snap(k,mode,true,c,true)]);
 await montage(showcase,354,3,root+'/views.png');
 await p.evaluate(()=>{show('29-2');style({layout:'post',sample:true,shade:0})});
 await p.locator('#handle').fill('my_test');await p.locator('[data-viewmode=line]').click();
 let dl=p.waitForEvent('download',{timeout:6000});await p.click('#download');let download=await dl;await download.saveAs(root+'/download.png');
 await p.reload();console.log('saved handle & mode',await p.evaluate(()=>[xHandle(),pref.layout]));if(problems.length)throw Error(problems.join(' / '));console.log('PASS');
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
