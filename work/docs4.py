from pathlib import Path
from collections import Counter
import csv,sys
b=Path('work/v4')
sys.path.insert(0,str(b/'radar'))
import interviews as v,curation
m=v.attach(curation.build())
d=m['recent'];n=d['names']
rs=d['entries'];recent=[x for x in rs if x['date']>='2026-09-23']
assert len(recent)==23 and len([x for x in rs if x['date']>='2026-11-22'])==10
assert len(set(x['url'] for x in rs))==len(rs)
assert len(m['nodes'])==84 and len(m['edges'])==113
assert len(list(csv.DictReader((b/'近期访谈与人物连接.csv').open(encoding='utf-8-sig'))))==60
p=b/'项目说明.md';s=p.read_text(encoding='utf-8-sig')
s=s.replace('41 个节点和 52 条人工整理的关系','84 个节点和 113 条有出处的关系').replace('## 两条会改变判断的关系','''## 近期访谈与人物连接

[访谈页与原关系图](AI研究者与团队-关注清单和关系图.html) 默认显示 2026 年 9 月 23 日至 12 月 21 日。窗口内有 23 期，最近 30 天有 10 期。切换全部年份可看 32 期，含文字专访及更早的背景访谈。[近期访谈与人物连接表](近期访谈与人物连接.csv) 前 32 行为节目，随后 28 行是论文、技术贡献和大会等关联依据。表内次数与旧版公开交流记录有交集，不能相加。时间按节目或出处标注的发布日计算，录制时间可能更早。日期窗口相对本版选编日固定。

**怎样看一条关系。** 点击卡片姓名查此人的其他访谈。点击关联期数能区分共同嘉宾和共同主持人。专题上半区会同时展示背景年份，时间和主题筛选作用于下方节目列表。在研究台的「关系探索」中可以选任意两个已收录的节点，查看逐段证据。人物参加同一场会议，只表示在同一份议程列名。

**可以马上做的三个研究问题**

1. **做系统研究。** 对照 [12 月 2 日 Smola 访谈](https://supercompanies.captivate.fm/episode/why-senior-engineers-should-be-driving-the-agents-with-alex-smola-boson-ai) 与 [12 月 17 日 Boson 虚拟人评测](https://www.boson.ai/blog/realtime-avatar-bench)。列出被打断后还在说话、画面继续动和错误接续三类现象。分别记录最后一帧、最后一段声音与新回答恢复的时间，检查一个总延迟指标能否区分三种失败。
2. **做自动科研评估。** 对照 [11 月 19 日 Kavukcuoglu 的产品反馈讨论](https://www.youtube.com/watch?v=FORdPIWOH5k&t=1480s) 和 [同日 McGrew 的自动化访谈](https://www.youtube.com/watch?v=_wLzJINt9iQ&t=147s)。冻结任务预算，连续三轮比较首次配置耗时、候选数量、隐藏测试通过率和人工复核时间。若节省只出现在第一轮，则连续加速的假设缺少支持。
3. **做产品成本验证。** 对照 [12 月 16 日 Guestrin 的小模型访谈](https://twimlai.com/podcast/twimlai/self-improving-ai-bends-cost-quality-curve) 与 [11 月 17 日的企业推理选择](https://twimlai.com/podcast/twimlai/buying-tokens-vs-building-ai-factory)。按任务分组核算调用、重试、失败和复核。保持最低服务质量一致，再比较每个成功任务的费用。先用匿名记录试算，再访谈真实使用者。

## 两条会改变判断的关系''')
s=s.replace('还需','还需')
s=s.replace('## 怎样验证','''## 访谈资料如何维护

访谈选编保存在 radar/interviews.json。人工核对原始来源后可补充节目与关系，维护时应同时检查最新筛选窗口和资料统计。执行 `python -B -X utf8 radar/interviews.py` 重新生成独立地图和 CSV，再运行手动更新重建研究台。仅浏览时无须执行这些步骤。原有的 16 项关注清单与 17 条公开交流记录保留在独立标签中。

## 怎样验证''')
p.write_text(s,encoding='utf-8-sig')
p=b/'使用说明.txt';s=p.read_text(encoding='utf-8-sig')
s=s.replace('三分钟演示','''新加入的访谈页

打开 AI研究者与团队-关注清单和关系图.html，直接进入近期访谈。也可以在主研究台点「关系探索 → 近期访谈」。默认范围为本版选编日 2026 年 12 月 21 日及之前的 90 天。9 条人物专题会引用更早的论文与访谈，节目列表可切换近 30 天、近 90 天和全部年份。点击主持人或嘉宾将跨年份查找本人。节目日期不代表实际录制日，较晚发布的回顾视频不重复计数。

近期访谈与人物连接.csv 收录 32 期节目和 28 条补充证据。第 3 列可区分访谈、文字专访、校方专访和各类背景材料。人物网络中用「仅直接交流与共事」排除仅在同一大会出现的联系。播客或团队的最新更新可在情报库中另查，人工访谈选编不会自动更新。

三分钟演示''')
p.write_text(s,encoding='utf-8-sig')
print('recent',len(recent),len(set(k for t in recent for k in t['hosts']+t['guests'])),Counter(t['date'][:7] for t in recent))

