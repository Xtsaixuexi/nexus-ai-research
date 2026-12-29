import json,sys
from pathlib import Path
w=Path(__file__).resolve().parent;s=w/'stage';h=s/'radar'
def load(f):return json.loads((h/f).read_text(encoding='utf-8-sig'))
lib=load('front_library.json');m=load('front_topics.json')
reviews={
'audit':[(0,'推理时计算方法，标题没有财报核验。'),(0,'统计令牌消耗，缺少财报和原始表格。'),(1,'有财富管理应用背景，仍需查是否验证财报数字。')],
'quant':[(0,'具身智能的科学实验，缺少金融预测。'),(0,'通用推理方法，无样本外验证线索。'),(0,'具身视频世界模型，无交易时间序列。')],
'capex':[(0,'创业孵化访谈，未指向算力租金和资本开支。'),(1,'可以追踪下游算力用途，标题无法证实租价变化。'),(0,'非结构化数据匿名化，未涉及资本开支。')],
'budget':[(1,'服务端缓存配置可能用于记录实验环境，未见显存实测。'),(1,'本地推理稳定性案例，不足以比较量化成本。'),(0,'属于异常处理，未比较峰值显存或延迟。')],
'memory':[(1,'关联式记忆召回与主题接近，需要另查更新后的保留率。'),(1,'可作本地记忆实验对象，尚无误删测试。'),(2,'标题明确提出三年客户历史的记忆评测，值得优先检查任务设计。')],
'science':[(1,'降低智能体反思的开销，与等预算评测有关。'),(0,'冲突模拟评测，未涉及科研实验预算。'),(1,'实验跟踪工具有助于记录试验次数，仍缺对照结果。')],
'voice':[(1,'实时对话产品，须另查打断后的停止延迟。'),(0,'泛智能体工程讨论，缺少语音交互指向。'),(1,'可借鉴互动测量，需要确认是否包含中断指标。')]}
lib['triage']={'stamp':m['stamp'],'items':[{**hit,'topic':row['id'],'rank':i+1,'grade':grade,'reason':reason} for row in m['rows']for i,(hit,(grade,reason))in enumerate(zip(row['hits'],reviews[row['id']]))]}
lib['currentVideos']=[dict(topic='capex',date='2026-12-22',name='Jensen Huang · No Priors',title='A Conversation with Jensen Huang: Rebuilding Trust Through Action',url='https://www.youtube.com/watch?v=RW2ExRs1U3o',cue='听的时候把管理层的判断与有金额和日期的披露分开记录。'),dict(topic='science',date='2026-12-23',name='Sergey Levine · Dwarkesh Patel',title='Are the big labs about to eat robotics?',url='https://www.youtube.com/watch?v=ZEheHVY89Iw',cue='如果实验进入真实世界，机器人可用时长和失败重试该如何计入预算？',related='https://www.dwarkesh.com/p/sergey-levine-2')]
(h/'front_library.json').write_text(json.dumps(lib,ensure_ascii=False,indent=1),encoding='utf8')
j=h/'front.js';t=j.read_text(encoding='utf-8-sig')
def edit(a,b):
 global t
 if b in t:return
 assert a in t,a
 t=t.replace(a,b,1)
edit('function related(t){',"""const triage=(t,v)=>{let x=L.triage?.items.find(r=>r.topic===t.id&&r.url===v.url&&r.title===v.title);return x?`<div class="medium">${tag(['偏题','可作背景','优先核查'][x.grade],['tag warm','tag','pill'][x.grade])}　${e(x.reason)}</div>`:''}
function related(t){""")
edit("${link(v.url,v.title,'title')}</div>`\nreturn `<div class=\"card\" id=\"matches\">","${link(v.url,v.title,'title')}${triage(t,v)}</div>`\nreturn `<div class=\"card\" id=\"matches\">")
edit('机器推荐　/　待人工确认','机器推荐　/　保留原始排名')
edit('X 线索沿用转述日期。</p>','X 线索沿用转述日期。下方如有初筛标记，仅依据标题编辑，不代表全文结论。</p>')
edit('function search(){',"""function quality(){let q=L.triage;if(!q)return '';return `<details class="card"><summary>动态库的另一组测试　·　七个专题的前三名，有多少偏题？</summary><p>${dt(q.stamp)} 快照，七个问题共 21 个排名位置。按标题初筛，${sum(q.items,x=>x.grade===0)} 个偏题，${sum(q.items,x=>x.grade===1)} 个可作背景，${sum(q.items,x=>x.grade===2)} 个值得优先核查。这里考察开放检索，不能与已知目标的 12 题合并。</p><p class="meta">判断只看标题有没有明确指向研究对象和测量方法。缺乏直接证据时可作背景或暂放，尚未做独立双人标注。保留原始名次便于复查。</p><div class="scroll"><table><tr><th>专题</th><th>原名次</th><th>来源 / 初筛依据</th></tr>${q.items.map(v=>`<tr><td><a href="#topic/${v.topic}">${byid(L.topics,v.topic).name}</a></td><td>${v.rank}</td><td>${link(v.url,v.title)}${triage(byid(L.topics,v.topic),v)}</td></tr>`).join('')}</table></div></details>`}
function search(){""")
edit('<div class="split" style="grid-template-columns:var(--searchcols', '${quality()}<div class="split" style="grid-template-columns:var(--searchcols')
edit('function topic(k){',"""function newVid(t){return L.currentVideos.filter(x=>x.topic===t.id).map(v=>`<div class="entry">${tag('本期补充')}　<small>${e(v.name)}　·　${v.date} 北京时间</small>${link(v.url,v.title,'title')}<p class="meta">编辑提问　${e(v.cue)}　${v.related?link(v.related,'节目页'):''}</p></div>`).join('')}
function topic(k){""")
edit('${t.video.length} 段访谈', '${t.video.length+L.currentVideos.filter(v=>v.topic===t.id).length} 段访谈')
edit('带着问题看访谈</h2>${t.video.map', '带着问题看访谈</h2>${newVid(t)}${t.video.map')
edit('...t.video.map(x=>D.videos[x].title',"...L.currentVideos.filter(v=>v.topic===t.id).map(v=>v.title+'\\n\\n'+v.url),...t.video.map(x=>D.videos[x].title")
edit('if(g===\'log\'){let q=',"if(g==='log'){if(v.y==null&&('url'in v||'closed'in v||'reason'in v))throw Error();let q=")
j.write_text(t,encoding='utf8')
print('Triage',[(i,sum(j['grade']==i for j in lib['triage']['items']))for i in range(3)])

