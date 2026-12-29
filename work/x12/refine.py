from pathlib import Path
w=Path('work/x12')
def patch(f,a,b):
 p=w/f;s=p.read_text(encoding='utf-8-sig')
 if b in s and a not in s:return
 assert a in s, (f,a)
 p.write_text(s.replace(a,b),encoding='utf-8')
patch('posts.txt','这道题，AI 反问我一句就能拿满分。','这题，AI 反问一句就满分。')
patch('posts.txt','「签收后七天内能退货。我今天还来得及吗？」','「签收后七天内能退货。今天还来得及吗？」')
patch('make.py','想往 AI 客服的考试里塞这么一题。能聊到第二句，我就给满分。','这句反问，比「亲，您好」后面跟着八百字退货政策管用多了。')
patch('make.py','店家说签收后七天内能退。我今天还来得及吗？','签收后七天内能退。今天还来得及吗？')
patch('make.py','我想发的是，楼下吃碗面？','我大概只会问，楼下吃碗面？')
patch('make.py','甲每百单答错一单。乙每百单有十单交给人工，其余九十单都答对。','甲每百单答错一单。乙有十单交给人工，剩下九十单都答对。')
patch('make.py','我倒想把几家排在前面的模型请来，先把我妈那张退货单看明白。','要是让我妈来排这个榜，估计第一轮就得刷掉几个。//谁能把她那张退货单看明白，谁再进下一轮。')
patch('draw.js',"for(const part of t.split('\\n')){","for(const part of t.split('\\n')){let base=out.length;")
patch('draw.js','}if(l)out.push(l.trimEnd())','''}if(l)out.push(l.trimEnd());
 if(out.length>base+1){
  let prev=out.at(-2),last=out.at(-1),breaks=[];
  for(let z=1;z<prev.length;z++){let rest=prev.slice(z)+last;if(ctx.measureText(rest).width>w)continue;
   if(/[。！？；，、]/.test(prev[z-1])&&!/[」”）】]/.test(prev[z])&&z>=prev.length*.52)breaks.push(z)}
  let z=breaks.at(-1);
  if(!z&&ctx.measureText(last).width<sz*3.5&&prev.length>6){
   let n=prev.length-3;while(n>=3&&(/[A-Za-z0-9%., ]/.test(prev[n-1])||/[，。！？、」”）】]/.test(prev[n])))n--;
   if(n>2&&ctx.measureText(prev.slice(n)+last).width<=w)z=n}
  if(z){out[out.length-2]=prev.slice(0,z);out[out.length-1]=prev.slice(z)+last}
 }''')
patch('draw.js','if(show)label(l,x,y+sz*lh/2,sz,col,400,w+5)','if(show)label(l,x,y+sz*lh/2,sz,col,400,w+5)')
patch('draw.js','Math.max(...ls.map(l=>ctx.measureText(l).width))+64','Math.max(...ls.map(l=>ctx.measureText(l).width))+64')
patch('ui.js',"if(!p.body.trim())warn=","if(p.mode==6&&!p.custom&&p.unready)warn='请先选择相关画面。';\\n else if(!p.body.trim())warn=".replace('\\n','\n'))
patch('ui.js',"let ref=m==6&&!PHOTOS[p.ref]?'29':p.ref;", "let ref=p.ref;")
patch('ui.js',"if(m==6&&ref!=p.ref)","if(m==6&&!PHOTOS[p.ref])")
patch('ui.js',"if(p.mode==6&&!p.custom&&p.unready)","if(p.mode==6&&!p.custom&&!PHOTOS[p.ref])")
patch('ui.js',"'+ids.filter(k=>!image||PHOTOS[k])","'+(image&&!PHOTOS[p.ref]?'<option value=\"\" selected disabled>选择相关画面</option>':'')+ids.filter(k=>!image||PHOTOS[k])")
patch('ui.js',"$('mode').value=p.mode;","$('reset').textContent=POSTS[id]?'恢复示例':'删除草稿';$('mode').value=p.mode;")
patch('ui.js',"$('num').textContent=p.n?", "$('num').textContent=p.n?")
patch('ui.js',"if(!drafts[id]){toast", "if(!drafts[id]){toast")
patch('ui.js',"$('name').value=pref.name;", "$('name').value=pref.name;")
patch('ui.js',"$('status').textContent='已保存在本机浏览器 · 仅供排版，不会自动发布'","$('status').textContent='已保存在本机浏览器 · 仅供排版，不会自动发布'")
patch('ui.js',"$('#id')","$('#id')") if False else None
patch('ui.js',"if(m==6)html=(p.custom?", "if(m==6)html=(p.custom?")
patch('draw.js',"let h=paint(p,fs,false);","let h=paint(p,fs,false);")
patch('index.html','<button id="backup" class="b">导出草稿</button>','<button id="backup" class="b" title="导出已改过的帖子，未改时导出当前文字">导出文字</button>')
patch('style.css','max-height:44vh','max-height:54vh')
