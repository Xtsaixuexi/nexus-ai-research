from pathlib import Path
import json,shutil,sys
w=Path(__file__).resolve().parent;s=w/'stage';h=s/'radar';dest=s/'热点选题'
def edit(p,a,b):
 t=p.read_text(encoding='utf-8-sig')
 if b in t:return
 assert a in t,a
 p.write_text(t.replace(a,b,1),encoding='utf8')
def intro(p,txt):
 t=p.read_text(encoding='utf-8-sig')
 if txt not in t:p.write_text(t.split('\n',1)[0]+'\n\n'+txt+'\n'+t.split('\n',1)[1],encoding='utf-8-sig' if p.suffix=='.txt'else 'utf8')
doc='AI数据分析报告.md'
shutil.copyfile(w.parent/'r16finance'/doc,s/doc)
intro(s/'项目说明.md','''[五组数据分析](AI前沿总览.html#analysis)　·　[固定样本深度报告](AI数据分析报告.md)　·　[热点选题台](热点选题/热点选题台.html)　·　[前六期拍摄单](热点选题/首发六条拍摄单.md)

**2026 年 12 月 23 日分析版**　打开总览点“数据分析”，可分别查看现金流、访谈预测、X 互动、来源贡献、BGE 扩库。切换口径只改变展示，右上角导出该分析页的完整底层数据。近期新增的严格时分口径排除日期不精确及只有转述时间的记录。访谈回放只取连续覆盖的十刊。编辑于 12 月 23 日的深度报告和 30 期内容保留当时证据，后续手动更新不改写它们。

[全部文案](热点选题/30期文案与证据.md)附原始来源，图片、正文和估时字幕使用同一编号。按钮仅复制、保存本地文件。浏览器内更改署名和风格后请下载图片，关闭后还原为示例。所有口播为原创评论和研究材料概述。

常规更新会同步重建当前来源、X 统计、财报和论文汇总。检索实验单独消耗 CPU，日期不一致时标记历史样本。双击「重算扩库评测.cmd」重算 24 道指定目标题和 7 道专题的完整分数并同步页面。「重算专题匹配.cmd」只重算情报存档中的 7 题。两个脚本都不会替换已发布的选题包。
''')
intro(s/'使用说明.txt','新版入口　AI前沿总览.html → 数据分析。固定研究报告见 AI数据分析报告.md。短视频内容见 热点选题/热点选题台.html。30 篇各有口播、竖版观点图与估时字幕，编号一一对应。重算扩库评测.cmd 在本机重算 31 道题的全量打分，需本地 BGE 缓存。')
intro(s/'BGE检索说明.md','扩库诊断请参考 [数据分析](AI前沿总览.html#analysis/bge)。双击「重算扩库评测.cmd」可加载本机中文模型对 31 题重算并更新页面。仅复核已有分数请运行 `python -B -X utf8 radar/bge_analysis.py --check`。固定指定目标保持不变，网址合并仅作为敏感性对照。')
edit(h/'insights.js',"${btn('datajson',k,'导出本页数据 ↓','small')}", """<div class="row">${local('AI数据分析报告.md','深度报告','btn small')}${btn('datajson',k,'导出本页数据 ↓','small')}</div>""")
edit(h/'front.js','<a href="#analysis/feed">各来源新增贡献 →</a>', """${local('AI数据分析报告.md','完整分析报告')}　<a href="#analysis/feed">各来源新增贡献 →</a>""")
pts=[
('你上次放弃的项目，今天还值得再试一次吗？','镜头先对着一个划掉的实验标题，旁边写“想法有问题”与“当时做不到”。讲到周末那一步时，圈出第二行。','结尾留给观众一句话。你的旧项目里，哪一个条件已经变了？'),
('同样是听见你喊停，一个停了嘴，一个停了手。','用自己做的空白表单当演示。口头说“停”时，手指悬在按钮上，切到 86.7% 与 13.3%。演示画面标注“情景示意”。','交代英文网页中断测试，避免把两款系统的结果说成全部 AI 的表现。'),
('负 264 亿，遮住其中一行，变成正 84 亿。','先露出四家公司合计的现金差额，再盖住 AMZN。打开总览的数据分析，切换“剔除亚马逊”，最后回到各公司明细。','保留“经营现金流减现金购建支出”和单位，别把差额说成亏损。'),
('我每次都说同一个答案，居然也能对 24 次。','纸上画 28 个格子，先圈出 24 个，再把没圈到的四个涂深。停一秒，再说这四次才是需要提醒的时刻。','保留四家公司、七季和严格上升的口径，避免把历史命中率当作下次胜率。'),
('测试新模型，我会先翻出被退回的旧文件。','自己做一张分母悄悄变过的示例表。先藏起批注，最后一秒再放出来，让观众也参与挑错。','示例中不要放工作隐私。两模型对比是建议的实验，不能给出未测试的胜负。'),
('如果 AI 跟参考答案不一样，你先查谁？','用一页手写纸分两列，左边写模型结果，右边写参考结果。先圈出单次通过率，讲到研究者复算再把圈移到右列。','这是一个具体案例。结尾落在研究者重新计算的动作上，别扩展成 AI 普遍胜过科学家。')]
data=json.loads((dest/'选题数据.json').read_text(encoding='utf8'))
lines=['# 再想一步　首发六条拍摄单','','[选题台](热点选题台.html)　·　[六张观点图](先拍这六条.png)　·　[全部文案](30期文案与证据.md)','',
'如果今天只拍一条，想讲个人成长选 01，想讲 AI 产品选 02，想做金融分析选 03。每条有两个开场，实际录制任选其一。字幕与原开场对应，选备用开场就重新对齐第一段。','']
for v,(alt,cam,end) in zip(data,pts):
 v.update(alt=alt,cam=cam,ending=end)
 n=v['no']
 lines+=[f"## {n}　{v['title']}",'',f"[选题卡](热点选题台.html${n})　·　[原稿](口播/{n}.txt)　·　[字幕](字幕/{n}.srt)　·　[观点图](观点图/{n}.png)",'', '**开场 A**　'+v['hook'],'','**开场 B**　'+alt,'','**怎么拍**　'+cam,'','**收尾提醒**　'+end,'']
lines+=['## 内容复盘','','推荐顺序反映题材与表达差异。X 上有多少互动，无法直接推断抖音播放量。每期记录发布时间、稿长、开场版本和同一观察窗口的实际播放数、完播率、收藏和评论。','',
'想判断开场是否奏效，先看前几秒留存。想判断内容是否值得保存，比较每千播放收藏数并保留原始播放量。平台未提供的指标留空。跨题材、时段和账号的比较会受推荐分发影响，不能把差异全部归因于标题。','',
'| 期号 | 开场版本 | 发布时间 | 观察时长 | 播放数 | 初段留存 | 完播率 | 收藏 | 有价值的评论或后续问题 |','|---|---|---|---|---|---|---|---|---|']+[f'| {i:02} | | | | | | | | |'for i in range(1,7)]
(dest/'首发六条拍摄单.md').write_text('\n'.join(lines),encoding='utf8')
data[0]['thought']='给失败的项目多留一行注释。那年卡住你的，究竟是想法本身，还是手边的工具？'
data[0]['pick']='留住实验记录的理由，也适合正在换方向的人'
data[11]['title']='旧模型赢了，账单谁付？'
data[2]['thought']='四家公司加起来看，有个缺口。拆开看，才知道这个缺口有多依赖其中一家。'
data[10]['title']='浏览前三，收藏密度一个也没进前三'
(dest/'选题数据.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
edit(w/'studio.html','<a href="30期文案与证据.md">','<a href="首发六条拍摄单.md">首发拍摄单</a><a href="30期文案与证据.md">')
edit(w/'studio.html','<div class="line"></div><h3>原始材料</h3>',"""${t.alt?`<details class="measure"><summary style="cursor:pointer;font-weight:600;color:#0d5c50">换个开场 · 镜头怎么拍</summary><p class="opening" style="font-size:16px;margin-top:10px">${esc(t.alt)}</p><p>${esc(t.cam)}</p><p>${esc(t.ending)}</p></details>`:''}<div class="line"></div><h3>原始材料</h3>""")
edit(w/'studio.html','${t.pick?`<div class="sub">推荐理由　${esc(t.pick)}</div>`:\'\'}','${t.pick?`<div class="sub">推荐理由　${esc(t.pick)}</div>`:\'\'}')
edit(w/'studio.html','${esc(t.title)}</b></button>',"""${esc(t.title)}</b>${t.observed?`<small style="margin-top:5px">浏览 +${t.observed.views.toLocaleString('zh-CN')} · 收藏 ${t.observed.saves>0?'+':''}${t.observed.saves}</small>`:''}</button>""")

