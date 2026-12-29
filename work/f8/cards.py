from pathlib import Path
import json,sys
w=Path(__file__).resolve().parent
s=w.parent/'v8'/'radar'
def load(f):return json.loads(f.read_text(encoding='utf-8-sig'))
vids=load(s/'videos.json')
talks=load(s/'interviews.json')['entries']
allcards=[]
def card(key,person,org,topic,frames,lines,sec,note,check,company='MSFT',src=None,pure=False):
    item=vids[key] if type(key)==int else next(t for t in talks if t['id']==key)
    url=item['url'] if type(key)==int else item['videos'][0]['url']
    details=[]
    for frame in frames.split():
        a=load(w/(frame.split('_')[0]+'-times.json'))
        assert a['id']==url.split('=')[-1]
        z=next(x for x in a['frames'] if x['file']==frame+'.jpg')
        details.append(dict(frame=frame,fromSec=round(z['ts'],2),toSec=round(z['stop'],2)))
    text=[l.split('|') for l in lines.strip().splitlines()]
    assert len(text)==len(details)==5
    id='F'+str(len(allcards)+1).zfill(2)
    allcards.append(dict(id=id,title=topic,person=person,org=org,show=item['show'],key='fin'+str(key) if type(key)==int else key,url=url,date=item['date'],sec=sec,source=src or item['url'],company=company,lines=text,shots=details,note=note,check=check,pure=pure,file=id+'-'+person.replace(' ','')+'.png'))
card(0,'Cliff Asness','AQR','量化模型会把噪声当成规律吗？','aa_2039 aa_2051 aa_2058 aa_2064 aa_2070',"""
说到现在的模型，人们担心的是|the worry about modern models,
尤其是机器学习模型，|about ML in particular,
你可能会把问题|is that you’re
搞得过于复杂，|overcomplicating it
还会过度拟合数据。|and overfitting the data.
""",2039,'他谈的是过拟合的风险。更复杂的模型是否值得采用，取决于未见数据上的表现。此段据两份公开转写交叉校读，片段从句中开始。','按披露日期切分训练与测试期，把所有试过的模型计入日志。报告跨年度误差及结果最差的年份。','GOOGL','https://podcasts.whipscribe.com/in-the-money-with-amber-kanwar/will-ai-replace-quant-investors-cliff-asness-weighs-in',True)
card('dw14','Satya Nadella','Microsoft','模型和应用，谁能留住利润？','s_1208 s_1220 s_1231 s_1244 sx_1296',"""
所有的价值|Does all the value
都会流向模型本身吗？|migrate just to the model?
还是说，这份价值|Or does it get split
会由支撑模型运行的系统|between the scaffolding
和模型共同分享？|and the model?
""",1202,'访谈官网 21:07 起为 Nadella 的回答。scaffolding 在这里指围绕模型构建的工具、流程和运行环境。微软整体营业利润率不能直接拆分模型与应用各自的利润。','固定一类财务任务，对比裸模型与带检索、校验的完整流程。按每份通过复核的报告核算总成本。',pure=True)
card(6,'Marie Myers','HPE','财务数字能经得起重复提问吗？','m_453 m_461 m_479 m_494 m_503',"""
无论谁在哪里提问，数字都得对。|That number needs to be correct irrespective of who asked the model, where in the world.
同一份报表，换三种问法。|Ask the same question three ways.
数字、单位和期间都要一致。|Check the value, units and reporting period.
每个答案都要能回到原表。|Trace each answer back to its source table.
找不到依据时，能否拒答？|Can the system abstain when evidence is missing?
""",440,'HPE 的财务负责人提出的是可靠性要求。摘句所在章节为 07:20 至 09:38，访谈没有证明模型已达到零差错。','从四家样本中抽十个公司季度。依次交换美元和百万美元、自然季和财季、单季和累计数。把错误拆成来源、口径、算术三类。','MSFT',load(s/'quotes_yt.json')[2]['source'])
card('dw25','Jensen Huang','NVIDIA','算力的买家，决定了什么？','j_1001 j_1015 j_1024 j_1032 j_1050',"""
我们做的东西很不一样。|We build a very different thing.
一块芯片，能服务多少种客户？|How many kinds of customers can use one chip?
客户越多，闲置时间就越短吗？|Does a broader market reduce idle time?
租价下跌，利用率要提高多少？|How much extra use would offset lower rental rates?
最后算一算，多久能收回成本。|Estimate how long it takes to recover the cost.
""",985,'黄仁勋在 TPU 竞争这一章区分通用加速计算和专用芯片，谈到向不同行业出租算力。后四行是据此提出的财务问题。','把设备投入、可计费小时、租金与电费分开。公开价格只能支持情景测算，缺少合同和利用率就不填实际回收期。','GOOGL')
card('dw32','Dario Amodei','Anthropic','算力买早了，会发生什么？','dx_2884 dx_2889 dx_2897 dx_2902 dx_2917',"""
我们不知道收入究竟会多快增长。|we don’t know exactly how fast it’s going to drive revenue.
算力合同往往得提前签。|Capacity commitments can come first.
客户何时付费，仍有不确定性。|The timing of customer payments is uncertain.
若收入晚到一年，现金够用吗？|Could cash last through a year of delay?
把最差情形也算进去。|Run the downside case as well.
""",2780,'他在采购算力一章区分技术进展和经济扩散速度。摘句来自回答中段。下方上市公司只能作为行业参照，不能替代 Anthropic 的现金流。','设定相同采购承诺，将收入兑现推迟零、六、十二个月。比较累计现金缺口峰值，标清每个假设。','AMZN')
card('dw29','Dylan Patel','SemiAnalysis','开支和产能为何错位？','px_110 px_118 px_132 px_138 px_145',"""
但也有很多前期建设支出。|But there’s a lot of setup CapEx as well.
一笔钱什么时候付出去？|When does the cash leave?
设备什么时候到位？|When is the equipment delivered?
机房什么时候开始计费？|When does billing begin?
这三个日期，可能跨过几个季度。|Those dates can fall in different quarters.
""",0,'Dylan 在开场问答解释当年支出与未来可用产能的区别。现金流量表里的购建支出只对应付款的一部分信息。','把在建工程、现金购建支出与折旧分别对齐真实披露日。观察先后次序，无法拆出 AI 占比时保留空值。','META')
card(8,'Kaitlin Elliott','Morgan Stanley','九个月试点，应该验证什么？','k_159 k_166 k_180 kx_201 kx_211',"""
这款应用，我们试用了九个月。|We piloted the application for nine months.
先保留一批真实问题。|Keep a set of real user questions.
逐条标出答案需要哪些证据。|Identify the evidence each answer needs.
再看审核人要返工多久。|Measure the time reviewers spend on corrections.
上线后，也要重测旧问题。|Retest old cases after deployment.
""",0,'Scale 文字稿中检索 piloted the application。她在回顾一次具体试点，不能据此推断普遍的部署周期。未核到这句话的准确视频秒数，链接从片头开始。','在测试集冻结后再改检索器。比较找到任一证据、找齐所有证据和每题人工复核分钟数，三者分开报告。','MSFT',load(s/'quotes_yt.json')[3]['source'])
for c in allcards:
 for shot,line in zip(c['shots'],c['lines']):shot['caption']=line
(s/'cards8.json').write_text(json.dumps(allcards,ensure_ascii=False,indent=1),encoding='utf8')


