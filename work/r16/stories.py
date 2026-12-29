from pathlib import Path
import json,sys,re,html
w=Path(__file__).resolve().parent;s=w/'stage';h=s/'radar';dest=s/'热点选题';dest.mkdir(exist_ok=True)
sys.path.insert(0,str(h))
import refresh,front
d=refresh.prior(refresh.OUT);a=front.data(d)['analytics']
def read(x):return json.loads(x.read_text(encoding='utf-8-sig'))
def get(k):return read(w.parent/('r16'+k)/'stories.json')
r={x['id']:x for k in ['bge','finance','fix']for x in get(k)}
def mk(k,title,hook,body,thought,caveat,route,more=[]):
 r[k]=dict(id=k,date='2026-12-23',lane='研究手记',title=title,hook=hook,body=body,thought=thought,caveat=caveat,sources=[dict(title='本地复算与样本',url='../AI前沿总览.html#analysis/'+route)]+[dict(title=t,url=u)for t,u in more])
mk('r1','准确率 86%，四次例外全漏了','有个预测办法，连一行代码都不用写。','把四家公司连着七个季度的现金购建支出占收入比例遮住，每次都猜它比上季高。二十八次，猜对二十四次。听起来挺厉害吧？可要是你想知道，什么时候这笔支出终于不再跑得更快，那四个季度，它一次也没提醒你。','你愿意付钱请人提醒你的，往往就是那四次例外。先问它漏掉了什么，再问它总共猜对多少。','公司季度回放。占比上升与营收增长是两件事，这里没有回测股价或收益。','finance',[('76 行财报原表','../四家公司季度财报.csv')])
mk('r2','听完一整年访谈，明年会猜得更准吗？','要是明年只能跟两个研究方向，你听谁的？','把采访里的主话题数一遍，选最常聊的两个。还有个偷懒的办法，直接抄去年论文占比最高的两个方向。固定十本期刊，回放三个完整年度，后者拿到了全部六个前二席位。以后听访谈，我想少抄几个热词，多记一句他在哪一步卡住了。','热门方向，翻目录就能看见。一个人讲到自己为什么做不下去的时候，我才舍不得按快进。','仅十刊等权、八方向和三个历史窗口。不能外推到全部学科。','ideas',[('逐年回放','../技术方向预测回放.csv')])
mk('r3','那场早了 363 天的访谈','访谈比论文早将近一年，算提前预见了吗？','讲 AlphaProof 的那次访谈，比 Nature 论文在线发表早了三百六十三天。可把日历再往前翻，团队早在访谈前一百一十二天就公布了竞赛表现。以后再看一段神预测，我会多找一个日期。普通人第一次能读到这件事，究竟是哪一天？','一段话听起来多有先见，取决于你把时间轴往前拉了多远。','讨论、项目公告与在线论文是不同节点，访谈没有被当作预测。','ideas',[('DeepMind 团队公告','https://deepmind.google/blog/ai-solves-imo-problems-at-silver-medal-level/'),('No Priors 访谈','https://www.youtube.com/watch?v=uX6ceY1vcUg&t=1290s'),('Nature 论文','https://www.nature.com/articles/s41586-025-09833-y')])
mk('r4','资料存得越多，怎么反而搜不到了？','收藏夹里多了七百零一份东西，你会觉得以前的东西更好找吗？','给检索系统十二道模糊的问题。只有三百零一份材料时，它有九次把指定出处放在第一。扩到一千零二份，只剩七次。有一道要找当事人谈交易陷阱的原话，排到了第五十四。下次收藏，我会顺手记一句，等哪天遇到什么问题，我会想起它。','收藏时写给未来的自己一句话。那时的你，可能连今天搜过的关键词都忘了。','低线索改写使用同一批指定材料。检索名次下降不等于回答质量必然下降。','bge')
mk('r5','最想转发的，和最想存下来的','如果一个帖子浏览涨得最快，你会拿它当下期选题吗？','挑出这轮新增浏览过万的七条帖子，先按增加了多少浏览排，再按每多一千次浏览，净增多少收藏来排。两张榜的前三名，一个都没重合。这个小样本给我一个选题办法。先想清楚，这句话是让人今天想聊，还是下周还想翻回来用？','今天想聊的事，适合开场。下周还会翻出来用的东西，值得单独写一页。','本轮七条，约四小时间隔。净收藏和浏览不能追溯到同一批读者，调整门槛会改变结论。','pulse')
mk('r6','只有一台电脑，怎么开始做研究？','没有显卡集群，也能让一个漂亮的满分露出破绽。','十二道题，给足人名和细节，让检索系统找原文，十二次全中。再把问题改成平时想不起名字时的问法，同一批材料，只剩九次排第一。一个人也可以从这里开始。留住原答案，改一句提问，记下它从哪一个词开始认不出你。','机器少的时候，先把一道题问得更好。能说清一个系统在哪儿失手，就有了下一步。','固定库 301 条，CPU 全量打分。查阅材料后设计的自测，不能外推到所有搜索。','bge')
mk('r7','今年多了十二篇，为什么占比反而降了？','一道连计算器都不用的题，能让两个研究结论同时成立。','十本期刊里，跟小模型成本相关的题名，从二〇二五年的三十一篇到了二〇二六年快照里的四十三篇。把文章合起来算，占比上升了。让每本期刊各投一票，平均占比却从百分之零点九四降到了零点七二。读到一句“变热了”，你得问问，谁多投了几票？','大刊多发十篇，和十本期刊各多发一篇，合计一模一样。一个想法传了多远，答案可就不同了。','2026 年未完结。每刊等权取十个刊内比例的平均。每篇等权按题录数加权。','ideas',[('逐刊对照','../技术方向逐刊分布.csv')])
mk('r8','会写量化代码，敢封存一年吗？','看一个量化演示，我最想按的键是保存。','有项研究让五套智能体做金融建模，代码定下来，再往后逐月测十二个月。两项任务的综合分点估计都没超过各自基线。其中一个选股结果的不确定区间，还包括打平。能跑起来值得高兴。可一旦看见后来的行情再改代码，那就是下一场考试了。','回测图最值得配的一张截图，可能是那份代码最后一次修改的时间。','QuantModelBench 预印本，限特定任务、基线与模型，不能据此推出任何市场收益。','finance',[('QuantModelBench 预印本','https://arxiv.org/html/2612.22068v1')])
r['t8']=dict(id='t8',lane='技术前沿',date='2026-12-11',title='同一件家务，再让 AI 做四遍',hook='演示视频里最让我好奇的，是没放出来的那四次。',body='Meta 研究团队做了三十七个模拟生活场景，每个跑五遍。看其中一个模型的最高推理档，五次里只要成功一次，过关的场景占百分之五十一点四。要是五次都得办妥，只剩百分之五点四。你让它每天照看一次日程，哪一个数字更像你过的日子？',thought='一次成功，足够让人愿意试试。连续五次都办妥，我才会慢慢忘记去检查它。',caveat='PSIVal 模拟场景，Muse Wonder Full 最高推理档。不能把场景比例当成个人日常使用的成功率。',sources=[dict(title='Meta PSIVal 技术报告',url='https://research.meta.ai/blog/psival')])
r['f6']['title']='数据中心收入翻倍，租卡也涨价吗？'
r['f5']['title']='美光的六成五，算的是什么？'
r['r1']['body']=r['r1']['body'].replace('什么时候这笔支出终于不再跑得更快','什么时候这项占比会停止上升')
r['t2']['title']='AI 和标准答案不一样，谁错了？'
r['t6']['title']='下载只要 17.4 GB，电脑就够用吗？'
order='x1 t1 f1 r1 x4 t2 r4 f2 x2 t8 r5 x3 f3 t3 r6 x7 t4 f4 r3 x5 t5 r2 f5 x8 t6 r7 x6 f6 t7 r8'.split()
assert set(r)==set(order) and len(order)==30
why=['失败实验的个人共鸣，能接研究生与转行读者','先给出悬念，再用两种停下来的时间解释','一家公司改变合计符号，适合配四行表格','用人人都能猜的答案拆解准确率','让观众立刻想到自己被退回的文档','把低通过率和改答案的故事放在一起']
proof={
'x1':'Noam Brown  ·  扑克研究与失败记录','x2':'Neel Nanda  ·  职业选择','x3':'Google Research  ·  50 次自动微调','x4':'Claude  ·  Opus / Sonnet 5.6','x5':'Kimi  ·  长上下文与会议记录','x6':'Claude Devs  ·  代码复核','x7':'OpenAI  ·  两天的引擎原型','x8':'Sebastian Raschka  ·  同机推理对照',
't1':'DuplexCUA-Bench  ·  中断测试','t2':'AI4Sci-Bench  ·  100 项科研任务','t3':'Boson AI  ·  110 种语言','t4':'AgentForgetBench  ·  记忆更新','t5':'Anthropic  ·  多智能体并行','t6':'Meta  ·  Glimmer 1.5','t7':'Tare  ·  调参预算对照','t8':'Meta PSIVal  ·  37 个模拟场景',
'f1':'四家公司  ·  2026 年第三季度','f2':'Oracle  ·  2027 财年第二季度','f3':'Meta  ·  融资租赁本金','f4':'Amazon  ·  单季与滚动十二个月','f5':'Micron  ·  业务部门构成','f6':'NVIDIA  ·  芯片收入与租价',
'r1':'财报回放  ·  28 次方向判断','r2':'访谈回放  ·  10 刊与 8 个方向','r3':'AlphaProof  ·  三个公开日期','r4':'BGE  ·  两套候选库','r5':'X 观察  ·  7 条双快照样本','r6':'本机检索  ·  12 对问题','r7':'论文题录  ·  两种权重','r8':'QuantModelBench  ·  逐月预测'}
examples={x['id']:x for x in a['x']['rows']}
out=[]
for i,k in enumerate(order,1):
 v=r[k];v.update(no=f'{i:02}',proof=proof[k],pick=why[i-1] if i<=len(why)else'')
 if v.get('pid'):
  x=examples[v['pid']];assert x['url']==v['sources'][0]['url']
  v['observed']=x
 assert v['sources'] and v['body'] and v['thought']
 out.append(v)
(dest/'选题数据.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
print(len(out),sum(len(t['sources'])for t in out))

