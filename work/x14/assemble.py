from pathlib import Path
w=Path('work/x14')
def read(p):return p.read_text(encoding='utf-8-sig')
def update(n,reps):
 p=w/n
 s=read(p)
 for a,b in reps:s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
update('notes.txt',[('15 家店全亏','15 家店都没盈利'),('再要求至少成交一单，把三组重新排名','再规定每组至少成交一单才入榜，把达标的两组重新排名'),('同一批显卡，为什么有人说涨了','同样是租显卡，为什么有人说涨了'),('转发时，谁删掉了那句保留意见','同一份预测，谁更有把握')])
update('art.txt',[('AI 开店比赛，卖了 11 单的输给了卖了 0 单的。','AI 开店比赛，卖了 11 单的那组，输给了 0 单的。'),('一个亏了 1,013 美元，一个亏了 447。','一组亏了 1,013 美元，一组亏了 447。'),('三组共 15 家店，全都亏损。','每组 5 家店，15 家店都没有盈利。'),('谁在买这张卡','谁在租这批卡'),('SemiAnalysis 谈 B300 和 GB300 的月度合约价。','SemiAnalysis 称 11 月 B300 和 GB300 租赁合约价环比降 10%。'),('但要是你往我的 Excel 里填，麻烦把那 4 亿还给我。','往 Excel 里填的时候，麻烦把负号后面的 240 改回 244。'),('你要的去年利润，是去年公布的，还是今年年报里重述过的？','去年那笔利润，你要去年年报里的原数，还是今年年报里重述后的数？')])
exec(compile(read(w/'build.py'),'build.py','exec'))
a=read(Path('work/x13/draw.js')).split('function paint(')[0]
b=read(Path('work/x13/x.js'))
b=b.replace("s.kind+(s.lang==='中文'?'原文':'中译')","'摘要'").replace('w*.52','w*.66')
b=b[:b.index(' y+=15;\n let labelText=')]+b[b.index(' y+=31;\n if(draw)box(start,top'):]
b=b.replace("nw=Math.min(measure(s.cn,head,700),w*.66)","nw=Math.min(measure(s.cn,head,700),w-74-155)")
b=b.replace("if(measure(info,head-3)>x+w-p0) info='摘要'+' · '+s.year+'年';","if(measure(info,head-3)>x+w-p0) info='摘要';")
b=b.replace("if(!pref.date||!Number.isFinite(d.getTime()))return '';","if(short)return P[sel].date.slice(5).replace('-','月')+'日';if(!pref.date||!Number.isFinite(d.getTime()))return '';")
b=b.replace('function stamp(short=false){','const START=new Date();function stamp(short=false){')
b=b.replace("dm=stamp(true)","dm=''")
b=b.replace('let y=fixed?Math.max','let y=fixed?Math.max')
b=b.replace('let x=','let x=')
b=b.replace('k=Math.min(42,fs),head=Math.min(39,k);','k=Math.min(42,fs),head=Math.min(39,k);while(head>29&&measure(s.cn,head,700)+measure("摘要 · "+s.date,head-3)>w-96)head--;')
b=b.replace("let h=xdraw(p,fs,false),fixed=!pref.native;", "if(!pref.native)fs+=8;let h=xdraw(p,fs,false),fixed=!pref.native;")
html=rd('board.html').replace('/*DRAW*/',a+'\n'+b).replace('/*APP*/',rd('app.js')+'\n'+rd('editor.js')).replace('__DATA__',rd('data.json'))
(out/'X热帖Benchmark.html').write_text(html,encoding='utf8')

