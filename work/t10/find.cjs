const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path');
(async()=>{let b=await chromium.launch({channel:'chrome',headless:true});try{let p=await b.newPage({locale:'en-US',viewport:{width:1500,height:920}});p.setDefaultTimeout(10000);
await p.goto('https://www.youtube.com/watch?v='+(process.argv[2]||'8-boBsWcr5A')+'&t='+(process.argv[3]||1267)+'s&hl=en',{waitUntil:'domcontentloaded',timeout:45000});
const v=p.locator('video').first();await v.waitFor();await p.locator('.ytp-play-button').first().click();await p.mouse.move(1480,815);
await p.waitForTimeout(2300);
console.log(await p.title(),(await p.locator('body').innerText()).slice(0,160),await v.evaluate(v=>[v.currentTime,v.videoWidth,v.paused,v.duration]));console.log('cc',await p.locator('.ytp-subtitles-button').first().evaluate(t=>[t.ariaPressed,t.title,t.ariaDisabled,t.ariaLabel]));
if(await p.locator('.ytp-subtitles-button').first().isEnabled()){await p.locator('.ytp-subtitles-button').first().click({timeout:2800}).catch(()=>{});await p.mouse.move(1460,820)}
for(let j=0;j<0;j++){await p.waitForTimeout(900);console.log(await v.evaluate(v=>[v.currentTime,v.videoWidth,v.paused,v.duration]),await p.locator('.ytp-caption-segment').allTextContents())}
await p.screenshot({path:__dirname+'/probe.jpg'});
await p.locator('ytd-watch-metadata #expand').first().click({timeout:3000}).catch(()=>{});
console.log('transcript',await p.getByText(/show transcript/i).allInnerTexts());await p.getByText(/show transcript/i).first().click({timeout:2500}).catch(()=>{});await p.waitForTimeout(2700);
console.log((await p.locator('body').innerText()).match(/(?:Transcri|Jensen|Nadella|Margins)[^\n]{0,55}/gi)?.slice(-12));console.log('segments',await p.locator('ytd-transcript-segment-renderer').count(),await p.locator('[class*=transcript]').count());console.log((await p.locator('ytd-engagement-panel-section-list-renderer:visible').allInnerTexts()).map(s=>s.slice(0,260)));
console.log('cc2',await p.locator('.ytp-subtitles-button').first().evaluate(t=>[t.ariaPressed,t.title,t.ariaDisabled,t.ariaLabel]));
console.log(await p.locator('[class*=transcript]').evaluateAll(l=>l.slice(0,20).map(n=>[n.tagName,n.className.slice(0,83),n.innerText.slice(0,55)])));
console.log(await p.getByText(/It.s going to be a good day/i).evaluateAll(l=>l.slice(-3).map(n=>[n.tagName,n.className,n.parentElement.outerHTML.slice(0,350)])));
console.log((await p.locator('body').innerText()).split('good day')[1]?.slice(0,180));await p.screenshot({path:__dirname+'/probe2.jpg'})
}finally{await b.close()}})()

