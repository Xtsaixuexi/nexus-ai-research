from prepare import *
ds=[]
for k in ['P03','G07','G05','G03']:
 d=read(w/(k+'.json'));a=d['align'];d.update(key=k+'b',focus=int(a['begin'])-3,keep=True,override=True)
 if k=='P03':d['times']=[401.54,401.76,402.00,402.22,402.43,402.66,402.88]
 ds.append(d)
new('alt.json',ds)
s=loadstr(w/'shoot.cjs').replace('width:1600,height:990','width:2140,height:1380').replace('await page.mouse.move(1582,930);','await page.mouse.move(2100,1350);')
s=s.replace('await video.evaluate(v=>{v.playbackRate=.25;if(v.paused)v.play()});',"""await page.waitForTimeout(1300);await video.evaluate(v=>{v.playbackRate=.25;if(v.paused)v.play()});""").replace('await page.waitForTimeout(165);','await page.waitForTimeout(75);')
put(w/'alt.cjs',s)
