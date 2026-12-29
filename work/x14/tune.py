from pathlib import Path
w=Path('work/x14')
def edit(f,rep):
 p=w/f;s=p.read_text(encoding='utf-8-sig')
 for a,b in rep:
  if a in s:s=s.replace(a,b)
  elif b not in s:print(f,a)
 p.write_text(s,encoding='utf8')
for f in ['build.py','board.html']:
 edit(f,[('人工精读','重点精读'),('人工选例','定向选例')])
edit('app.js',[("...new Set(all.map(x=>x.cat)),'高热'","...new Set(all.map(x=>x.cat)),'近7天','高热'"),("focus==='全部'||o.cat===focus","focus==='全部'||(focus==='近7天'&&o.date>='2026-12-16')||o.cat===focus"),("focus=t;sel='';study(true)","focus=t;sel='';if(t==='近7天')$('sort').value='date';study(true)"),("每千次浏览收藏","每千次浏览收藏"),("日期","日期")])
edit('art.txt',[('Andon Labs · MMM-Bench','Andon Labs'),('@SemiAnalysis_ 与 @elonmusk','SemiAnalysis × 马斯克'),('@Fiscal_ai 与甲骨文财报','Fiscal.ai × 甲骨文'),('我对「一张显卡就能跑」这句话的期待很低。','我对「一张显卡就能跑」有一点私心。'),('AI 开店比赛，卖了 11 单的那组，输给了 0 单的。','AI 开店比赛里，卖了 11 单的那组输给了 0 单的。')])
edit('assemble.py',[("html=rd('board.html')","""b=b.replace('k=Math.min(42,fs),head=Math.min(39,k);','k=Math.min(42,fs),head=Math.min(39,k);while(head>29&&measure(s.cn,head,700)+measure("摘要 · "+s.date,head-3)>w-96)head--;')
b=b.replace("let h=xdraw(p,fs,false),fixed=!pref.native;", "if(!pref.native)fs+=8;let h=xdraw(p,fs,false),fixed=!pref.native;")
html=rd('board.html')""")])


