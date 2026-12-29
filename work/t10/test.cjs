const {chromium}=require('playwright-core'),fs=require('fs'),path=require('path'),{pathToFileURL}=require('url'),assert=require('node:assert/strict');
const deck=JSON.parse(fs.readFileSync(__dirname+'/deck.json','utf8'));
const base=path.resolve(__dirname,process.argv[2]||'../v10'),url=n=>pathToFileURL(path.join(base,n)).href;
(async()=>{const b=await chromium.launch({channel:'chrome',headless:true});try{let p=await b.newPage({viewport:{width:1440,height:900}}),errors=[];p.on('pageerror',err=>errors.push(err.message));p.on('requestfailed',r=>{if(!r.failure()?.errorText.includes('ABORTED'))errors.push(r.url())});p.setDefaultTimeout(6500);
const gallery=url('访谈原话长图.html');
await p.goto(gallery);await p.screenshot({path:__dirname+'/desktop.png'});
assert.equal(await p.locator('#list button').count(),34);
for(let r of deck){
 await p.locator('[data-id="'+r.key+'"]').click();
 let data=await p.evaluate(async()=>{let img=document.querySelector('#photo');await img.decode();return [location.hash,img.naturalWidth,img.naturalHeight,document.querySelector('#link').href,document.querySelector('#save').getAttribute('href'),document.querySelector('#zh').textContent,document.querySelector('#en').textContent]});
 assert.deepEqual(data,['#'+r.key,1080,1440,r.link,r.src,r.zh,r.en]);
}
await p.locator('[data-id="W04"]').click();await p.locator('#related-text').click();await p.locator('#sibling').click();
 await p.waitForFunction(()=>document.querySelector('#person').textContent==='Dario Amodei');
 await p.locator('#q').fill('黄仁勋');assert.equal(await p.locator('#list button').count(),3);
await p.locator('#q').fill('陶哲轩');assert.equal(await p.locator('#list button').count(),2);
await p.locator('#q').fill('1234ZZXXa');assert(await p.locator('#empty').isVisible());await p.locator('#reset').click();await p.locator('#topics').getByText("看向未来").click();assert.equal(await p.locator('#list button').count(),13);
await p.keyboard.press("ArrowRight");assert.equal(await p.locator('#person').innerText(),'Esther Perel');
await p.setViewportSize({width:390,height:844});await p.goto(gallery+'#X01');await p.waitForFunction(()=>document.querySelector('#person').textContent==='Jensen Huang');await p.evaluate(()=>document.getElementById('photo').decode());
assert.match(await p.locator('#source').innerText(),/年报/);await p.screenshot({path:__dirname+'/phone.png',fullPage:false});
for(let size of [375,390,420,680,710,820,1024,1366]){
 await p.setViewportSize({width:size,height:800});
 const width=await p.evaluate(()=>[document.documentElement.clientWidth,document.documentElement.scrollWidth]);if(width[0]!==width[1])console.log('overflow',size,width)}
await p.setViewportSize({width:1366,height:860});
await p.goto(url('AI金融访谈研究台.html')+'#cards=3');await p.locator('.poster').waitFor();await p.screenshot({path:__dirname+'/fin-screen.png'});
for(let [i,c] of deck.filter(c=>c.key.startsWith('F')).entries()){await p.locator('.chips [data-card="'+i+'"]').click();await p.evaluate(()=>document.querySelector('.poster').decode());assert.equal(await p.locator('.quote p').innerText(),c.en);assert.equal(await p.locator('.entry').count(),c.lines.length);}
assert.equal(await p.locator('a[href="访谈原话长图.html"]').count(),1);assert.deepEqual(errors,[]);console.log('PASS 34, 7 finance, navigation, names, source URLs, layout');
}finally{await b.close()}})()
