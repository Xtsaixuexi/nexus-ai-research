const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');const dir=__dirname;const read=n=>JSON.parse(fs.readFileSync(path.resolve(dir,n),'utf8').replace(/^\uFEFF/,''));
const say=(...a)=>console.log(...a),wait=n=>new Promise(r=>setTimeout(r,n));
const norm=s=>s.toLowerCase().replaceAll('’',"'").replace(/['‘]/g,'').replace(/[^a-z0-9]+/g,' ').trim().split(/\s+/).filter(Boolean);
function segments(text){
 const rows=text.replace(/\u00a0/g,' ').split(/\n/),a=[];
 for(let i=1;i<rows.length-1;i++){
 if(!/^\d{1,2}:\d{2}(:\d{2})?$/.test(rows[i].trim()))continue;
 let timestamp=rows[i].trim().split(':').reduce((n,d)=>n*60+Number(d),0);
 if(!/(seconds?|minutes?|hours?)\b/.test(rows[i+1]))continue;
 let j=i+2;while(j<rows.length&&j<i+6&&!/^\d{1,2}:\d{2}(:\d{2})?$/.test(rows[j].trim())&&!rows[j].startsWith('Chapter '))j++;
 a.push({t:timestamp,line:rows.slice(i+2,j).join(' ').trim()})
 }
 return a
}
function align(s,query,focus){
 let words=[];for(let i=0;i<s.length;i++){let w=norm(s[i].line),a=s[i].t,b=s[i+1]?.t||a+3;let len=(b>a&&b-a<20?b-a:Math.min(8,.38*w.length));w.forEach((v,j)=>words.push({v,t:a+j*len/w.length,end:a+(j+1)*len/w.length,cue:a}))}
 let target=norm(query),m=target.length,f=Array(words.length+1).fill(0),starts=f.map((_,i)=>i);
 for(let i=0;i<m;i++){
 let g=[i+1],z=[0];
 for(let j=0;j<words.length;j++){
 let a=f[j]+(words[j].v===target[i]?0:1),b=f[j+1]+1,c=g[j]+1;
 let best=Math.min(a,b,c);g.push(best);z.push(best===a?starts[j]:best===b?starts[j+1]:z[j]);
 }f=g;starts=z}
 let ix=1;
 for(let j=2;j<f.length;j++)if(f[j]<f[ix]||(f[j]===f[ix]&&Math.abs(words[j-1].t-focus)<Math.abs(words[ix-1].t-focus)))ix=j;
 let a=words[starts[ix]],b=words[ix-1];if(!a||!b)return;
 return {cost:f[ix],total:m,cue:a.cue,begin:+a.t.toFixed(2),end:+b.end.toFixed(2),match:words.slice(starts[ix],ix).map(z=>z.v).join(' ').slice(0,260)}
}
async function pull(browser,r){
 const id=r.key,file=dir+'/'+id+'.json',focus=Math.max(1,r.focus||r.start||1),page=await browser.newPage({locale:'en-US',viewport:{width:2140,height:1380}});
 page.setDefaultTimeout(12000);
 const video=page.locator('video').first();let meta={...r,frames:[]};const save=()=>fs.writeFileSync(file,JSON.stringify(meta,null,1));
 try{
 await page.goto(r.url.split('&')[0]+'&t='+Math.floor(focus)+'s&hl=en',{waitUntil:'domcontentloaded',timeout:40000});
 await video.waitFor();await page.locator('.ytp-play-button').first().click({timeout:4000}).catch(()=>{});
 await page.mouse.move(1540,890);await page.waitForTimeout(3700);
 meta.title=await page.title();meta.duration=await video.evaluate(v=>v.duration);
 if(!r.override){await page.locator('ytd-watch-metadata #expand').first().click({timeout:5000}).catch(()=>{});
 await page.getByText(/show transcript/i).first().click({timeout:5700}).catch(()=>{});
 for(let i=0;i<6;i++){if(i===3&&!meta.cues){await page.locator('ytd-watch-metadata #expand').first().click({timeout:900}).catch(()=>{});await page.getByText(/show transcript/i).last().click({timeout:2200}).catch(()=>{})}
 await page.waitForTimeout(i===0?1900:1100);
 const body=await page.locator('body').innerText();let chunks=segments(body);if(chunks.length>10){
 meta.cues=chunks.length;meta.align=align(chunks,r.en,focus);if(meta.align?.cost<=Math.max(2,meta.align?.total*.28))break;
 }}
 }
 say(id,meta.title,meta.cues||0,meta.align||'no match');save();
 let ok=meta.align&&(meta.align.cost<=meta.align.total*.33)&&meta.align.end>meta.align.begin&&meta.align.end-meta.align.begin<30;
 if(!ok&&!r.override&&!r.keep)return;
 let t0=ok?meta.align.begin:r.start,t1=ok?meta.align.end:r.end;if(t1-t0>25)t1=t0+12;
 let ts=r.times||Array.from({length:r.count||7},(_,j)=>+(t0+(.06+j*.88/((r.count||7)-1))*(t1-t0)).toFixed(2));
 await page.evaluate(()=>window.scrollTo(0,0));await video.scrollIntoViewIfNeeded();
 await page.mouse.move(2100,1350);
 await page.waitForFunction(()=>{const v=document.querySelector('video');return v&&v.duration>100&&v.videoWidth>0&&v.readyState>=2},null,{timeout:16500});
 if(await page.locator('.ytp-subtitles-button').first().getAttribute('aria-pressed').catch(()=>null)==='true'){await page.locator('.ytp-subtitles-button').first().click();await page.mouse.move(1560,940)}
 await page.waitForTimeout(650);
 try{
 await page.locator('.ytp-settings-button').first().click({timeout:2000});
 await page.locator('.ytp-menuitem').filter({hasText:/Quality/}).first().click({timeout:1800});
 await page.waitForTimeout(540);
 let h=page.locator('.ytp-menuitem').filter({hasText:/1080p/}).filter({hasNotText:/Premium/i}).first();if(!await h.count())h=page.locator('.ytp-menuitem').filter({hasText:/720p/}).first();await h.click({timeout:2000});await page.waitForTimeout(4100);
 }catch(e){console.log(e.message.slice(0,100));await page.keyboard.press('Escape')};await page.mouse.move(2100,1350);await page.waitForTimeout(1500);await video.evaluate(v=>{v.playbackRate=.25;if(v.paused)v.play()});
 let last=-1;
 for(let [i,t] of ts.entries()){
 if(t<0||t>=await video.evaluate(v=>v.duration))continue;
 try{
 await video.evaluate((v,t)=>{v.playbackRate=.25;if(v.paused)v.play();v.currentTime=t},t);
 await page.waitForFunction(t=>{const v=document.querySelector('video');return !v.seeking&&v.readyState>=2&&Math.abs(v.currentTime-t)<2},t,{timeout:11500});
 await page.waitForTimeout(75);const [actual,width]=await video.evaluate(v=>[v.currentTime,v.videoWidth]);const jpg=id+'_'+i+'.jpg';
 if(actual-last<.08)continue;
 await video.screenshot({path:dir+'/'+jpg,type:'jpeg',quality:95,timeout:7200});
 let stop=await video.evaluate(v=>v.currentTime);last=actual;
 meta.frames.push({jpg,at:+actual.toFixed(2),stop:+stop.toFixed(2),width});save();
 }catch(e){say(id,'seek',t,e.message.slice(0,70));if(!meta.frames.length&&i>0)break}
 }
 say(id,meta.frames.length,'shots')
 }catch(e){say('fail',id,e.message.slice(0,145))}finally{await page.close()}
}
(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});try{let pool=read(process.argv[2]);if(process.argv.length>3)pool=pool.filter(x=>process.argv.slice(3).includes(x.key));await Promise.all(Array.from({length:Number(process.env.WORKERS||1)},async()=>{while(pool.length)await pull(b,pool.shift())}))}finally{await b.close()}})()

