from prepare import *
d=read(w/'G07.json');d.update(key='G07h',focus=912,override=True,keep=True)
new('hq.json',[d])
s=loadstr(w/'alt.cjs').replace('await page.waitForTimeout(1300);await video.evaluate',"""await page.waitForTimeout(650);
 try{
 await page.locator('.ytp-settings-button').first().click({timeout:2000});
 await page.locator('.ytp-menuitem').filter({hasText:/Quality/}).first().click({timeout:1800});
 await page.waitForTimeout(540);
 let h=page.locator('.ytp-menuitem').filter({hasText:/1080p/}).filter({hasNotText:/Premium/i}).first();if(!await h.count())h=page.locator('.ytp-menuitem').filter({hasText:/720p/}).first();await h.click({timeout:2000});await page.waitForTimeout(4100);
 }catch(e){console.log(e.message.slice(0,100));await page.keyboard.press('Escape')};await page.mouse.move(2100,1350);await page.waitForTimeout(1500);await video.evaluate""")
put(w/'hq.cjs',s)
