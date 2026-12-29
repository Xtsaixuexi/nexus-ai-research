from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
v=root/'v8'
r=v/'radar'
def fix(f,old,new):
    s=f.read_text(encoding='utf-8-sig')
    if new in s:return
    assert s.count(old)==1,old
    f.write_text(s.replace(old,new),encoding='utf8')
fix(r/'finance.js','${E(b.limit)} 方法设计时已经看过样本，尚无独立测试集。','${E(b.limit)}')
fix(r/'finance.js','[0,1,3,2].map','[0,1,2,3].map')
fix(r/'finance.js','<div id="point"></div></section>',"""<div id="point"></div></section>
 <section class="card"><div class="bar"><h2>时点测试 · 112 题</h2><a class="push" href="时点测试题.csv" download>空白题表 ↓</a><a href="时点测试答案.csv" download>对照答案 ↓</a></div>
 <p>7 个节目日期 × 4 家公司 × 4 个指标。每题只认当日及之前的样本内 SEC 10-K 和 10-Q。以下例题固定为本期节目的发布日期，与上方手选查询日独立。</p><div id="quiz"></div>
 <details><summary>怎样独立评测</summary><p>只把空白题表和允许的来源交给被测系统。结果填入状态、百万美元、文件编号三列。涉及两份申报时用 | 分隔编号。未披露题只填状态，另两格留空。严格评分同时检查披露、值和引用，单独统计未披露却给数或给出处的题数。</p><p class="tiny">这 112 题由规则生成，包含共享财报和相同披露窗口。没有在此数据上宣称任何模型得分。</p><a href="radar/filing_quiz.py" download>本地评分脚本 ↓</a></details></section>""")
fix(r/'finance.js','function point(){',"""function point(){
 const anchor=D.cards[idx],stampDate=anchor.date.split('-').map(Number),q=Math.floor((stampDate[1]-1)/3),target=(stampDate[0]-(q?0:1))+'Q'+(q||4),key=D.panel.find(t=>t.period===target&&t.ticker===ticker),ok=key.filed<=anchor.date;
 $('quiz').innerHTML=`<div class="call"><b>${anchor.date}　·　${E(anchor.person)} 这期节目上线时，能查到 ${ticker} ${target} 的单季现金购建支出吗？</b><details><summary>核对结果</summary><p>${ok?'可以，金额为 '+ml(key.cap)+' 百万美元。':'尚未在限定申报中公开，应留空数值。'} 这一季结束于 ${key.end}，${out(key.refs.cap[0].url,'申报文件')} 提交于 ${key.filed}。</p>${ok?calcQuiz(key):''}</details></div>`;
 function calcQuiz(t){return t.refs.cap.map(x=>out(x.url,x.acc)).join('　减　')}
""")
fix(r/'finance.js','<a href="radar/financebench.py" download class="push">复算脚本 ↓</a>','<a href="radar/financebench.py" class="push">查看复算脚本</a>')
fix(r/'finance.js','<a href="radar/filing_quiz.py" download>本地评分脚本 ↓</a>','<a href="radar/filing_quiz.py">查看评分脚本</a>')
fix(r/'finance.js','<a class="push" href="#videos">打开全部 12 期 →</a>','<a class="push" href="#videos" id="open12">打开全部 12 期 →</a>')
fix(r/'finance.js',"const b=ev.target.closest('button');if(!b)return;", "if(ev.target.closest('#open12')){cat='fin';page=0;query=year=''}\n const b=ev.target.closest('button');if(!b)return;")
f=v/'项目说明.md'
txt=f.read_text(encoding='utf-8-sig')
line=next(l for l in txt.splitlines() if '视频表按单期去重' in l)
txt=txt.replace(line,'视频表按单期去重，共 114 期、118 个链接，其中 107 个 YouTube 和 11 个哔哩哔哩。67 期提供可点击章节。每期的核对方法及备注见视频表。另编金融专题 12 期，含两期配封面的音频，合并后共 126 期有视频、130 个视频链接。章节依原页面、视频说明或文字稿对齐，地区与剪辑差异可能影响播放和定位。未穷尽验证全部平台及地区的播放权限。')
f.write_text(txt,encoding='utf8')
for f,tag in [(v/'使用说明.txt','先看「AI金融访谈研究台.html」。请保留同级的「金融访谈叠屏」文件夹。7 张图片可单独保存。「访谈视频总索引.csv」汇总 131 期旧档与 12 期金融专题，含未确认原片的 17 期。时点测试与财报取数方法见「AI金融研究笔记.md」。'),(v/'项目说明.md','[AI × 金融访谈研究台](AI金融访谈研究台.html)　·　[金融研究笔记](AI金融研究笔记.md)　·　[视频总索引](访谈视频总索引.csv)')]:
 s=f.read_text(encoding='utf-8-sig')
 if tag not in s:
  a,b=s.split('\n',1);f.write_text(a+'\n\n'+tag+'\n'+b,encoding='utf-8-sig' if f.suffix=='.txt' else 'utf8')
release=(root/'release7.py').read_text(encoding='utf-8-sig').replace('v7','v8').replace("'.css'}","'.css','.png'}").replace('        shutil.copy2(v8/f,out/f)','        (out/f).parent.mkdir(parents=True,exist_ok=True)\n        shutil.copy2(v8/f,out/f)')
(root/'release8.py').write_text(release,encoding='utf8')

