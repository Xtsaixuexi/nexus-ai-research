const {chromium}=require('playwright-core'),path=require('node:path'),fs=require('node:fs');
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});const root=__dirname;
try{for(let line of process.argv.slice(2)){
const [key,id,...points]=line.split(',');let times=points.map(Number);
const p=await b.newPage({viewport:{width:1640,height:1010}});p.setDefaultTimeout(15000);
try{await p.goto('https://www.youtube.com/watch?v='+id+'&t='+times[0]+'s',{waitUntil:'domcontentloaded',timeout:40000});
const v=p.locator('video').first();await v.waitFor();await p.locator('.ytp-play-button').first().click();await p.mouse.move(1510,840);
await p.waitForTimeout(4600);console.log(key,(await p.locator('body').innerText()).slice(0,130),await v.evaluate(v=>[v.paused,v.currentTime,v.videoWidth,v.readyState,v.duration]));
if(!await v.evaluate(v=>v.videoWidth>0&&v.duration>140)){
await p.waitForTimeout(7400);console.log(key,(await p.locator('body').innerText()).slice(0,130),await v.evaluate(v=>[v.paused,v.currentTime,v.videoWidth,v.readyState,v.duration]))}
if(!await v.evaluate(v=>v.videoWidth>0&&v.duration>140)){await p.screenshot({path:path.join(root,'error'+key+'.jpg')});continue;}
let info={id,key,frames:[],title:await p.title()};for(let s of times){
await v.evaluate((v,s)=>{v.currentTime=s; if(v.paused)v.play()},s);
await p.waitForFunction(s=>{const v=document.querySelector('video');return v&&!v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-s)<6},s,{timeout:19000});
await p.waitForTimeout(430);let ts=await v.evaluate(v=>v.currentTime);let file=key+'_'+s+'.jpg';
await v.screenshot({path:path.join(root,file),type:'jpeg',quality:95});let stop=await v.evaluate(v=>v.currentTime);info.frames.push({file,ts,stop});fs.writeFileSync(path.join(root,key+'-times.json'),JSON.stringify(info));console.log(file,ts,stop)}
}catch(e){console.log('issue',key,e.message.slice(0,160))}finally{await p.close()}
}}finally{await b.close()}})()
