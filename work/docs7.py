from pathlib import Path
import sys
src=Path('work/v7')
sys.path.insert(0,str(src/'radar'))
import paper_lab as lab
d=lab.snapshot()
rows=[]
for code,name,issn,group in d['catalog']:
 a=[r for r in d['audit'] if r['code']==code]
 url='https://www.jmlr.org/papers/' if code=='JMLR' else 'https://api.crossref.org/journals/'+issn
 rows.append(f"| [{name}]({url}) | {code} | "+' | '.join(str(sum(r[k] for r in a)) for k in ['total','kept','matched','cites'])+' |')
s="""# AI 技术思想的传播、演变与预测能力

[打开交互页面](AI论文与思想追踪.html)　·　[查期刊](AI论文与思想追踪.html#papers)　·　[查引用](AI论文与思想追踪.html#edges)　·　[跨年对比](AI论文与思想追踪.html#topic=tool)　·　[预测回放](AI论文与思想追踪.html#tests)

本次论文快照截至 2026-12-22，访谈快照截至 2026-12-21。正文的数字与以下版本对应，后续手动重采以页面和表格为准。

## 先读这三个发现

**公开讨论的时间差。** 15 组访谈与论文对照里，9 组至少有一名受访者参与署名，6 组只作同题对照。6 组访谈早于期刊上线，8 组晚于期刊上线，1 组只核到出版月份。6 组里有 3 组已有项目材料公开，其余 3 组也有更早的方向、计划或收稿记录。没有据此给嘉宾记预测分。

最容易复核的是 [AlphaProof](AI论文与思想追踪.html#talk=y24proof)。[团队公布竞赛表现](https://deepmind.google/blog/ai-solves-imo-problems-at-silver-medal-level/) 后过了 112 天才有 [No Priors 访谈](https://www.youtube.com/watch?v=uX6ceY1vcUg&t=1290s)，再过 363 天才有 [Nature 在线论文](https://www.nature.com/articles/s41586-025-09833-y)。适合复盘的是人工转写、机器搜索与形式化检查各消耗多少时间。仅用期刊日期计算提前量会高估访谈的新颖性。

**扩散范围。** 在固定的 10 刊中，与工具、智能体、记忆等词相关的题名从 2022 年 5 篇、覆盖 3 刊，变为 2025 年 10 篇、覆盖 6 刊。2026 年截至采集日有 28 篇、覆盖 8 刊。将门槛提高到每刊至少两篇，三期对应 2、3、5 刊。词表也会命中传统多智能体学习，无法把全部增量归为大模型智能体。对照来看，2022 至 2025 年视频方向从 8 篇增到 14 篇，两年均只覆盖 2 刊。[逐刊核对分子与分母](技术方向逐刊分布.csv)

**预测力的上限尚不清楚。** 每个年度窗口仅比较八个方向在下一年的排序。三个完整目标年，访谈频次均落后于沿用上年论文排序的简单基线。若改问哪个方向升温更快，2024 年访谈与次年增量的秩相关较高，前两期结果较弱。只有三期完整时间窗口，不能据此挑选明星、推断因果或判断投资回报。

| 起始年 → 目标年 | 访谈期数 | 访谈与次年排名 | 论文延续与次年排名 | 访谈与次年增量 |
|---|---:|---:|---:|---:|
"""+'\n'.join(f"| {t['year']} → {t['year']+1}{'（未完年）' if t['year']==2025 else ''} | {sum(a[1] for a in t['points'])} | {t['interview']:.4f} | {t['prior']:.4f} | {t['growth']:.4f} |" for t in d['tests'])+"""

## 13 本期刊的采样范围

这是一组按技术方向挑选的代表性期刊。没有使用影响因子或分区来认定“顶刊”，也没有包含 NeurIPS、ICML、ICLR 等会议。2022 至 2026 年共 65 个期刊年度组，源目录计 47,423 条，保留 13,266 条候选。链接指向各刊的登记资料或目录。[按年查询原始来源及排除数](期刊年度覆盖.csv)

| 期刊及来源 | 代码 | 原始数 | 研究候选 | 命中八方向之一 | 有被引数 |
|---|---|---:|---:|---:|---:|
"""+'\n'.join(rows)+"""

- 12 刊使用 [Crossref 期刊接口及日期过滤](https://www.crossref.org/documentation/retrieve-metadata/rest-api/rest-api-filters/)，限定 journal-article。按 DOI 去重，遇到总数与唯一数不符时按相反顺序补查。请注意同一时点下唯一数相等也无法排除出版方漏登。[请求清单](radar/paper_sources.json) 记录期刊、年、URL、源记录数和当页条数，重试页不能直接相加。
- [JMLR 第 23 至 27 卷](https://www.jmlr.org/papers/) 采用官网文章目录，按文章 URL 标识。只记录目录可见的年份，缺 DOI 和引用数时留空。个案另查出版日期，例如 [PaLM 原刊首页](https://www.jmlr.org/papers/volume24/22-1144/22-1144.pdf#page=1) 载明 2023 年 8 月，故在时间对照中保留月份。
- 题名或日期缺失、明显更正、撤稿及社论等按规则排除。一般要求作者字段存在。Nature、Science、Nature Methods 增加 AI 相关题名筛选，前两刊另筛编号，有参考数量时要求至少 4 条。手工核验的个案与直接引用可保留不符合主题门槛的论文。三刊均不参与趋势回放。另 10 刊作宽口径参照，分母中可能有综述、评论、非 AI 论文。未逐篇核对全文或同行评审状态。
- [全部题录](AI期刊论文数据.csv) 的统计日期使用 Crossref issued，另留 published-online 字段。时间对照优先采用人工核对的原刊上线日，Science 等可能早于卷期日。无法精确到日就不计算天差。早期材料是已找到的相关记录，可能仍有更早版本。收稿时间不等同于公开时间。
- 11,498 条记录有 [Crossref 被引计数](https://www.crossref.org/documentation/cited-by/)，其余 1,768 条缺失。数值是采集快照，受参考文献登记覆盖、论文年龄及期刊偏差影响，不参与历史预测。百分位等于 100 乘以组内被引更少的条数与并列条数一半之和，再除以有计数的同刊同年候选数。只用于筛选阅读对象。

## 关系和传播怎样判定

[时间对照表](访谈与论文时间差.csv) 记录来源、视频位置、署名关系、早期材料、日期差、推断局限与可做的实验。日差按材料日期减访谈日期计算。正值表示访谈更早。姓名只作检索线索，例如多个作者可能都署名 Mu Li，未凭拼音自动关联到李沐。确定身份需回到个人主页、单位、合作者与原文互证。

[直接引用表](论文直接引用.csv) 含 10 条人工核对的引用。箭头从前作指向引用它的后作。可从 [FunSearch](https://www.nature.com/articles/s41586-023-06924-6) 跟到 [LegoNE](https://www.nature.com/articles/s41467-026-74003-1)，比较在具体实例上评估程序与对最坏情形给出保证的区别。LegoNE 所在的 Nature Communications 仅为链路补充，不纳入 13 刊汇总。这 10 条集中于自动科研，不能代表完整引文网络。引用本身也无法证明作者相识、合作或接受了某个观点。

## 如何复算

1. 131 期手工访谈各取一个主方向。每篇题录按规范化英文题名匹配八组规则，可多选。754 条至少命中一项，固定十刊中有 723 条。规则在 [paper_lab.py](radar/paper_lab.py) 的 RULES 和页面各方向的展开项。未命中不表示没有相关研究。尤其是工作影响、实时交互等稀疏方向，论文数很少，容易被单篇改变。
2. 每年每刊先用命中数除以纳入数，再对十刊取算术平均，以免大刊主导。覆盖广度另外统计至少 1 篇和至少 2 篇的刊数。各项口径分别见 [技术方向逐刊分布](技术方向逐刊分布.csv) 和 [技术方向预测回放](技术方向预测回放.csv)。
3. 用当年访谈主方向频次、当年论文占比两种信号分别排列八个方向，和次年论文占比计算 Spearman 秩相关。并列取平均秩。另算访谈频次和次年占比减当年占比之间的秩相关。每次去掉一本专业期刊复算，报告最低与最高值。这个范围只衡量期刊选择敏感度。
4. 样本与词表均为事后选择。当前题录无法复原当年每一天数据库真实可见的状态。期刊发表时滞、访谈的语言和节目分布以及关键词宽窄都会改变结果。下一轮可在预测截止日前冻结节目来源、词表、分母与预测值，给每条有明确期限的表述登记事件、判断规则、基线和反例，届时对全部登记项统一复核。只有这样才适合评估前瞻价值。

## 手动更新与复现

直接打开页面即可查询，不需要 GPU 或网络。点外链时才访问原站。完整包内含代码、清洗后的题录、请求清单和审核材料，未打包原始 API 大响应或论文全文。运行“离线自检.cmd”会用内嵌数据重算各表、题录分布、时间差和预测回放。以下是需要联网重新采集时的可选命令，在完整包解压目录运行，建议先保留一份旧快照。

```powershell
python -B -X utf8 radar/journal_fetch.py journal-cache --until 2026-12-22
python -B -X utf8 radar/paper_lab.py journal-cache
python -B -X utf8 radar/verify.py
```

第一步使用 Python 3.10 以上版本的标准库，支持同目录续传。第二步生成论文页面和六张表，会覆盖当前文件。第三步检查一致性。此版固定为 2022 至 2026 年，运行同一命令时网站可能已经补录，特别是 JMLR 只按整卷取数。要刷新全部计数，应指定全新的缓存目录。手动“更新情报.cmd”仍仅负责原有情报任务，不会重抓期刊。没有启动定时任务。
"""
assert sum(bool(x['tags']) for x in d['papers'] if x['code'] not in ('Science','Nature','NatMeth'))==723
(src/'论文研究方法.md').write_text(s,encoding='utf8')
for filename,txt in [('项目说明.md','[AI 论文与思想追踪](AI论文与思想追踪.html)　·　[论文研究方法与来源](论文研究方法.md)　·　[期刊题录](AI期刊论文数据.csv)\\n\\n从时间对照、直接引用和方向演变进入 13 刊样本。论文采集独立手动运行，原有工作台与本地记录仍可使用。'),('使用说明.txt','新增「AI论文与思想追踪.html」。从时间对照查看访谈与论文先后关系，从期刊论文查 13 刊题录，从直接引用回原文，从方向演变查看十刊分布，从预测回放比较访谈与论文延续基线。方法与单独采集命令见「论文研究方法.md」。')]:
 f=src/filename
 head,body=f.read_text(encoding='utf-8-sig').split('\n',1)
 if txt[:15] not in body:f.write_text(head+'\n\n'+txt.replace('\\n','\n')+'\n'+body,encoding='utf-8-sig' if filename.endswith('txt') else 'utf8')
release=Path('work/release6.py').read_text(encoding='utf-8-sig').replace('v6','v7')
Path('work/release7.py').write_text(release,encoding='utf8')

