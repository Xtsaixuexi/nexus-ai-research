from pathlib import Path
w=Path('work/x12')
def rep(f,old,new):
 p=w/f;s=p.read_text(encoding='utf-8-sig')
 if old not in s and new in s:return
 assert old in s,old
 p.write_text(s.replace(old,new),encoding='utf-8')
rep('make.py','下一轮只改一个字','下一轮只改一个词')
rep('make.py','我不太想把一个人花了二十年才想通的话，转给一个刚收到拒信二十分钟的人。//我大概只会问，楼下吃碗面？','我不想把一个人花了二十年才想通的道理，转给一个刚收到拒信二十分钟的人。//「楼下吃面去？」//这句倒是现在就能发。')
rep('make.py',r'收到款项|18\n月\n假设每月净支出不变，无其他进账',r'等到回款|18\n个月\n假设每月净支出不变，无其他进账')
rep('make.py',"sources[n]['show']=", "sources[n]['script']=r['script']\n sources[n]['show']=")
rep('ui.js',"""(p.n&&POSTS[p.n]?'<a href="'+url+'" target="_blank" title="需与原录音工作台相邻存放">对照原口播 ↗</a>':'')""","""(p.n&&POSTS[p.n]?'<details><summary>对照原口播 · 第 '+p.n+' 条</summary><p>'+esc(SRC[p.n].script)+'</p></details>':'')""")
rep('ui.js',"""$('face').style.backgroundImage=pref.avatar?'url('+pref.avatar+')':'';""","""$('face').style.backgroundImage=pref.avatar?'url('+pref.avatar+')':'';""")
rep('ui.js',"""'第 '+p.n+' 条　/　'+p.cat""","""'第 '+p.n+' 条　/　'+p.cat""")
rep('ui.js',"$('blank').onclick=fresh;", """$('blank').onclick=fresh;
$('fork').onclick=()=>{let p=current(),k='mine'+Date.now();drafts[k]={...structuredClone(p),title:'我的改写',n:'',cat:'我的草稿'};go(k);$('body').focus();toast('已复制到我的草稿，原帖保留')};""")
rep('index.html','<button id="blank">新建空白帖</button>','<button id="fork">存为副本</button><button id="blank">新建空白帖</button>')
rep('style.css','@media(max-width:760px){','.tools{flex-wrap:wrap}@media(max-width:760px){')
rep('style.css','font:15px/1.8 inherit;','font-size:15px;')
rep('posts.txt','我有点好奇，他从哪一步开始长这个眼力？','我挺想知道，这一届新人在哪一步练出这个眼力？')
rep('posts.txt','我只想多看一列。','我想让作者在图旁边补一行字。')
rep('posts.txt','这一列比夏普比率有意思多了。','这个次数比夏普比率有意思多了。')
rep('make.py','假设账上有','假设账上有') if False else None
rep('posts.txt','假设账上有 120 万，每个月净花 10 万，客户答应第 18 个月末付款。','假设账上有 120 万。//每月净花 10 万。客户承诺第 18 个月末打款。')
rep('make.py','假如让 AI 润色道歉短信，第一句进去，第二句出来。换我收到，还得再气一回。','要是 AI 把道歉短信从第一句润色成了第二句，我看完还得再气一回。')
rep('make.py','甲每百单答错一单。乙有十单交给人工，剩下九十单都答对。','甲答一百单，错一单。//乙答九十单，全对。另外十单你自己接。')
rep('ui.js',"let p=current(),k='mine'+Date.now();drafts[k]={...structuredClone(p),title:'我的改写'","let p=current(),k='mine'+Date.now();drafts[k]={...structuredClone(p),title:'我的改写'")
rep('draw.js',r'part.match(/[A-Za-z0-9.%-]+|./gu)',r'part.match(/[0-9]+(?:[.]\d+)? ?(?:个月|分钟|万|元|亿|分|月|%|年|岁|单|张|日|米|厘米|页|小时)|[A-Za-z0-9.%-]+|./gu)')
rep('ui.js',"""let s=SRC[p.ref],url='../抖音思考短片/录音与寄语Benchmark.html#studio/'+Number(p.n);""","""let s=SRC[p.ref];""")
rep('style.css','.tools{margin:12px 0 17px;gap:15px;', '.tools{margin:12px 0 17px;gap:12px;')
rep('ui.js',"""$('status').textContent='已保存在本机浏览器 · 仅供排版，不会自动发布'""","""$('status').textContent='已保存在本机浏览器 · 仅供排版，不会自动发布'""")
rep('ui.js',"""if(m==6)html=(p.custom?""","""if(m==6)html=(p.custom?""")
rep('end.js',"""if(!p""","""if(!p""") if False else None
rep('ui.js',"""if(show)""","""if(show)""") if False else None
rep('index.html','<label class="lab" for="body">','<label class="lab" for="body">')
rep('draw.js',"ctx.restore();return {overflow,h,fs}",'''ctx.restore();return {overflow,h,fs}''')
rep('make.py',"if __name__=='__main__':build()","if __name__=='__main__':build()")

